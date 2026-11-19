"""Evidence-backed I/O prefix trees. No topology completion or state minimization.

Nodes denote observed histories, not inferred internal service states. Timing is
retained per occurrence but deliberately not a merge key; branching is therefore
relative to a time-abstracted observation alphabet, not proof of randomness.
"""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

ROOT = Path(__file__).resolve().parent


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'))


def read_events(path):
    data = json.loads(path.read_text())
    return (data['events'], '/events') if isinstance(data, dict) else (data, '')


def interval(event):
    if event['kind'] == 'http':
        start, end = event['start'], event['end']
    else:
        start = end = event['time']
    if any(type(v) not in (int, float) or not math.isfinite(v) for v in (start, end)) or start > end:
        raise ValueError('Invalid observation interval')
    return start, end


def validate_order(events):
    previous = None
    for event in events:
        if event.get('kind') not in ('http', 'database_read', 'fault_injection', 'recovery'):
            continue
        start, end = interval(event)
        if previous is not None and start < previous:
            raise ValueError('Overlapping/reversed records cannot form a serial trace')
        previous = end


def messages(event):
    response = event.get('response')
    if not isinstance(response, dict):
        return []
    nested = response.get('response')
    return nested.get('messages', []) if isinstance(nested, dict) else []


def cart_values(response, user):
    if not isinstance(response, dict) or response.get('userId') != user:
        return None
    if not isinstance(response.get('items'), list):
        return None
    values = {}
    for item in response['items']:
        if not isinstance(item, dict) or not isinstance(item.get('productId'), str) or type(item.get('quantity')) is not int:
            return None
        if item['productId'] in values:
            return None
        values[item['productId']] = item['quantity']
    return values


def replace_target(value, target):
    if isinstance(value, str):
        return value.replace(target, '<target>')
    if isinstance(value, list):
        return [replace_target(v, target) for v in value]
    if isinstance(value, dict):
        return {k: replace_target(v, target) for k, v in value.items()}
    return value


def step(index, event, prefix, origin, inp, out):
    start, end = interval(event)
    return {'input': inp, 'output': out, 'pointer': f'{prefix}/{index}',
            'seconds_relative_to_response': [round(start-origin, 6), round(end-origin, 6)]}


def otel_episodes(events, prefix, run_id):
    faults = [i for i, e in enumerate(events) if e.get('kind') == 'fault_injection' and e.get('service') == 'cart']
    episodes = []
    for fault in faults:
        before = [i for i in range(fault) if events[i].get('kind') == 'database_read' and events[i].get('database') == 'Valkey']
        if not before:
            raise ValueError('Cart fault lacks a baseline key observation')
        db = events[before[-1]]
        query = db['query']
        if not isinstance(query, list) or len(query) != 3 or query[0] != 'HGET' or query[2] != 'cart':
            raise ValueError('Unsupported Valkey key observation')
        user = query[1]
        reads = [i for i in range(fault) if events[i].get('kind') == 'http' and events[i].get('method') == 'GET'
                 and cart_values(events[i].get('response'), user) is not None]
        if not reads:
            raise ValueError('No valid pre-fault cart read')
        baseline = reads[-1]
        stop = next((i for i in range(fault+1, len(events)) if events[i].get('kind') == 'http'
                     and events[i].get('method') != 'GET'
                     and urlsplit(events[i].get('url', '')).path != '/prompt'), len(events))
        responses = [i for i in range(fault+1, stop) if any(m.get('type') == 'tool' and m.get('name') == 'add_to_cart' for m in messages(events[i]))]
        if not responses:
            raise ValueError('No add response in cart fault window')
        # Use the first store read in this projected window, never a later baseline.
        first_db = next(i for i in range(baseline, fault) if events[i].get('kind') == 'database_read' and events[i].get('query') == query)
        db = events[first_db]
        origin = events[responses[0]]['end']
        steps, excluded = [], []
        for i in range(baseline, stop):
            e = events[i]; kind = e.get('kind'); inp = out = None
            if kind in ('fault_injection', 'recovery') and e.get('service') == 'cart':
                inp = {k: e[k] for k in ('kind', 'service', 'action')}
                out = {'action_recorded': True}
            elif kind == 'database_read' and e.get('query') == query:
                raw, base = e.get('protobuf_hex'), db.get('protobuf_hex')
                valid = lambda x: isinstance(x, str) and len(x) % 2 == 0 and re.fullmatch('[0-9a-fA-F]*', x) is not None
                relation = 'unavailable' if not valid(raw) or not valid(base) else ('same' if bytes.fromhex(raw) == bytes.fromhex(base) else 'different')
                inp = {'read': 'Valkey.HGET', 'key': '<target>', 'field': 'cart'}
                out = {'bytes_vs_pre_fault': relation, 'quantity': None}
            elif kind == 'http':
                path = urlsplit(e.get('url', '')).path
                if e.get('method') == 'GET' and path == '/api/cart' and parse_qs(urlsplit(e['url']).query).get('sessionId') == [user]:
                    inp = {'read': 'cart', 'target': '<target>'}
                    values = cart_values(e.get('response'), user) if e.get('status') == 200 else None
                    out = {'http_status': e.get('status'), 'cart_values': values, 'observation_available': values is not None}
                elif e.get('method') == 'POST' and path == '/prompt':
                    inp = {'http': 'POST /prompt', 'request': replace_target(e.get('request'), user)}
                    tools = []
                    for m in messages(e):
                        if m.get('type') != 'tool':
                            continue
                        content = m.get('content')
                        error = isinstance(content, str) and content.startswith('Error while adding product to cart:')
                        try:
                            parsed = json.loads(content) if isinstance(content, str) else None
                        except json.JSONDecodeError:
                            parsed = None
                        values = cart_values(parsed, user)
                        tools.append({'name': m.get('name'), 'status': m.get('status'),
                                      'error_prefix_observed': error, 'cart_values': values,
                                      'unclassified_text': replace_target(content, user) if not error and values is None else None})
                    out = {'http_status': e.get('status'), 'tool_messages': tools,
                           'response_available': 'response' in e}
            if inp is not None:
                steps.append(step(i, e, prefix, origin, inp, out))
            else:
                excluded.append({'pointer': f'{prefix}/{i}', 'reason': 'outside target cart projection or verdict metadata'})
        episodes.append({'id': f'{run_id}:fault-{fault}', 'steps': steps, 'excluded_in_window': excluded,
                         'window': [baseline, stop], 'window_semantics': 'last cart read before fault through before next non-agent mutation; end is observation cutoff, not termination'})
    return episodes


def petclinic_episodes(events, prefix, run_id):
    episodes = []
    for index, event in enumerate(events):
        if event.get('kind') != 'http' or event.get('method') != 'POST' or urlsplit(event.get('url', '')).path != '/chatclient':
            continue
        request = event.get('request')
        match = re.search(r'firstName=([^,]+),', request) if isinstance(request, str) else None
        if not match:
            raise ValueError('Unsupported owner request: target cannot be extracted')
        target = match.group(1)
        before = [i for i in range(index) if events[i].get('kind') == 'database_read' and events[i].get('query') == 'SELECT * FROM owners ORDER BY id']
        if not before:
            raise ValueError('Missing owner baseline')
        start = before[-1]
        stop = next((i for i in range(index+1, len(events)) if events[i].get('kind') in ('fault_injection', 'recovery')
                     or (events[i].get('kind') == 'http' and events[i].get('method') != 'GET')), len(events))
        context = next((i for i in range(index-1, -1, -1) if events[i].get('kind') in ('fault_injection', 'recovery')), None)
        origin = event['end']; steps = []
        if context is not None:
            e = events[context]
            steps.append(step(context, e, prefix, origin, {'context': 'last_recorded_intervention', **{k:e[k] for k in ('kind','service','action')}}, {'action_recorded': True}))
        for i in range(start, stop):
            e = events[i]
            if e.get('kind') == 'database_read' and e.get('query') == 'SELECT * FROM owners ORDER BY id':
                rows = e.get('rows')
                available = isinstance(rows, list) and all(isinstance(r, dict) and 'FIRST_NAME' in r for r in rows)
                count = sum(r['FIRST_NAME'] == target for r in rows) if available else None
                out = {'matching_owner_rows': count, 'observation_available': available}
                steps.append(step(i, e, prefix, origin, {'read': 'owners_sql', 'target': '<target>'}, out))
            elif i == index:
                response = e.get('response')
                unavailable = response == 'Chat is currently unavailable. Please try again later.'
                # Free prose is not a business-success oracle; its exact hash stays evidence.
                out = {'http_status': e.get('status'), 'unavailable_text_observed': unavailable,
                       'response_kind': 'text' if isinstance(response, str) else 'other'}
                steps.append(step(i, e, prefix, origin, {'http':'POST /chatclient', 'request': replace_target(request, target)}, out))
        episodes.append({'id': f'{run_id}:request-{index}', 'steps':steps, 'window':[start,stop],
                         'window_semantics':'one owner request until next intervention/mutation; no claim of final outcome'})
    return episodes


def build_tree(episodes):
    states = [{'id': 0, 'observed_prefix_ends': []}]
    edges, lookup = [], {}
    for ep in episodes:
        current = 0
        for event in ep['steps']:
            key = (current, canonical(event['input']), canonical(event['output']))
            if key not in lookup:
                child = len(states)
                states.append({'id':child, 'observed_prefix_ends':[]})
                lookup[key] = len(edges)
                edges.append({'from':current, 'to':child, 'input':event['input'], 'output':event['output'], 'evidence':[]})
            edge = edges[lookup[key]]
            edge['evidence'].append({'episode':ep['id'], 'pointer':event['pointer'], 'seconds_relative_to_response':event['seconds_relative_to_response']})
            current = edge['to']
        states[current]['observed_prefix_ends'].append(ep['id'])
    by_input = {}
    for edge in edges:
        by_input.setdefault((edge['from'], canonical(edge['input'])), []).append(edge['to'])
    branches = [{'state':s, 'input':json.loads(inp), 'targets':targets} for (s,inp), targets in by_input.items() if len(targets)>1]
    return {'kind':'time_abstracted_evidence_io_prefix_tree', 'initial_state':0, 'states':states, 'transitions':edges,
            'observed_output_branches':branches,
            'semantics':{'state':'I/O observation history, not hidden service state',
                         'edge':'observed input and output, with source pointer and timing per occurrence',
                         'unknown':'absent/failed measurement remains null or unavailable; unseen continuation is not completed',
                         'end':'right-censored observed prefix; no absorbing/accepting state implied',
                         'merging':'identical input/output prefixes only; target IDs abstracted, time retained outside merge key',
                         'inference':'no learned equivalence, inferred causal edge, probability, or unseen continuation'}}


def replay(model, steps):
    state = 0
    for item in steps:
        matches = [e for e in model['transitions'] if e['from'] == state and e['input'] == item['input'] and e['output'] == item['output']]
        if len(matches) != 1:
            return False
        state = matches[0]['to']
    return True


def build(root=ROOT):
    manifest = json.loads((root/'manifest.json').read_text())
    grouped = {'otel':[], 'petclinic':[]}; inventory=[]; hashes=set()
    for entry in manifest:
        path=root/entry['file']; digest=hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != entry['sha256'] or digest in hashes:
            raise ValueError('Source hash mismatch or duplicate source')
        hashes.add(digest)
        events, prefix=read_events(path); validate_order(events)
        extract = otel_episodes if entry['system']=='otel' else petclinic_episodes
        episodes=extract(events, prefix, path.stem)
        for ep in episodes:
            ep.update(source=entry['file'], source_sha256=digest, source_run_passed=entry['source_run_passed'])
        grouped[entry['system']].extend(episodes)
        inventory.append({**entry, 'episodes':len(episodes), 'selection':'included' if episodes else 'not a cart-outage or owner-create window; retained in manifest'})
    models={system:build_tree(episodes) for system,episodes in grouped.items()}
    for system,episodes in grouped.items():
        if not all(replay(models[system], ep['steps']) for ep in episodes):
            raise AssertionError('Source replay failed')
    return {'scope':'offline replay of real archived events; no new service execution', 'inventory':inventory, 'episodes':grouped, 'models':models}


if __name__ == '__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--output', type=Path, default=ROOT/'model.json'); args=parser.parse_args()
    result=build(); args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    for system,model in result['models'].items():
        print(system, 'episodes',len(result['episodes'][system]), 'states',len(model['states']), 'edges',len(model['transitions']), 'output_branches',len(model['observed_output_branches']))
