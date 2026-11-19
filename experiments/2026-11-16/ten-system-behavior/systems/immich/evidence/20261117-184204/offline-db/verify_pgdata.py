"""Check this archived projection against the read-only PG14 volume from the run."""
import argparse
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import struct
from uuid import UUID


HERE = Path(__file__).resolve().parent


def row_payload(heap, location):
    block, slot = location
    page = memoryview(heap)[block * 8192:(block + 1) * 8192]
    lower = struct.unpack_from("<H", page, 12)[0]
    assert len(page) == 8192 and 1 <= slot <= (lower - 24) // 4
    item = struct.unpack_from("<I", page, 24 + 4 * (slot - 1))[0]
    offset, flags, length = item & 32767, (item >> 15) & 3, item >> 17
    assert flags == 1 and offset + length <= 8192
    row = page[offset:offset + length]
    return bytes(row[row[22]:])


def verify(read_file):
    report = json.loads((HERE / "business-rows.json").read_text())
    assert read_file("PG_VERSION").strip() == b"14"
    read_file = lru_cache(None)(read_file)
    for name, expected in report["file_sha256"].items():
        assert sha256(read_file(name)).hexdigest() == expected, name

    for asset in report["assets"]:
        uid = UUID(asset["asset_id"]).bytes
        data = row_payload(read_file("base/16384/18402"), asset["heap_location"])
        assert data.startswith(uid)
        for link in asset["album_links"]:
            data = row_payload(read_file("base/16384/17845"), link["heap_location"])
            assert data[:32] == UUID(link["album_id"]).bytes + uid

        data = row_payload(read_file("base/16384/17280"), asset["smart_search_heap_location"])
        assert len(data) == 34 and data[:18] == uid + b"\x01\x12"
        raw_size, external_size, value_id, toast_oid = struct.unpack_from("<IIII", data, 18)
        assert raw_size - 4 == external_size and toast_oid == 17283
        chunks = []
        for sequence, location in enumerate(asset["toast_chunk_heap_locations"]):
            chunk = row_payload(read_file("base/16384/17283"), location)
            chunk_id, chunk_sequence, header = struct.unpack_from("<III", chunk)
            assert (chunk_id, chunk_sequence) == (value_id, sequence)
            assert header & 3 == 0 and header >> 2 == len(chunk) - 8
            chunks.append(chunk[12:])
        value = b"".join(chunks)
        assert len(value) == external_size
        dimension, reserved = struct.unpack_from("<HH", value)
        assert dimension == asset["vector_dimensions"] and reserved == 0
        assert len(value[4:]) == dimension * 4
        assert (HERE / asset["embedding"]).read_bytes() == value[4:]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pgdata", type=Path, help="read-only copy or mount of this run's PGDATA")
    args = parser.parse_args()
    verify(lambda name: (args.pgdata / name).read_bytes())
    print("11 asset records and their vector payloads match the specified PG14 volume.")
