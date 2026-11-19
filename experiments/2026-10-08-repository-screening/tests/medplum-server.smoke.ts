// Copied into the isolated upstream server workspace by run_medplum_server.py.
// Real HTTP + PostgreSQL; upstream test setup mocks cloud calls and BullMQ.
import express from 'express';
import { randomUUID } from 'node:crypto';
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import type { Server } from 'node:http';
import { initApp, shutdownApp } from './app';
import { loadTestConfig } from './config/loader';
import { createTestProject } from './test.setup';
import { handler, MedplumClient } from './research-bed-adapter.mjs';

const observations: Record<string, unknown> = {};
let server: Server;
let baseUrl: string;

beforeAll(async () => {
  const app = express();
  await initApp(app, await loadTestConfig());
  server = await new Promise<Server>((resolve) => {
    const s = app.listen(0, '127.0.0.1', () => resolve(s));
  });
  baseUrl = `http://127.0.0.1:${(server.address() as any).port}/`;
});
afterAll(async () => {
  writeFileSync(join(process.env.RESEARCH_EVIDENCE!, 'medplum-server-results.json'), JSON.stringify({
    serverSha: '39c4978d683cb4186d1b54b507a8b68d627396b6',
    serverVersion: '5.2.3', clientVersion: '5.0.10',
    demoSha: '328137be5246ba7af83cf50967b90aeee01200b1',
    scope: 'Original Express/FHIR/SQL implementation, loopback HTTP, PostgreSQL 16.15. Upstream test mocks cloud providers, node-fetch and BullMQ; original bed handler bundled with original 5.0.10 SDK. No subscription or worker delivery test.',
    observations,
  }, null, 2));
  if (server) await new Promise<void>((resolve, reject) => server.close(e => e ? reject(e) : resolve()));
  await shutdownApp();
});

async function project(enabled: boolean) {
  const p = await createTestProject({ withAccessToken: true, withClient: true,
    project: { features: enabled ? ['transaction-bundles'] : [], checkReferencesOnWrite: false },
    membership: { admin: true },
  });
  const client = new MedplumClient({ baseUrl, accessToken: p.accessToken, fetch: globalThis.fetch });
  async function http(path: string, body?: unknown) {
    const response = await fetch(baseUrl + 'fhir/R4/' + path, {
      method: body === undefined ? 'GET' : 'POST',
      headers: { Authorization: 'Bearer ' + p.accessToken, 'Content-Type': 'application/fhir+json' },
      ...(body === undefined ? {} : { body: JSON.stringify(body) }),
    });
    return { status: response.status, body: await response.json() };
  }
  return { client, http };
}

for (const enabled of [false, true]) {
  it(`transaction bundle, invalid second write, feature=${enabled}`, async () => {
    const { http } = await project(enabled);
    const value = randomUUID();
    const result = await http('', { resourceType: 'Bundle', type: 'transaction', entry: [
      { request: { method: 'POST', url: 'Patient' }, resource: { resourceType: 'Patient', identifier: [{ system: 'https://example.org/synthetic', value }] } },
      { request: { method: 'POST', url: 'Practitioner' }, resource: { resourceType: 'Practitioner', gender: ['male', 'female'] } },
    ] });
    const search = await http('Patient?identifier=' + encodeURIComponent('https://example.org/synthetic|' + value));
    const count = search.body.entry?.length ?? 0;
    observations[`transaction_flag_${enabled}`] = { result, persistedPatients: count };
    expect(result.status).toBe(enabled ? 400 : 200);
    expect(count).toBe(enabled ? 0 : 1);
    if (!enabled) expect(result.body.entry.map((e: any) => e.response.status)).toEqual(['201', '400']);
  });
}
it('batch remains partial even with transaction feature enabled', async () => {
  const { http } = await project(true);
  const result = await http('', { resourceType: 'Bundle', type: 'batch', entry: [
    { request: { method: 'POST', url: 'Patient' }, resource: { resourceType: 'Patient' } },
    { request: { method: 'POST', url: 'Practitioner' }, resource: { resourceType: 'Practitioner', gender: ['male', 'female'] } },
  ] });
  const search = await http('Patient');
  observations.batch_flag_true = { result, persistedPatients: search.body.entry?.length ?? 0 };
  expect(result.status).toBe(200);
  expect(search.body.entry).toHaveLength(1);
});
it('valid transaction commits both resources with feature enabled', async () => {
  const { http } = await project(true);
  const result = await http('', { resourceType: 'Bundle', type: 'transaction', entry: [
    { request: { method: 'POST', url: 'Patient' }, resource: { resourceType: 'Patient' } },
    { request: { method: 'POST', url: 'Practitioner' }, resource: { resourceType: 'Practitioner', gender: 'unknown' } },
  ] });
  const patient = await http('Patient'); const practitioner = await http('Practitioner');
  observations.valid_transaction = { result, patients: patient.body.entry?.length ?? 0, practitioners: practitioner.body.entry?.length ?? 0 };
  expect(result.status).toBe(200);
  expect(patient.body.entry).toHaveLength(1); expect(practitioner.body.entry).toHaveLength(1);
});

async function bedInput(missingRoom=false) {
  const { client } = await project(true);
  const patient = await client.createResource({ resourceType: 'Patient' });
  const request = await client.createResource({ resourceType: 'ServiceRequest', status: 'active', intent: 'order', subject: { reference: `Patient/${patient.id}` } });
  const room = await client.createResource({ resourceType: 'Location', status: 'active', operationalStatus: { code: 'U' } });
  await client.createResource({ resourceType: 'CommunicationRequest', status: 'active', basedOn: [{ reference: `ServiceRequest/${request.id}` }] });
  const event = { bot: { reference: 'Bot/research' }, contentType: 'application/fhir+json', input: {
    resourceType: 'QuestionnaireResponse', status: 'completed', subject: { reference: `ServiceRequest/${request.id}` }, item: [
      { linkId: 'callDisposition', answer: [{ valueCoding: { code: 'COMPLETE' } }] },
      { linkId: 'assignedRoom', answer: [{ valueReference: { reference: `Location/${missingRoom ? randomUUID() : room.id}` } }] },
    ],
  } };
  return { client, room, event };
}
it('original bed handler completes over real FHIR HTTP', async () => {
  const { client, room, event } = await bedInput();
  await handler(client, event);
  const encounters = await client.searchResources('Encounter');
  const state = await client.readResource('Location', room.id);
  observations.bed_success = { encounterCount: encounters.length, roomStatus: state.operationalStatus?.code };
  expect(encounters).toHaveLength(1); expect(state.operationalStatus?.code).toBe('O');
});
it('missing room fails last write after two persisted resources', async () => {
  const { client, room, event } = await bedInput(true);
  let error: unknown;
  try { await handler(client, event); } catch (e) { error = e; }
  const encounters = await client.searchResources('Encounter');
  const communications = await client.searchResources('Communication');
  const state = await client.readResource('Location', room.id);
  observations.bed_missing_room = { error: String(error), encounterCount: encounters.length, encounterStatus: encounters[0]?.status,
    communicationCount: communications.length, communicationStatus: communications[0]?.status, unaffectedRoomStatus: state.operationalStatus?.code,
    referenceChecks: false, transactionFeature: true };
  expect(error).toBeDefined(); expect(encounters).toHaveLength(1); expect(communications).toHaveLength(1);
  expect(encounters[0]?.status).toBe('arrived'); expect(state.operationalStatus?.code).toBe('U');
});
it('replaying original handler creates two persisted encounters', async () => {
  const { client, event } = await bedInput();
  await handler(client, event); await handler(client, event);
  const encounters = await client.searchResources('Encounter');
  observations.bed_replay = { encounterCount: encounters.length, ids: encounters.map((e: any) => e.id) };
  expect(encounters).toHaveLength(2); expect(new Set(encounters.map((e: any) => e.id)).size).toBe(2);
});
