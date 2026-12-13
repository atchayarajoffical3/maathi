"""Build Maathi contrast groups. Labels come from rules, never from an LLM.
The Tanglish wording is a first draft: a fluent speaker must review it."""
import json, random, itertools, pathlib

SYSTEM = ('Read the Tanglish message and return only JSON: '
          '{"action":"alarm|order|call|none","values":[...],"backup":null or value}. '
          '"values" is what to do now. "backup" is used only if the first choice fails.')

TIMES = ["5","6","7","8","9","10","11"]
ITEMS = ["idli","dosa","pongal","parotta","chapati","upma","vada","poori"]
NAMES = ["Arun","Priya","Karthik","Divya","Selvam","Meena","Ravi","Anitha"]

# action -> (values, {split: {cue: [templates]}}). Test frames never appear in training.
FRAMES = {
 "alarm": (TIMES, {
  "train": {
   "keep":    ["{a} manikku alarm vei","naalaikku {a} manikku alarm set pannu"],
   "replace": ["{a} manikku alarm vei, illa {b} manikku vei","alarm {a} manikku pannu... illa illa, {b} manikku"],
   "backup":  ["{a} manikku alarm vei, illana {b} manikku vei","{a} manikku set pannu, mudiyalana {b} manikku"],
   "add":     ["{a} manikku alarm vei, {b} manikkum vei","{a} ku oru alarm, appuram {b} ku um oru alarm"],
   "cancel":  ["{a} manikku alarm vei... vendam, vittudu","{a} ku alarm pannu, illa venaam, cancel"],
   "revert":  ["{a} manikku vei, illa {b}, illa illa first sonnadhe vei","{a} ku pannu, {b} ku maathu, sari venaam pazhaya time ae irukkattum"]},
  "test": {
   "keep":    ["kaalaila {a} manikku ennai ezhuppu"],
   "replace": ["kaalaila {a} manikku ezhuppu, illa wait, {b} manikku ezhuppu"],
   "backup":  ["{a} manikku ezhuppu, adhu mudiyaati {b} manikku ezhuppu"],
   "add":     ["{a} manikku ezhuppu, {b} manikku innoru vaati ezhuppu"],
   "cancel":  ["{a} manikku ezhuppu... aiyo venda, ezhuppa vendam"],
   "revert":  ["{a} manikku ezhuppu, {b} nu maathu, illa munnadi sonna time dhaan correct"]}}),
 "order": (ITEMS, {
  "train": {
   "keep":    ["oru {a} order pannu","enakku {a} venum, order podu"],
   "replace": ["{a} order pannu, illa {b} order pannu","{a} podu... illa illa, {b} podu"],
   "backup":  ["{a} order pannu, illana {b} order pannu","{a} kedaikkalana {b} vaangu"],
   "add":     ["{a} order pannu, {b} um order pannu","{a} podu, koodave {b} um podu"],
   "cancel":  ["{a} order pannu... vendam, vittudu","{a} podu, illa venaam, cancel pannu"],
   "revert":  ["{a} podu, illa {b}, illa illa first sonnadhe podu","{a} order pannu, {b} ku maathu, sari venaam pazhayadhe irukkattum"]},
  "test": {
   "keep":    ["dinner ku {a} sollidu"],
   "replace": ["dinner ku {a} sollu, illa wait, {b} sollu"],
   "backup":  ["{a} sollu, adhu illaati {b} sollu"],
   "add":     ["{a} sollu, adhoda {b} serthu sollu"],
   "cancel":  ["{a} sollu... aiyo venda, onnum sollaadha"],
   "revert":  ["{a} sollu, {b} nu maathu, illa munnadi sonnadhu dhaan correct"]}}),
 "call": (NAMES, {
  "train": {
   "keep":    ["{a} ku call pannu","{a} kitta pesanum, call podu"],
   "replace": ["{a} ku call pannu, illa {b} ku pannu","{a} ku podu... illa illa, {b} ku podu"],
   "backup":  ["{a} ku call pannu, illana {b} ku pannu","{a} edukkalana {b} ku call pannu"],
   "add":     ["{a} ku call pannu, {b} ku um pannu","first {a} ku podu, appuram {b} ku um podu"],
   "cancel":  ["{a} ku call pannu... vendam, vittudu","{a} ku podu, illa venaam, cancel"],
   "revert":  ["{a} ku pannu, illa {b}, illa illa first sonnavangalukke pannu","{a} ku call, {b} ku maathu, sari venaam pazhaya aal ae irukkattum"]},
  "test": {
   "keep":    ["{a} number ku oru phone adi"],
   "replace": ["{a} ku phone adi, illa wait, {b} ku adi"],
   "backup":  ["{a} ku phone adi, avanga busy na {b} ku adi"],
   "add":     ["{a} ku phone adi, mudichittu {b} kum adi"],
   "cancel":  ["{a} ku phone adi... aiyo venda, yaarukkum adikkaadha"],
   "revert":  ["{a} ku adi, {b} nu maathu, illa munnadi sonna aal dhaan correct"]}}),
}
PREFIX = ["", "", "dei ", "please ", "konjam ", "hey ", "seekiram "]
SUFFIX = ["", "", " da", " pa", " please", " ok va"]

def label(action, cue, a, b):
    if cue == "cancel": return {"action": "none", "values": [], "backup": None}
    values = {"keep":[a], "replace":[b], "backup":[a], "add":[a,b], "revert":[a]}[cue]
    return {"action": action, "values": values, "backup": b if cue == "backup" else None}

def build(split, n_groups, seed, seen):
    rng, rows, g, tries = random.Random(seed), [], 0, 0
    while g < n_groups:
        tries += 1
        assert tries < n_groups * 50, "ran out of unique messages"
        action = list(FRAMES)[g % 3]
        values, frames = FRAMES[action]
        a, b = rng.sample(values, 2)
        pre, suf = rng.choice(PREFIX), rng.choice(SUFFIX)
        group = []
        for cue, templates in frames["train" if split != "test" else "test"].items():
            text = pre + rng.choice(templates).format(a=a, b=b) + suf
            group.append({"id": f"{split}-{g:05d}-{cue}", "group": f"{split}-{g:05d}",
                          "cue": cue, "domain": action, "prompt": SYSTEM + "\nMessage: " + text,
                          "completion": json.dumps(label(action, cue, a, b)), "text": text})
        if any(r["text"] in seen for r in group): continue   # no duplicate messages anywhere
        seen.update(r["text"] for r in group); rows += group; g += 1
    return rows

def unpaired(rows, seen, seed=9):
    """Ablation control: same size and cue mix, but values and wrapping differ per row."""
    rng, out, used = random.Random(seed), [], set()
    paired = {r["text"] for r in rows}
    held_out = seen - paired                      # dev and test messages
    for i, r in enumerate(rows):
        action, cue = r["domain"], r["cue"]
        values, frames = FRAMES[action]
        for _ in range(10000):
            a, b = rng.sample(values, 2)
            text = rng.choice(PREFIX) + rng.choice(frames["train"][cue]).format(a=a, b=b) + rng.choice(SUFFIX)
            if text not in used and text not in held_out: break
        else:
            raise RuntimeError("ran out of unique messages")
        used.add(text)
        out.append({"id": f"unpaired-{i}", "group": None, "cue": cue, "domain": action,
                    "prompt": SYSTEM + "\nMessage: " + text,
                    "completion": json.dumps(label(action, cue, a, b)), "text": text})
    rng.shuffle(out); return out

if __name__ == "__main__":
    out, seen = pathlib.Path(__file__).resolve().parents[1] / "data", set()
    out.mkdir(exist_ok=True)
    splits = {"train": build("train", 900, 1, seen), "dev": build("dev", 100, 2, seen),
              "test": build("test", 150, 3, seen)}
    splits["train_unpaired"] = unpaired(splits["train"], seen)
    for name, rows in splits.items():
        with open(out / f"{name}.jsonl", "w", encoding="utf-8") as f:
            for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(name, len(rows))
