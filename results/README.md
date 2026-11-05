# Results, provenance and frozen baseline

## Authoritative files

| Purpose | Location |
|---|---|
| Direct Spanish zero-shot baseline | `outputs/predictions/spanish.jsonl` (168/300 correct) |
| English source-language comparison | `outputs/predictions/english.jsonl` (172/300) |
| Adaptation 50 / 100 / 200 | `adapted_50.jsonl` (177), `adapted_100.jsonl` (172), `adapted.jsonl` (177), all under `outputs/predictions/` |
| Translate-test | `outputs/predictions/translated.jsonl` (178/300) |
| Original comparison and bootstrap intervals | `outputs/analysis/comparison.json` |
| Learning curve | `outputs/learning_curve/` |
| Current human review | `outputs/error_review_final/manual_review_all_conditions.csv` |
| Source/input/model provenance | `results/provenance/` |

Paths are relative to the repository root. `outputs/analysis/manual_review.csv` is the initial historical four-condition review, not the primary annotation sheet. Other local draft review directories are ignored. No old results were deleted or overwritten during organization.

## Preservation and reproduction

`frozen_results.json` contains SHA-256 hashes for 22 files: six prediction files, six corresponding metric files, two comparison JSON files, the learning-curve CSV, and seven provenance JSON files. Run `python scripts/verify_results.py` to confirm their bytes and metrics. This records accidental changes; it is not a security signature. Human review annotations are deliberately editable and excluded from the frozen record. Future results belong in new output directories and must not replace the original baseline.

Provenance was copied byte-for-byte from the completed local runs and preparation outputs. `environment_at_export.txt` captures installed packages at export time, not proof of exact historical package versions during each prior run. The historical run metadata also records its PyTorch version, device, configuration and training data hashes. Weights remain local and no retraining was performed for this cleanup.

The original English and 200-example runs selected checkpoints using validation accuracy. The later 50/100 runs used Transformers' `best` saving strategy, but recorded a null best-checkpoint path. Their final epochs were also their highest-validation-accuracy epochs (50: .5600 → .5633; 100: .5433 → .5500), so the exported final checkpoints match the intended selection for these runs. Future training uses epoch saving and explicit best-checkpoint loading to fix bookkeeping, without changing the stored experiment histories or results.

## What the evidence supports

English–Spanish accuracy gap: 1.33 percentage points. Gains over Spanish direct transfer: 50 examples +3.00, 100 +1.33, 200 +3.00, translate-test +3.33. Every gain interval includes zero. One optimizer seed and subset chain cannot establish a reliable ranking or a monotonic data-size effect. Two epochs per size also changes update count. The learning curve was added after inspecting the initial test results and is exploratory.

Adaptation changes class behavior: neutral correct counts fall 77 → 69 → 60 → 46 for 0/50/100/200 examples, while contradiction counts are 49 → 49 → 62 → 76. These are measured recall counts, not a causal explanation. Exact matching ID sets do not establish that all language translations preserve meanings.

## Review status and data concerns

The current 30-case sheet contains all five Spanish conditions, Spanish text, English references, machine translations, labels, correctness, selection groups and provisional observations. Human reviewer/category/explanation fields were empty when this bundle was prepared. Do not describe the observations as validated human findings. The selection manifest specifies eight lost 50-example improvements, eight neutral-as-contradiction cases, eight contradiction corrections and six fidelity candidates, with overlapping tags. Selection favors informative diagnostics, not representative prevalence estimates.

`test:4623` has an unrelated Spanish premise (German government cooperation) and English premise (being an outlaw). This discrepancy was verified directly in the cached `all_languages/test-00000-of-00001.parquet` from dataset revision `b8dd5d7af51114dbda02c0e3f6133f332186418e`; it is not introduced by NLLB or our language-code mapping. Also inspect `test:903` for a source hypothesis discrepancy and `test:4853`/`test:930` for conspicuous machine-translation changes. Keep original gold scoring as primary. Any exclusion or relabeling must be human-adjudicated, documented and reported separately as sensitivity analysis.
