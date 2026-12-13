"""Leakage and label checks. Exits non-zero on failure."""
import json, pathlib, collections
d = pathlib.Path(__file__).resolve().parents[1] / "data"
load = lambda n: [json.loads(l) for l in open(d / f"{n}.jsonl", encoding="utf-8")]
tr, dv, te = load("train"), load("dev"), load("test")
for a, b in [(tr, dv), (tr, te), (dv, te), (load("train_unpaired"), te), (load("train_unpaired"), dv)]:
    assert not {r["text"] for r in a} & {r["text"] for r in b}, "message leaked across splits"
for rows in (tr, dv, te):
    for r in rows:
        j = json.loads(r["completion"])
        assert all(v in r["text"] for v in j["values"]), r["id"]
    sizes = collections.Counter(r["group"] for r in rows)
    assert set(sizes.values()) == {6}, "every group needs six cues"
print("OK", len(tr), len(dv), len(te))
