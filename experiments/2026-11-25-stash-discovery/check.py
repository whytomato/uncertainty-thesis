"""Replay the freeze and compare the automatic fields with independent state readbacks."""
from collections import Counter
from run import HERE, audit, assess, digest, features, fit, load


def main():
    frozen = load(HERE / "frozen.json")
    train = load(HERE / "discovery.json")
    test = load(HERE / "validation.json")
    assert digest(HERE / "discovery.json") == frozen["discovery"]
    assert set(r["ref"] for r in train).isdisjoint(r["ref"] for r in test)
    assert len({r["audit"]["stashBefore"] for r in train + test}) == len(train + test)
    assert frozen["predicates"] == fit([features(r) for r in train], list(train[0]["before"]), [])
    assert assess(frozen["predicates"], test) == load(HERE / "evaluation.json")

    # Fit a lookup on discovery records only; contradictory training outcomes abstain.
    for field in ["0.exit", "0.stdout"]:
        lookup = {}
        for row in train:
            signal = features(row)["output"][field]
            lookup.setdefault(signal, set()).add(audit(row)["treeOK"])
        counts = Counter()
        for row in test:
            possible = lookup.get(features(row)["output"][field], set())
            actual = audit(row)["treeOK"]
            label = "undecided" if len(possible) != 1 else ("matched" if actual in possible else "contradicted")
            counts[label] += 1
        print(field, "-> write-tree:", dict(counts))

    for row in test:
        state = audit(row)
        assert state["treeOK"] == (row["audit"]["unmerged"] == "")
        assert state["stashKept"] == bool(row["steps"][2]["out"])
    print("Outcomes (pop OK, tree OK, stash kept, partial):",
          dict(Counter(tuple(audit(r).values()) for r in test)))


if __name__ == "__main__":
    main()
