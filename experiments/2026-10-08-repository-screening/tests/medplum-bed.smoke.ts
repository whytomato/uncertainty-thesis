import { describe, it, expect, vi } from '../work/repos/medplum-transfer-center-demo/node_modules/vitest';
import { MockClient } from '../work/repos/medplum-transfer-center-demo/node_modules/@medplum/mock';
import { handler } from '../work/repos/medplum-transfer-center-demo/src/bots/patient-bed-assignment-bot';

// The upstream bot runs unchanged. MockClient is the upstream in-memory FHIR
// boundary; these tests do not claim live server or transaction validation.
async function setup() {
  const client = new MockClient();
  const patient = await client.createResource({ resourceType: 'Patient' });
  const request = await client.createResource({ resourceType: 'ServiceRequest', status: 'active', intent: 'order', subject: { reference: `Patient/${patient.id}` } });
  const room = await client.createResource({ resourceType: 'Location', status: 'active', operationalStatus: { code: 'U', display: 'Unoccupied' } });
  await client.createResource({ resourceType: 'CommunicationRequest', status: 'active', basedOn: [{ reference: `ServiceRequest/${request.id}` }] });
  const event: any = { bot: { reference: 'Bot/research' }, contentType: 'application/fhir+json', input: { resourceType: 'QuestionnaireResponse', status: 'completed', subject: { reference: `ServiceRequest/${request.id}` }, item: [
    { linkId: 'callDisposition', answer: [{ valueCoding: { code: 'COMPLETE' } }] },
    { linkId: 'assignedRoom', answer: [{ valueReference: { reference: `Location/${room.id}` } }] },
  ] } };
  return { client, event, room };
}

async function encountersForEvent(client: MockClient, event: any) {
  return (await client.searchResources('Encounter')).filter(e =>
    e.basedOn?.some(r => r.reference === event.input.subject.reference));
}

describe('Medplum upstream bed assignment: observed behavior', () => {
  it('successful assignment creates encounter and occupies room', async () => {
    const { client, event, room } = await setup();
    await handler(client, event);
    expect(await encountersForEvent(client, event)).toHaveLength(1);
    expect((await client.readResource('Location', room.id!)).operationalStatus?.code).toBe('O');
  });
  it('last write failure leaves arrived encounter with unoccupied room', async () => {
    const { client, event, room } = await setup();
    const communicationCount = (await client.searchResources('Communication')).length;
    vi.spyOn(client, 'patchResource').mockRejectedValueOnce(new Error('injected boundary failure'));
    await expect(handler(client, event)).rejects.toThrow('injected boundary failure');
    const encounters = await encountersForEvent(client, event);
    expect(encounters).toHaveLength(1);
    expect(encounters[0].status).toBe('arrived');
    expect((await client.readResource('Location', room.id!)).operationalStatus?.code).toBe('U');
    expect(await client.searchResources('Communication')).toHaveLength(communicationCount + 1);
  });
  it('replaying the same event creates two encounters', async () => {
    const { client, event } = await setup();
    await handler(client, event);
    await handler(client, event);
    expect(await encountersForEvent(client, event)).toHaveLength(2);
  });
});
