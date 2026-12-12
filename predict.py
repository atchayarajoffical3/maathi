"""python src/predict.py data/test.jsonl preds.jsonl [--adapter DIR]"""
import argparse, json, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
p = argparse.ArgumentParser()
p.add_argument("data"); p.add_argument("out"); p.add_argument("--adapter")
p.add_argument("--base", default="Qwen/Qwen3.5-4B")
a = p.parse_args()
tok = AutoTokenizer.from_pretrained(a.base)
model = AutoModelForCausalLM.from_pretrained(a.base, dtype="auto", device_map="auto")
if a.adapter: model = PeftModel.from_pretrained(model, a.adapter)
model.eval()
with open(a.out, "w", encoding="utf-8") as f:
    for line in open(a.data, encoding="utf-8"):
        r = json.loads(line)
        ids = tok.apply_chat_template([{"role":"user","content":r["prompt"]}], add_generation_prompt=True,
                                      enable_thinking=False, return_tensors="pt", return_dict=True).to(model.device)
        with torch.no_grad():
            gen = model.generate(**ids, max_new_tokens=80, do_sample=False)
        text = tok.decode(gen[0][ids["input_ids"].shape[1]:], skip_special_tokens=True)
        f.write(json.dumps({"id": r["id"], "output": text}) + "\n")
