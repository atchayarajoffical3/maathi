---
base_model: Qwen/Qwen3.5-4B
library_name: peft
language: [ta, en]
---
# maathi-qwen3.5-4b-lora (not yet trained)
LoRA adapter returning the final intent of a Tanglish instruction as JSON.
- Training: Adaption AutoScientist, supervised fine-tuning. Config: TODO (paste exported config)
- Data: Maathi contrast set, version TODO
- Intended use: research and prototypes for alarms, food orders, calls
- Not for: payments, medical, emergencies, or any action without user confirmation
- Limitations: templated data, three domains, typed text only
- Results: TODO. Add only measured numbers.
- Licence: check the base model licence before release
## Inference
    python src/predict.py data/test.jsonl out.jsonl --adapter <this repo, downloaded>
