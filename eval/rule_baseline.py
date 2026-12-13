"""Keyword-rule baseline, written from training cues only. Shows how far rules get."""
import json, sys, re, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from generate_data import TIMES, ITEMS, NAMES
for line in open(sys.argv[1], encoding="utf-8"):
    r = json.loads(line); t = r["text"]
    vocab = {"alarm": TIMES, "order": ITEMS, "call": NAMES}[r["domain"]]
    v = re.findall(r"\b(" + "|".join(vocab) + r")\b", t)
    out = {"action": r["domain"], "values": v[:1], "backup": None}
    if re.search(r"vendam|venaam", t) and "maathu" not in t: out = {"action":"none","values":[],"backup":None}
    elif len(v) > 1 and re.search(r"illana|mudiyalana|kedaikkalana|edukkalana", t): out["backup"] = v[1]
    elif len(v) > 1 and re.search(r"first sonna|pazhaya", t): pass
    elif len(v) > 1 and "illa" in t: out["values"] = [v[-1]]
    elif len(v) > 1: out["values"] = v[:2]
    print(json.dumps({"id": r["id"], "output": json.dumps(out)}))
