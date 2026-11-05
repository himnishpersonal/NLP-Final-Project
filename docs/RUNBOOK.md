# English–Spanish XNLI cross-lingual transfer

Research question: how does English-trained XLM-R transfer to Spanish, and how do 200 labeled Spanish examples compare with translating Spanish inputs into English?

This repository includes completed seed-42 experiment results, predictions, and provenance. Model weights remain local. Use Python 3.11 or 3.12. Install a CUDA-enabled PyTorch build appropriate for your NVIDIA driver using https://pytorch.org/get-started/locally/, then install the remaining requirements:

```sh
python -m venv .venv
# Activate the environment for your OS, then:
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/prepare_data.py
python scripts/audit_lengths.py
```

Run commands from the repository root. The source modules separate data alignment, metrics, model loading, and file utilities; command scripts orchestrate those modules. Data, caches and models are ignored by Git; selected predictions and analyses are intentionally shared. Preparation resolves the dataset revision to a commit and records sample IDs, hashes and counts in `data/prepared/manifest.json`. Preserve that manifest with the results and package-version log (`python -m pip freeze`). Existing prepared data and prediction files are protected against accidental overwrite.

## Data controls

Use `facebook/xnli`, `all_languages`. Premises are looked up by language; hypothesis language and translation arrays are explicitly zipped and validated. Generated IDs identify split and source row position within the pinned revision. Each of the 300 underlying test examples has both English and Spanish versions, with 100 per class. Labels are 0 entailment, 1 neutral, 2 contradiction. This is stratified evaluation, not a random estimate weighted to the full benchmark distribution.

English training uses 10,000 balanced examples. Spanish adaptation uses 200 examples (67/67/66). Validation uses 300 different underlying rows (100 per class), aligned across languages. Validation premises that occur in test are excluded; adaptation premises are excluded from model-selection validation. Exact English sentence-pair matches against all official held-out examples are excluded from training. These checks do not establish absence of semantic near duplicates or pretraining contamination. The official splits are never merged for training. Freeze manifests before experiments and never tune against the test predictions.

Length auditing measures full pair lengths at 128, 256 and 512 tokens. Inspect the affected cases before freezing `max_length`; use the same chosen length in both training configs and all evaluation commands. No examples are silently removed for length. Evaluation truncates the longer sentence first; report this limitation, particularly when comparing translated lengths.

## Explicit training commands (CUDA)

```sh
python scripts/train.py --config configs/english.yaml --benchmark-steps 100
python scripts/train.py --config configs/english.yaml
python scripts/train.py --config configs/spanish_adapt.yaml
```

The benchmark is an actual short training run saved in its own directory; the full English run starts fresh. Peak allocated VRAM, elapsed time, steps, hardware, source checkpoint and validation history are logged in `experiment.json`. Whole-run seconds per step includes evaluation and saving overhead. Epoch selection uses validation accuracy; ties retain the earlier best checkpoint. See results/README.md for checkpoint bookkeeping in the historical 50/100 runs. Default training uses batch 8, learning rate 2e-5, two epochs, FP16, AdamW defaults, weight decay .01 and warmup ratio .06. If memory is insufficient, use batch 4 with accumulation 2; enable gradient checkpointing if necessary. Apply the same setup to both conditions and record changes before full runs.

Optional Spanish runs use `--seed 43` and `--seed 44` with the same 200 adaptation examples and English checkpoint. This tests optimizer/data-order variability, not adaptation-subset variability. Report each run and their mean/range; paired bootstrap intervals for one run do not quantify training randomness. No sequential adaptation occurs. Evaluate Spanish checkpoints on English as an optional forgetting diagnostic.

## Translation and prediction

```sh
python scripts/evaluate.py --checkpoint outputs/english/seed_42 --data data/prepared/test_en.jsonl --output outputs/predictions/english.jsonl
python scripts/evaluate.py --checkpoint outputs/english/seed_42 --data data/prepared/test_es.jsonl --output outputs/predictions/spanish.jsonl
python scripts/evaluate.py --checkpoint outputs/spanish/seed_42 --data data/prepared/test_es.jsonl --output outputs/predictions/adapted.jsonl
python scripts/translate.py
python scripts/evaluate.py --checkpoint outputs/english/seed_42 --data data/translated/test_es_en.jsonl --output outputs/predictions/translated.jsonl
python scripts/analyze.py --english outputs/predictions/english.jsonl --spanish outputs/predictions/spanish.jsonl --adapted outputs/predictions/adapted.jsonl --translated outputs/predictions/translated.jsonl --output outputs/reproduction/analysis
```

NLLB distilled 600M translates the premise and hypothesis independently using Spanish `spa_Latn` and English `eng_Latn`. Four-beam deterministic decoding is cached with model revision and input hash; rerunning resumes completed records. Source strings over the translation limit or output-cap hits raise an error for review. NLLB and XLM-R are run in separate processes to avoid simultaneous GPU memory use. Real machine translation is used, never the existing English XNLI reference. Translation can change the valid relation between sentences, so primary scoring against original labels measures the combined translation/classification pipeline. Flag those cases during manual review; do not silently correct labels to improve scores.

Metrics include accuracy, macro-F1 over all three labels, and confusion matrices (rows gold, columns predicted). Comparison joins require matching IDs and gold labels. Gains are in percentage points with 10,000 paired bootstrap samples, seed 42. The transfer gap is English minus Spanish accuracy; gains are adapted/translated minus Spanish direct transfer. Intervals are conditional on the fitted checkpoints and this test sample. Shared premises can create dependence beyond pair alignment; report that limitation.

The analysis command creates JSON comparisons, PNG plots, and a blank human-review CSV covering up to 30 help/harm/persistent-error cases. Manually assign negation, quantifier, ambiguity, syntax, translation or annotation categories and explanations. No causal failure label is assigned automatically. Preserve bilingual uncertainty. Cases are selected for qualitative analysis and are not a representative estimate of failure-category prevalence.

## References and submission

- XNLI: https://aclanthology.org/D18-1269/
- XLM-R: https://aclanthology.org/2020.acl-main.747/
- Dataset: https://huggingface.co/datasets/facebook/xnli
- Translation model and CC BY-NC 4.0 license: https://huggingface.co/facebook/nllb-200-distilled-600M

Use the Colab notebook to invoke these same scripts. Mount persistent storage and set output paths there before GPU runs. Prepare a 6–8-page NeurIPS 2026 report plus references and a 5–6-minute video; add 5–10 relevant literature citations. Submit code and report PDF, with the unlisted video link near the top; exclude datasets, checkpoint weights, translation caches and video files. The report outline contains placeholders, not fabricated findings.

## M3 Mac (16 GB)

Use `configs/english_mac.yaml` and `configs/spanish_adapt_mac.yaml`. These use FP32 on MPS, microbatch 1, accumulation 8 and gradient checkpointing. This configuration completed English training and all Spanish adaptation runs on the 16 GB M3 Mac. Mac outputs are separate from CUDA outputs. Benchmark runs skip checkpoint saving; full runs still save checkpoints. MPS logging records current allocation at completion, not peak allocation.

```sh
.venv/bin/python -c 'import torch; print(torch.backends.mps.is_available())'
.venv/bin/python scripts/prepare_data.py
.venv/bin/python scripts/audit_lengths.py
.venv/bin/python scripts/train.py --config configs/english_mac.yaml --benchmark-steps 50
# After inspecting lengths, memory pressure and measured time:
.venv/bin/python scripts/train.py --config configs/english_mac.yaml
.venv/bin/python scripts/train.py --config configs/spanish_adapt_mac.yaml
```

MPS must report True in your Terminal. Restricted agent sessions may not expose the GPU. Training requires GPU access and will fail rather than silently train on CPU. Evaluation and translation automatically use MPS when available. Use the Mac checkpoint paths for evaluation. Benchmark seconds per step includes validation, so it is not a pure training-throughput estimate. Preserve `experiment.json` and the dataset manifest with your results.

## Exploratory Spanish adaptation learning curve

This extension compares 0/50/100/200 labeled Spanish examples against translate-test. It was specified after observing the initial 200-example test results, so describe it as exploratory. Freeze the design before additional runs and do not choose sizes or hyperparameters based on the new test scores. The original English training, 200-example adaptation, test set, translation cache, and manual-review sheet are preserved.

```sh
python scripts/prepare_learning_curve.py
python scripts/train.py --config configs/spanish_adapt_50_mac.yaml
python scripts/train.py --config configs/spanish_adapt_100_mac.yaml
python scripts/evaluate.py --checkpoint outputs/mac/spanish_50/seed_42 --data data/prepared/test_es.jsonl --output outputs/predictions/adapted_50.jsonl
python scripts/evaluate.py --checkpoint outputs/mac/spanish_100/seed_42 --data data/prepared/test_es.jsonl --output outputs/predictions/adapted_100.jsonl
python scripts/analyze_learning_curve.py --run 50 42 outputs/predictions/adapted_50.jsonl --run 100 42 outputs/predictions/adapted_100.jsonl --run 200 42 outputs/predictions/adapted.jsonl
```

Nested subsets use 17/17/16 and 34/33/33 examples per label, contained in the original 67/67/66 parent. The subset seed is 42 and independent of optimizer seeds; the parent hash, evaluation hashes, selected IDs and class counts are recorded in `data/prepared/learning_curve_manifest.json`. Preparation verifies disjoint evaluation IDs and refuses incompatible existing manifests. Keep this manifest with your results.

Every adaptation run starts from `outputs/mac/english/seed_42`. Two epochs, learning rate, effective batch size and validation selection policy are held constant. Optimizer steps, token counts and learning-rate schedules differ as a consequence of sample size. This is a fixed-epoch learning curve; do not claim it isolates data quantity from optimization budget. The original 200-example seed-42 checkpoint is reused, not retrained.

If feasible, add optimizer seeds 43 and 44 for **each** size (50, 100 and 200) using `--seed 43` / `--seed 44` on the corresponding training command. Evaluate each checkpoint into a unique prediction file and supply another `--run SIZE SEED FILE` to the analysis command. Use `--output outputs/learning_curve_replicated` for the expanded analysis. Seed replication holds subset membership constant and measures training randomness only. Report all runs, mean/range/SD across seeds, and per-run paired confidence intervals. Do not treat several predictions for the same example as independent test observations. Seed-42 output alone has no estimate of training variability.

CUDA configs without the `_mac` suffix are also provided. New analysis exports a CSV, JSON and learning-curve plot under `outputs/learning_curve/`. It does not overwrite the original 30-case manual-review CSV. Complete that review, including translation fidelity and the neutral-versus-contradiction tradeoff. Extra sizes do not replace human analysis or require additional languages.

Checkpoint storage policy: new runs save model weights only when validation accuracy improves and retain one best checkpoint, plus the final exported model. Optimizer/scheduler resume states are not saved. At least 4 GiB free space is required before a full run. Earlier experiments used larger optimizer-state checkpoints; only remove their intermediate checkpoint directories after verifying and preserving final model exports and experiment logs. A disk-full save failure does not establish that the final checkpoint was saved successfully; rerun the short adaptation after freeing space. Failed 50-example run artifacts have been preserved separately if present.

## Preserve published results

The defaults correspond to existing published predictions; rerunning inference into those paths is intentionally blocked. For a fresh experiment, use new checkpoint roots in copied configs and pass new `--output` paths such as `outputs/reproduction/predictions/`. Analysis also refuses existing directories, protecting manual annotations. Use `--revision` with the commit in `results/provenance/dataset_manifest.json` to reproduce dataset selection. The committed Colab notebook uses a separate persistent run root.

Verify existing results without models or retraining: `python scripts/verify_results.py`. To reproduce plots from predictions, use a new analysis output directory. The authoritative five-condition human review is `outputs/error_review_final/manual_review_all_conditions.csv`; earlier review files are historical. To create a new review packet while preserving available annotations, use `python scripts/error_analysis.py --existing-review outputs/error_review_final/manual_review_all_conditions.csv --output outputs/reproduction/review`.
