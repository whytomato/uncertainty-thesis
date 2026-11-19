"""Real Hero/Villain CRUD timing. Reproduce with --output NEW.json to retain prior evidence.
Timing is the same raw time.time() pair around each complete HTTP exchange; no rounding,
back-calculation, synthetic delay, or interval tolerance. Only this test's fixtures are deleted.
"""
import argparse
import json
import pathlib
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output', type=pathlib.Path, default=pathlib.Path(__file__).resolve().parents[1] / 'precise-crud-events.json')
args = parser.parse_args()
if args.output.exists():
    parser.error('Evidence file exists; use --output NEW.json to preserve it')
report = {'schema_version': 1, 'clock': 'time.time (Unix seconds)', 'timing_rule': 'start and end are the raw pair; seconds = end - start with no rounding', 'events': [], 'cases': [], 'verified': False}

def save():
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2))

def request(case_id, step, port, path, method='GET', body=None, expected=200, check=None):
    req = urllib.request.Request(f'http://127.0.0.1:{port}' + path, method=method,
        data=None if body is None else json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
    start = time.time()
    try:
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                status, raw, headers = response.status, response.read().decode(), dict(response.headers)
        except urllib.error.HTTPError as response:
            with response:
                status, raw, headers = response.code, response.read().decode(), dict(response.headers)
    except Exception as error:
        end = time.time()
        report['events'].append(dict(case_id=case_id, step=step, kind='http', port=port, path=path,
            method=method, request=body, start=start, end=end, seconds=end-start, verified=False, error=repr(error)))
        save()
        raise
    end = time.time()
    try:
        parsed = json.loads(raw)
    except ValueError:
        parsed = raw
    event = dict(case_id=case_id, step=step, kind='http', port=port, path=path, method=method,
        request=body, status=status, response=parsed, headers=headers, start=start, end=end,
        seconds=end-start, expected_status=expected, verified=False)
    report['events'].append(event)
    try:
        assert status == expected, (step, status, expected, parsed)
        assert end >= start, 'Wall clock moved backwards during HTTP exchange'
        if check is not None:
            assert check(parsed), (step, parsed)
        event['verified'] = True
    finally:
        save()
    return parsed, headers

def crud(port, plural):
    case_id = plural + '-crud-' + uuid.uuid4().hex[:10]
    first = len(report['events'])
    case = {'case_id': case_id, 'service': plural, 'verified': False}
    report['cases'].append(case)
    fixture = {'name': 'Precise ' + uuid.uuid4().hex[:10], 'level': 20,
        'powers': 'Temporary live CRUD timing fixture', 'picture': 'https://example.test/precise.png'}
    _, headers = request(case_id, 'create', port, '/api/' + plural, 'POST', fixture, expected=201)
    path = urllib.parse.urlparse(next(v for k, v in headers.items() if k.lower() == 'location')).path
    try:
        created, _ = request(case_id, 'read_created', port, path, check=lambda x: x['name'] == fixture['name'])
        case['record_id'] = created['id']
        revised = created | {'name': fixture['name'] + ' Updated'}
        request(case_id, 'replace', port, path, 'PUT', revised, expected=204)
        request(case_id, 'read_replaced', port, path, check=lambda x: x['name'] == revised['name'])
        request(case_id, 'patch', port, path, 'PATCH', {'otherName': 'Precise alias'}, check=lambda x: x['otherName'] == 'Precise alias')
        request(case_id, 'read_patched', port, path, check=lambda x: x['otherName'] == 'Precise alias' and x['name'] == revised['name'])
    finally:
        request(case_id, 'delete_own_fixture', port, path, 'DELETE', expected=204)
    request(case_id, 'read_deleted', port, path, expected=404)
    events = report['events'][first:]
    case.update(start=events[0]['start'], end=events[-1]['end'], event_indexes=list(range(first, len(report['events']))),
        verified=all(x['verified'] for x in events), fixture_deleted=True)
    save()

try:
    crud(42003, 'heroes')
    crud(42004, 'villains')
    events = report['events']
    pairs = [{'previous_index': i-1, 'next_index': i, 'gap_seconds': events[i]['start']-events[i-1]['end'],
        'nonoverlap': events[i-1]['end'] <= events[i]['start']} for i in range(1, len(events))]
    report['timing_validation'] = {'pairs': pairs, 'tolerance_seconds': 0, 'all_nonoverlapping': all(x['nonoverlap'] for x in pairs),
        'all_durations_exact_subtraction': all(x['seconds'] == x['end']-x['start'] for x in events)}
    assert report['timing_validation']['all_nonoverlapping']
    assert report['timing_validation']['all_durations_exact_subtraction']
    report['verified'] = all(x['verified'] for x in report['cases'])
    print(json.dumps({'events': len(events), 'cases_verified': report['verified'], 'all_nonoverlapping': True, 'minimum_gap_seconds': min(x['gap_seconds'] for x in pairs), 'output': str(args.output)}))
finally:
    save()
