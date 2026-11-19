"""Extract observations and evidence limits; does not infer service states or edges.

Project-specific parsing choices are explicit: add_to_cart tool messages and
cart response fields. Test verdicts and declared retry counts are never inputs.
"""
import argparse
import hashlib
import json
from pathlib import Path


def events(path):
    doc = json.loads(Path(path).read_text())
    return (doc['events'], '/events') if isinstance(doc, dict) else (doc, '')


def extract(path, through=None):
    raw, pointer_prefix = events(path)
    visible = raw if through is None else raw[:through + 1]
    fault = next(i for i, e in enumerate(visible)
                 if e.get('kind') == 'fault_injection' and e.get('service') == 'cart')
    base_db = next(i for i in range(fault - 1, -1, -1)
                   if visible[i].get('kind') == 'database_read' and visible[i].get('database') == 'Valkey')
    key = visible[base_db]['query'][1]
    base_http = next(i for i in range(fault - 1, -1, -1)
                     if visible[i].get('kind') == 'http'
                     and isinstance(visible[i].get('response'), dict)
                     and visible[i]['response'].get('userId') == key
                     and isinstance(visible[i]['response'].get('items'), list))
    response_index = next(i for i in range(fault + 1, len(visible))
                          if any(m.get('name') == 'add_to_cart' and m.get('type') == 'tool'
                                 for m in visible[i].get('response', {}).get('response', {}).get('messages', [])))
    recovery = next((i for i in range(response_index + 1, len(visible))
                     if visible[i].get('kind') == 'recovery' and visible[i].get('service') == 'cart'), None)
    end = len(visible) - 1
    if recovery is not None:
        end = next((i for i in range(recovery + 1, len(visible))
                    if visible[i].get('kind') == 'database_read'
                    and visible[i].get('query') == visible[base_db]['query']), end)
    t0 = visible[response_index]['end']
    pointer = lambda i: pointer_prefix + '/' + str(i)
    sequence = []
    base_values = {x['productId']: x['quantity'] for x in visible[base_http]['response']['items']}
    changed_cart = []
    changed_db = []
    for i in [base_http] + list(range(base_db, end + 1)):
        e = visible[i]
        if e.get('kind') not in ('http', 'database_read', 'fault_injection', 'recovery'):
            continue
        node = {'source_pointer': pointer(i), 'kind': e['kind'],
                'recorded_seconds_relative_to_response': round(e.get('end', e['time']) - t0, 6)}
        if e['kind'] == 'http':
            node.update(method=e['method'], url=e['url'], http_status=e['status'])
            node['request_interval_relative_to_response'] = [e['start'] - t0, e['end'] - t0]
            resp = e.get('response')
            if isinstance(resp, dict):
                msgs = resp.get('response', {}).get('messages', [])
                node['tool_messages'] = [
                    {k: m.get(k) for k in ('name', 'status', 'content', 'tool_call_id')}
                    for m in msgs if m.get('type') == 'tool'
                ]
                if resp.get('userId') == key and isinstance(resp.get('items'), list):
                    node['cart_values'] = {x['productId']: x['quantity'] for x in resp['items']}
                    if i > response_index and node['cart_values'] != base_values:
                        changed_cart.append(pointer(i))
        elif e['kind'] == 'database_read':
            node['database'] = e['database']
            node['query'] = e['query']
            node['same_bytes_as_before_fault'] = e.get('protobuf_hex') == visible[base_db].get('protobuf_hex')
            if not node['same_bytes_as_before_fault']:
                changed_db.append(pointer(i))
        else:
            node.update(service=e['service'], recorded_action=e['action'])
        sequence.append(node)
    msgs = visible[response_index]['response']['response']['messages']
    add = [m for m in msgs if m.get('type') == 'tool' and m.get('name') == 'add_to_cart']
    return {
        'source': str(Path(path).resolve()),
        'source_sha256': hashlib.sha256(Path(path).read_bytes()).hexdigest(),
        'visible_through_pointer': pointer(end),
        'ordinary_observation_model': {
            'nodes': sequence,
            'edge_semantics': 'recorded order only; no inferred state transitions or causality',
        },
        'uncertainty_annotations': {
            'observer': 'archived external test observer',
            'outer_http_status': visible[response_index]['status'],
            'tool_content_error_observed': any(m.get('content', '').startswith('Error while adding product to cart:') for m in add),
            'tool_content_parser': 'explicit project-specific prefix match; raw text retained',
            'reported_add_tool_message_count': len(add),
            'cart_value_change_after_error': {'status': 'observed' if changed_cart else 'not_observed_in_visible_prefix', 'evidence': changed_cart},
            'store_bytes_change_after_error': {'status': 'observed' if changed_db else 'not_observed_in_visible_prefix', 'evidence': changed_db},
            'underlying_exception_type': {'status': 'not_established_by_this_trace', 'value': None},
            'internal_retry_count': {'status': 'not_established_by_this_trace', 'value': None},
            'exact_commit_time': {'status': 'not_established_by_this_trace', 'value': None},
            'unique_causal_attribution_to_this_attempt': {'status': 'not_established_by_this_trace', 'value': None},
            'future_write_probability': {'status': 'not_estimated', 'value': None},
            'can_conclude_no_future_write': False,
        },
        'limits': [
            'Observation nodes are not inferred internal service states.',
            'A tool message status of success is retained separately from error content.',
            'No verified, acceptance, case or mutation_retry_count fields are used.',
            'Database values are compared as bytes; no undocumented protobuf decoding.',
            'Wall-clock read completion/record times are not commit timestamps.',
            'Missing evidence is not a zero probability or an absorbing failure state.',
            'Only this archived event stream is evaluated; not all possible telemetry.',
        ],
    }


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('source', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--through', type=int)
    a = p.parse_args()
    a.output.write_text(json.dumps(extract(a.source, a.through), ensure_ascii=False, indent=2))
