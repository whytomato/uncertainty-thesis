"""Run in the original isolated Immich lab. Each upload uses a fresh user and album."""
import argparse
import json
from pathlib import Path
import sys
import time
from uuid import UUID


def observe(sul, pre_read):
    upload = sul.call("POST", "/assets", data=sul.meta,
                      files={"assetData": ("square.png", sul.pic, "image/png")})
    start = time.monotonic()
    if upload["status"] != "created":
        raise ValueError("expected a newly created asset")
    sul.aid = str(UUID(upload["id"]))
    record = {"asset": sul.aid, "query": sul.qid, "mode": "paired" if pre_read else "control"}

    def vector():
        begin = time.monotonic() - start
        rows = sul.sql(f"""SELECT "assetId" FROM smart_search WHERE "assetId"='{sul.aid}'""", "immich")
        end = time.monotonic() - start
        if rows not in ([], [{"assetId": sul.aid}]):
            raise ValueError("unexpected vector readback")
        return {"start": begin, "end": end, "present": bool(rows), "event": sul.eid}

    record["before"] = vector() if pre_read else None
    begin = time.monotonic() - start
    result = sul.call("POST", "/search/smart", {"query": "red square", "page": 1, "size": 20})
    end = time.monotonic() - start
    hit = any(item["id"] == sul.aid for item in result["assets"]["items"])
    record["search"] = {"start": begin, "end": end, "hit": hit, "event": sul.eid}
    record["after"] = vector()
    if hit:
        sul.call("PUT", f"/albums/{sul.album}/assets", {"ids": [sul.aid]})
    record["album_linked"] = sul.snapshot()["album_linked"]
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lab", type=Path, help="ten-system-behavior directory")
    parser.add_argument("output", type=Path, help="new evidence directory")
    args = parser.parse_args()
    sys.path.insert(0, str(args.lab.resolve() / "systems/immich"))
    from run import Stack, SUL

    args.output.mkdir(parents=True, exist_ok=False)
    stack = Stack(args.output)
    try:
        stack.start()
        sul = SUL(args.output, stack)
        try:
            with (args.output / "alignment.jsonl").open("x", encoding="utf-8") as output:
                for group in range(4):
                    for pre_read in ((False, True) if group % 2 == 0 else (True, False)):
                        sul.pre()
                        try:
                            row = observe(sul, pre_read)
                            output.write(json.dumps(dict(group=group, **row)) + "\n")
                            output.flush()
                        finally:
                            sul.post()
        finally:
            sul.close()
    finally:
        stack.close()


if __name__ == "__main__":
    main()
