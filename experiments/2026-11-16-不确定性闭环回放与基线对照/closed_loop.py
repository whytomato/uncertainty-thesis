"""Read-only streaming replay of four archived episodes.

This is an executable observation monitor plus a mechanically constructed prefix
tree. It is NOT active automata learning or a new state-inference algorithm.
The driver reveals only the next historically executed read. It cannot answer
counterfactual requests or demonstrate online savings.
"""
import argparse
import hashlib
import json
from pathlib import Path

DEFAULT_ROOT = Path('/Users/whytomato/Desktop/REST接口调研与实测/2026-11-09-十套样本筛选与实测复核/evidence/otel/20261109-185106-7402e')
RUNS = ['test-190338-8e1c', 'test-190518-d15b', 'test-190732-2866', 'test-190909-0302']


def read_episode(directory):
    path = directory / 'events.json'
    raw = path.read_bytes()
    document = json.loads(raw)
    events = document['events'] if isinstance(document, dict) else document
    ptr = '/events/' if isinstance(document, dict) else '/'
    fault = next(i for i,e in enumerate(events) if e.get('kind') == 'fault_injection' and e.get('service') == 'cart')
    store = next(e for e in reversed(events[:fault]) if e.get('kind') == 'database_read' and e.get('database') == 'Valkey')
    key = store['query'][1]
    baseline_event = next(e for e in reversed(events[:fault]) if isinstance(e.get('response'), dict) and e['response'].get('userId') == key and 'items' in e['response'])
    baseline = {x['productId']: x['quantity'] for x in baseline_event['response']['items']}
    recovery = next(i for i in range(fault + 1, len(events)) if events[i].get('kind') == 'recovery' and events[i].get('service') == 'cart')
    response = next(e for e in events[fault + 1:recovery] if e.get('kind') == 'http')
    tools = response.get('response', {}).get('response', {}).get('messages', [])
    error = any(m.get('type') == 'tool' and m.get('name') == 'add_to_cart' and m.get('content', '').startswith('Error while adding product to cart:') for m in tools)
    if not error:
        raise ValueError('This archived episode does not match the declared error-observation scope')
    rows = []
    confirmation = None
    for i,e in enumerate(events[recovery + 1:], recovery + 1):
        # Stop at the first direct store observation, not at an author-written verdict.
        if e.get('kind') == 'database_read' and e.get('query') == store['query']:
            confirmation = {'pointer': ptr + str(i), 'bytes_changed': e['protobuf_hex'] != store['protobuf_hex']}
            break
        if e.get('kind') != 'http' or not isinstance(e.get('response'), dict):
            continue
        body = e['response']
        if body.get('userId') != key or not isinstance(body.get('items'), list):
            continue
        rows.append({'pointer': ptr + str(i), 'values': {x['productId']: x['quantity'] for x in body['items']},
                     'response_end_seconds_after_recovery': e['end'] - events[recovery]['time']})
    return {'run': directory.name, 'source': str(path), 'source_sha256': hashlib.sha256(raw).hexdigest(),
            'executed_test_sha256': hashlib.sha256((directory/'executed-test.py').read_bytes()).hexdigest(),
            'baseline': baseline, 'reads': rows, 'store_confirmation': confirmation,
            'source_run_outcome': 'failure_record_present' if (directory/'failure.txt').exists() else 'not_determined'}


class Monitor:
    """A chosen measurable question; no manually supplied system topology."""
    def __init__(self, baseline, read_budget=30):
        self.baseline = baseline
        self.read_budget = read_budget
        self.reads = []
        self.witness = None

    def next_action(self):
        if self.witness is not None:
            return {'action': 'stop_cart_probing', 'reason': 'observed_counterexample_to_cart_stability'}
        if len(self.reads) >= self.read_budget:
            return {'action': 'stop_unresolved', 'reason': 'read_budget_exhausted_without_witness'}
        return {'action': 'read_same_cart_at_next_scheduled_probe',
                'reason': 'current_evidence_does_not_decide_future_cart_change',
                'allowed_mutation': False}

    def update(self, observation):
        self.reads.append(observation)
        if observation['values'] != self.baseline:
            self.witness = observation['pointer']


def existing_polling_baseline(episode):
    # Matches the original loop's question for these episodes: wait for quantity 3.
    for i,row in enumerate(episode['reads'], 1):
        if any(value == 3 for value in row['values'].values()):
            return {'reads': i, 'result': 'change_observed'}
    return {'reads': len(episode['reads']), 'result': 'no_witness_in_archive'}


def replay(episode):
    monitor = Monitor(episode['baseline'])
    history = []
    for row in episode['reads']:
        decision = monitor.next_action()
        if decision['action'] != 'read_same_cart_at_next_scheduled_probe':
            break
        monitor.update(row)
        history.append({'decision_before_read': decision, 'observation': row,
                        'assessment_after_read': 'change_observed' if monitor.witness else 'unresolved',
                        'next_action': monitor.next_action()})
    status = 'change_observed' if monitor.witness else 'no_witness_in_archive'
    return {'run': episode['run'], 'history': history, 'read_count': len(monitor.reads), 'result': status,
            'stop_reason': monitor.next_action()['reason'] if monitor.witness or len(monitor.reads) >= monitor.read_budget else 'archive_ends_before_another_query_can_be_answered',
            'counterexample_pointer': monitor.witness,
            'unique_causal_attribution': None, 'internal_retry_count': None,
            'source_run_outcome': episode['source_run_outcome'],
            'existing_polling_baseline': existing_polling_baseline(episode)}


def prefix_tree(episodes):
    nodes = [{'id': 0, 'observation_prefix': []}]
    lookup = {(): 0}
    edge_map = {}
    for episode in episodes:
        prefix = ()
        for row in episode['reads']:
            # Baseline-relative observation abstraction, not a guessed internal state.
            token = 'cart_value_changed' if row['values'] != episode['baseline'] else 'cart_value_unchanged'
            after = prefix + (token,)
            if after not in lookup:
                lookup[after] = len(nodes)
                nodes.append({'id': len(nodes), 'observation_prefix': list(after)})
            k = (lookup[prefix], token, lookup[after])
            edge_map.setdefault(k, []).append({'run': episode['run'], 'pointer': row['pointer']})
            prefix = after
    return {'kind': 'observed_prefix_tree_no_state_merging', 'nodes': nodes,
            'edges': [{'from': a, 'observation': b, 'to': c, 'witnesses': w} for (a,b,c),w in edge_map.items()],
            'limits': ['Nodes identify observed prefixes, not physical service states.',
                       'An unfinished trace creates no failure edge or no-write self-loop.',
                       'No state minimization, probabilities, guards or predictive generalization.']}


def build(root):
    episodes = [read_episode(root / run) for run in RUNS]
    results = [replay(x) for x in episodes]
    total = sum(x['read_count'] for x in results)
    baseline_total = sum(x['existing_polling_baseline']['reads'] for x in results)
    return {'evaluation': 'mechanism check on selected historical traces; not held-out or live effectiveness evaluation',
            'source_selection': 'three known late-change traces and one known nonreproduction; no frequency estimate',
            'new_live_executions': 0, 'read_only_archive_replay': True,
            'method': 'finite-budget observation monitor plus append-only observed prefix tree',
            'episodes': episodes, 'replays': results, 'model': prefix_tree(episodes),
            'comparison': {'proposed_read_count': total, 'existing_polling_read_count': baseline_total,
                           'read_savings_on_available_records': baseline_total-total,
                           'observation': 'No advantage over the existing polling assertion on these records.'}}


if __name__ == '__main__':
    p = argparse.ArgumentParser();p.add_argument('--root', type=Path, default=DEFAULT_ROOT);p.add_argument('--output', type=Path, required=True)
    a = p.parse_args();result = build(a.root);a.output.write_text(json.dumps(result, ensure_ascii=False, indent=2))
    print(json.dumps(result['comparison'], ensure_ascii=False))
