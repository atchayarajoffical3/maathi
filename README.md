# Maathi: Final-Intent Tracking for Tanglish Instructions

Reads one typed Tamil-English message and returns what the user finally wants, as JSON.
"5 manikku alarm vei, illa 6" -> set 6. "5 manikku vei, illana 6" -> set 5, backup 6.

**Status:** data, checks, rule baseline and scorer run. No model has been trained yet.
Template wording has not been reviewed by a fluent speaker.

## Install
    pip install -r requirements.txt

## Data
    python src/generate_data.py
    python src/validate_data.py

## Baselines
    python eval/rule_baseline.py data/test.jsonl > rules.jsonl
    python eval/score.py data/test.jsonl rules.jsonl
    python src/predict.py data/test.jsonl base.jsonl
    python eval/score.py data/test.jsonl base.jsonl

## Train (needs ADAPTION_API_KEY; uses credits; not yet run live)
    python src/train_adaption.py data/train.jsonl
    mkdir -p adapter && tar xf best-checkpoint.tgz -C adapter
Ablation: repeat with data/train_unpaired.jsonl.

## Evaluate
    python src/predict.py data/test.jsonl tuned.jsonl --adapter adapter
    python eval/score.py data/test.jsonl tuned.jsonl
(If the archive has a subfolder, point --adapter at the folder with adapter_config.json.)

## Not yet included
Six-example prompt baseline, Adaptive Data experiment, human-written test set.

## Cards and licences
docs/MODEL_CARD.md, docs/DATASET_CARD.md. Code: Apache-2.0 (LICENSE). Data: CC BY 4.0.
