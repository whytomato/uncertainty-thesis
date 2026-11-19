"""Learn one non-deterministic Mealy-style behavior model of the OTel agent cart
chain from all archived runs (passing and failing), then attach uncertainty
annotations.

What is hand-written (project adapter, auditable):
  * how raw events become (input / output) symbols  -> `symbolize`
  * time buckets measured from the latest add_to_cart response
What is NOT hand-written:
  * states and transitions: built as a prefix tree, then merged by k-tails.
Never used as input: verified / case / acceptance / state_snapshot / test
verdicts / test names. Output counts are support counts, not probabilities.
"""
import argparse
import ast
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

RUN_DIR = Path('/Users/whytomato/Desktop/REST接口调研与实测/2026-11-09-十套样本筛选与实测复核/'
               'evidence/otel/20261109-185106-7402e')
# Runs whose trace starts from an empty cart. test-185504-7482 starts from a
# pre-populated cart left by another run, so it has no comparable initial state.
RUNS = ['test-185338-9fd5', 'test-185636-6989', 'test-190220-38ca', 'test-190338-8e1c',
        'test-190518-d15b', 'test-190732-2866', 'test-190909-0302', 'test-191155-0ce5']
EXCLUDED = {'test-185504-7482': 'trace starts from a cart populated by another run; no common initial state'}
IGNORED_KINDS = {'verified', 'state_snapshot', 'middleware_read'}
BUCKETS = [(0, 5), (5, 10), (10, 30), (30, 120), (120, None)]
LATENCY = [(0, 30), (30, 120), (120, None)]


def parse(v):
    if not isinstance(v, str):
        return v
    try:
        return ast.literal_eval(v)
    except (ValueError, SyntaxError):
        return v


def bucket(x, table):
    for lo, hi in table:
        if x >= lo and (hi is None or x < hi):
            return f'[{lo},{hi})s' if hi is not None else f'≥{lo}s'
    return '<0s'


def tool_messages(resp, name=None):
    msgs = resp.get('response', {}).get('messages', []) if isinstance(resp, dict) else []
    return [m for m in msgs if m.get('type') == 'tool' and (name is None or m.get('name') == name)]


def tool_quantity(resp, request):
    """Quantity actually passed to add_to_cart by the model; fall back to prompt text."""
    msgs = resp.get('response', {}).get('messages', []) if isinstance(resp, dict) else []
    for m in msgs:
        for call in m.get('tool_calls') or []:
            if call.get('name') == 'add_to_cart':
                args = call.get('args', {})
                q = args.get('quantity') or args.get('item', {}).get('quantity')
                if q is not None:
                    return int(q), 'tool_call_args'
    m = re.search(r'quantity (\d+)', str(request))
    return (int(m.group(1)), 'prompt_text') if m else (None, 'unknown')


def symbolize(run, use_latency=True):
    """Turn one run's raw events into (input, output, evidence) steps. Stops before checkout."""
    path = RUN_DIR / run / 'events.json'
    raw = json.loads(path.read_text())
    steps, last_write_end, prev_db, db_reads = [], None, None, []
    for i, e in enumerate(raw):
        kind = e.get('kind')
        if kind in IGNORED_KINDS:
            continue
        t_end = float(e.get('end', e.get('time')))
        rel = None if last_write_end is None else t_end - last_write_end
        ev = {'run': run, 'pointer': f'/{i}', 't_end': t_end,
              'since_last_add_response_s': None if rel is None else round(rel, 3)}
        if kind == 'fault_injection':
            steps.append((f'stop({e["service"]})', '—', ev))
        elif kind == 'recovery':
            steps.append((f'start({e["service"]})', '—', ev))
        elif kind == 'database_read':
            if e.get('database') != 'Valkey':
                continue
            # Valkey bytes corroborate cart reads; they are evidence, not extra symbols
            # (harness-timed reads would otherwise split runs by test-script timing).
            hx = e.get('protobuf_hex')
            db_reads.append({'run': run, 'pointer': f'/{i}', 't_end': t_end,
                             'bytes_changed_vs_previous_read': prev_db is not None and hx != prev_db})
            prev_db = hx
        elif kind == 'http':
            url, resp = e['url'], parse(e.get('response'))
            if '/api/checkout' in url:
                break  # checkout is outside this chain's scope
            if '/api/products' in url:
                continue  # catalog read, not cart state
            if '/api/cart' in url:
                q = sum(x['quantity'] for x in resp.get('items', []))
                ev['read_interval_since_last_add_response_s'] = (
                    None if last_write_end is None else
                    [round(float(e['start']) - last_write_end, 3), round(t_end - last_write_end, 3)])
                steps.append((f'cart_read@{bucket(rel or 0, BUCKETS)}', f'q={q}', ev))
            elif url.endswith('/prompt'):
                add = tool_messages(resp, 'add_to_cart')
                get = tool_messages(resp, 'get_cart')
                lat = float(e['end']) - float(e['start'])
                ev['latency_s'] = round(lat, 3)
                if add:
                    q, q_src = tool_quantity(resp, e.get('request'))
                    ev['quantity_source'] = q_src
                    ev['tool_messages'] = [{k: m.get(k) for k in ('status', 'content')} for m in add]
                    err = any(str(m.get('content', '')).startswith('Error') for m in add)
                    ev['outer_http_status'] = e['status']
                    out = (f'http{e["status"]}+tool_error' if err else f'http{e["status"]}+tool_ok')
                    if use_latency:
                        out += f'|latency{bucket(lat, LATENCY)}'
                    steps.append((f'add(q={q})', out, ev))
                    last_write_end = t_end
                elif get:
                    body = parse(get[0].get('content'))
                    ok = isinstance(body, dict) and body.get('userId')
                    steps.append(('get_cart_tool', 'tool_ok' if ok else 'tool_empty_userId', ev))
    # collapse consecutive identical (input, output): repeated polling of the same value
    collapsed = []
    for s in steps:
        if collapsed and collapsed[-1][0] == s[0] and collapsed[-1][1] == s[1]:
            collapsed[-1][2].append(s[2])
        else:
            collapsed.append((s[0], s[1], [s[2]]))
    return {'run': run, 'source': str(path), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
            'steps': collapsed, 'db_reads': db_reads}


END = '⊣'  # observation window ended: kept in k-tail signatures, never drawn as a state


def learn(traces, k=2):
    # 1. prefix tree acceptor over (input, output) symbols
    children, support, evidence, ends = [defaultdict(dict)], [set()], [[]], [set()]
    for tr in traces:
        cur = 0
        for inp, out, evs in tr['steps']:
            sym = (inp, out)
            if sym not in children[cur]:
                children.append(defaultdict(dict)); support.append(set()); evidence.append([]); ends.append(set())
                children[cur][sym] = len(children) - 1
            cur = children[cur][sym]
            support[cur].add(tr['run']); evidence[cur].extend(evs)
        ends[cur].add(tr['run'])
    n = len(children)

    # 2. k-tails: nodes with identical sets of future symbol strings (length <= k) merge
    def tails(v, depth):
        if depth == 0:
            return frozenset([()])
        res = {(END,)} if ends[v] else set()
        for sym, c in children[v].items():
            for t in tails(c, depth - 1):
                res.add((sym,) + t)
        return frozenset(res)
    sig = {v: tails(v, k) for v in range(n)}
    classes, state_of = {}, {}
    for v in range(n):
        state_of[v] = classes.setdefault(sig[v], len(classes))

    # 3. quotient automaton
    edges = defaultdict(lambda: {'runs': set(), 'evidence': []})
    for v in range(n):
        for sym, c in children[v].items():
            e = edges[(state_of[v], sym, state_of[c])]
            e['runs'] |= support[c]; e['evidence'].extend(evidence[c])
    ended = defaultdict(set)
    for v in range(n):
        ended[state_of[v]] |= ends[v]
    return state_of[0], len(classes), edges, ended


def describe_states(n_states, edges):
    """Observable summary of each learned state = what was last seen on the way in."""
    seen = defaultdict(lambda: {'cart_service': set(), 'last_cart_q': set(), 'incoming': set()})
    for (s, (inp, out), t) in edges:
        d = seen[t]; d['incoming'].add(f'{inp}/{out}')
    # propagate last known observable values with a fixed-point over edges
    last = {s: {'svc': set(), 'q': set()} for s in range(n_states)}
    changed = True
    while changed:
        changed = False
        for (s, (inp, out), t) in edges:
            svc = {'down'} if inp.startswith('stop') else {'up'} if inp.startswith('start') else last[s]['svc'] or {'up'}
            q = {out} if out.startswith('q=') else last[s]['q']
            if not svc <= last[t]['svc'] or not q <= last[t]['q']:
                last[t]['svc'] |= svc; last[t]['q'] |= q; changed = True
    return {s: {'cart_service_last_set': sorted(last[s]['svc']),
                'last_cart_read': sorted(last[s]['q']) or ['not read yet'],
                'incoming': sorted(seen[s]['incoming'])} for s in range(n_states)}


def uncertainty_points(edges):
    """output_nondeterminism: same state+input, different outputs.
    hidden_state_split: same state+input+output, different successor states, i.e. runs that
    looked identical so far but whose futures differ (something unobserved distinguishes them)."""
    by_in = defaultdict(list)
    for (s, (inp, out), t), e in edges.items():
        by_in[(s, inp)].append({'output': out, 'to': t, 'runs': sorted(e['runs'])})
    res = []
    for (s, inp), alts in sorted(by_in.items()):
        outs = [a['output'] for a in alts]
        if len(set(outs)) > 1:
            res.append({'kind': 'output_nondeterminism', 'state': s, 'input': inp, 'alternatives': alts})
        for o in set(outs):
            same = [a for a in alts if a['output'] == o]
            if len(same) > 1:
                res.append({'kind': 'hidden_state_split', 'state': s, 'input': inp, 'output': o,
                            'alternatives': same})
    return res


def run_annotations(traces):
    """Per-run evidence limits after the failed add. Arithmetic attributions are marked inferred."""
    notes = {}
    for tr in traces:
        steps = tr['steps']
        idx = next((i for i, s in enumerate(steps) if 'tool_error' in s[1]), None)
        if idx is None:
            notes[tr['run']] = {'failed_add_observed': False}
            continue
        before_q = next(int(s[1][2:]) for s in reversed(steps[:idx]) if s[1].startswith('q='))
        after = steps[idx + 1:]
        direct = [(s, ev) for s in after if s[0].startswith('cart_read') for ev in s[2]]
        later_add = next((j for j, s in enumerate(after) if s[0].startswith('add(')), None)
        direct_before_add = [(s, ev) for s, ev in direct
                             if later_add is None or ev['t_end'] < after[later_add][2][0]['t_end']]
        changed = [ev for s, ev in direct_before_add if s[1] != f'q={before_q}']
        unchanged = [ev for s, ev in direct_before_add if s[1] == f'q={before_q}']
        n = {'failed_add_latency_s': steps[idx][2][0]['latency_s'], 'q_before_failed_add': before_q}
        if changed:
            first = changed[0]
            last_same = max((ev['read_interval_since_last_add_response_s'][0] for ev in unchanged), default=0.0)
            n['failed_add_effect'] = {
                'status': 'observed_directly',
                'change_located_between_s': [last_same, first['read_interval_since_last_add_response_s'][1]],
                'evidence': [f'{tr["run"]}{first["pointer"]}']}
        elif later_add is not None:
            q_add = int(re.search(r'q=(\d+)', after[later_add][0]).group(1))
            final = next(s for s in after[later_add:] if s[1].startswith('q='))
            q_final = int(final[1][2:])
            latest_unchanged = max((ev['read_interval_since_last_add_response_s'][0] for ev in unchanged), default=None)
            n['failed_add_effect'] = {
                'status': 'inferred_by_arithmetic_only',
                'reading': ('failed add likely persisted' if q_final == before_q + q_add + 1
                            else 'failed add not persisted before the later add' if q_final == before_q + q_add
                            else 'unexplained'),
                'assumption': f'later add(q={q_add}) applied exactly once; no direct read in between',
                'unchanged_until_s': latest_unchanged,
                'evidence': [f'{tr["run"]}{final[2][0]["pointer"]}']}
        else:
            horizon = max((ev['read_interval_since_last_add_response_s'][0] for ev in unchanged), default=None)
            n['failed_add_effect'] = {
                'status': 'not_observed_within_window',
                'unchanged_until_s': horizon,
                'meaning': 'no change seen up to this read start; NOT evidence of no future write'}
        notes[tr['run']] = n
    return notes


def db_corroboration(traces):
    """Do Valkey byte changes coincide with cart API value changes? Report, never repair."""
    rows = []
    for tr in traces:
        qs = [(ev['t_end'], s[1]) for s in tr['steps'] if s[1].startswith('q=') for ev in s[2]]
        for d in tr['db_reads']:
            if not d['bytes_changed_vs_previous_read']:
                continue
            before = [q for t, q in qs if t <= d['t_end']]
            rows.append({'db_read': f"{tr['run']}{d['pointer']}", 'latest_cart_api_value_before': before[-1] if before else None})
    return rows


def leave_one_out(traces, k=2):
    """Sanity check, not an evaluation: predict the first post-recovery read at >=10s for a held-out run."""
    rows = []
    for held in traces:
        steps = held['steps']
        tgt = next((i for i, s in enumerate(steps) if s[0].startswith('cart_read@[10')), None)
        if tgt is None:
            continue
        start, n_states, edges, _ = learn([t for t in traces if t is not held], k)
        cur = {start}
        for inp, out, _ in steps[:tgt]:
            cur = {t for (s, (i2, o2), t) in edges if s in cur and i2 == inp and o2 == out}
            if not cur:
                break
        pred = sorted({o2 for (s, (i2, o2), t) in edges if s in cur and i2 == steps[tgt][0]})
        rows.append({'held_out': held['run'], 'input': steps[tgt][0], 'truth': steps[tgt][1],
                     'predicted_output_set': pred or ['unknown (prefix not in model)'],
                     'truth_in_set': steps[tgt][1] in pred})
    return rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument('out_dir', type=Path)
    p.add_argument('--k', type=int, default=2)
    p.add_argument('--no-latency', action='store_true', help='drop response-latency bucket from add outputs')
    p.add_argument('--name', default='model.json')
    a = p.parse_args()
    traces = [symbolize(r, not a.no_latency) for r in RUNS]
    start, n_states, edges, ended = learn(traces, a.k)
    model = {
        'model_kind': 'non-deterministic Mealy-style automaton learned by k-tails over (input/output) symbols',
        'k': a.k,
        'initial_state': start,
        'n_states': n_states,
        'n_transitions': len(edges),
        'latency_in_output': not a.no_latency,
        'end_marker': {'symbol': END, 'meaning': 'observation window ended here; not a system state'},
        'states': {s: dict(d, observation_ended_here_for=sorted(ended[s]))
                   for s, d in describe_states(n_states, edges).items()},
        'transitions': [{'from': s, 'input': inp, 'output': out, 'to': t,
                         'support_runs': sorted(e['runs']), 'support': len(e['runs']),
                         'evidence': [f'{x["run"]}{x["pointer"]}' for x in e['evidence']]}
                        for (s, (inp, out), t), e in sorted(edges.items(), key=lambda kv: (kv[0][0], kv[0][1]))],
        'uncertainty_points': uncertainty_points(edges),
        'per_run_failed_add_annotations': run_annotations(traces),
        'not_established_by_these_traces': ['internal retry count', 'underlying exception type',
                                            'exact commit time', 'probability of late write',
                                            'causal attribution to one internal attempt'],
        'db_change_corroboration': db_corroboration(traces),
        'leave_one_out_sanity_check': leave_one_out(traces, a.k),
        'sources': [{'run': t['run'], 'source': t['source'], 'sha256': t['sha256'],
                     'symbols': [[i, o, len(ev)] for i, o, ev in t['steps']]} for t in traces],
        'excluded_runs': EXCLUDED,
        'hand_written_parts': ['event-to-symbol adapter (symbolize)', 'time and latency bucket edges',
                               'scope cut before checkout'],
        'never_used_as_input': sorted(IGNORED_KINDS) + ['test names', 'test pass/fail', 'assert messages'],
    }
    a.out_dir.mkdir(parents=True, exist_ok=True)
    (a.out_dir / a.name).write_text(json.dumps(model, ensure_ascii=False, indent=2))
    print(f'states={n_states} transitions={len(edges)} uncertainty_points={len(model["uncertainty_points"])}')


if __name__ == '__main__':
    main()
