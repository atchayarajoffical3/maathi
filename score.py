"""Score predictions: python eval/score.py data/test.jsonl preds.jsonl
preds.jsonl rows: {"id": ..., "output": "<raw model text>"}"""
import json, sys, collections, random

def parse(text):
    try:
        j = json.loads(text.strip())
        return j if isinstance(j, dict) and {"action","values","backup"} <= set(j) else None
    except Exception: return None

def score(gold, preds):
    ok, groups, by_cue = [], collections.defaultdict(list), collections.defaultdict(list)
    first = {g["group"]: json.loads(g["completion"])["values"][0] for g in gold if g["cue"] == "keep"}
    valid = stale = stale_n = 0
    for g in gold:
        want, got = json.loads(g["completion"]), parse(preds.get(g["id"], ""))
        valid += got is not None
        hit = got == want
        ok.append(hit); groups[g["group"]].append(hit); by_cue[g["cue"]].append(hit)
        if g["cue"] in ("replace", "cancel"):
            stale_n += 1
            stale += bool(got and isinstance(got["values"], list) and first[g["group"]] in got["values"])
    whole = [all(v) for v in groups.values()]
    rng = random.Random(0)
    boot = sorted(sum(rng.choices(whole, k=len(whole))) / len(whole) for _ in range(2000))
    return {"n": len(gold), "exact_match": sum(ok)/len(ok), "group_accuracy": sum(whole)/len(whole),
            "group_accuracy_95ci": [boot[50], boot[1949]], "stale_value_rate": stale/max(stale_n,1),
            "valid_json": valid/len(gold), "by_cue": {k: sum(v)/len(v) for k, v in by_cue.items()}}

if __name__ == "__main__":
    gold = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
    preds = {p["id"]: p["output"] for p in map(json.loads, open(sys.argv[2], encoding="utf-8"))}
    print(json.dumps(score(gold, preds), indent=2))
