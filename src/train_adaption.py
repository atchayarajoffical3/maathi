"""Train on AutoScientist with rows as-is (raw mode). Needs ADAPTION_API_KEY.
Follows the Adaption docs; NOT yet run against the live service.
python src/train_adaption.py data/train.jsonl"""
import csv, json, sys, tempfile, os
from adaption import Adaption
rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
path = os.path.join(tempfile.gettempdir(), "maathi_train.csv")
with open(path, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["instruction", "response"])
    w.writerows((r["prompt"], r["completion"]) for r in rows)
client = Adaption()
ds = client.datasets.upload_file(path, processing_mode="raw",
                                 column_mapping={"prompt":"instruction", "completion":"response"})
client.datasets.wait_for_completion(ds.dataset_id)
run = client.autoscientist.create(dataset_id=ds.dataset_id, model="Qwen/Qwen3.5-4B")
print("run id:", run.id)
run = client.autoscientist.wait_for_completion(run.id)
if run.status != "succeeded": raise SystemExit(f"{run.status}: {run.error}")
with client.autoscientist.with_streaming_response.download(run.id) as resp:
    resp.stream_to_file("best-checkpoint.tgz")
print("win rate:", run.best_win_rate)
