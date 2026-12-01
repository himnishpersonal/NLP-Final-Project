# English–Spanish XNLI transfer

**Question:** How well does English-trained XLM-R transfer to Spanish, and how do adaptation with 50/100/200 labeled Spanish examples and translate-test affect accuracy?

The seed-42 experiments and the targeted 30-example human error review are complete. The English model was trained on 10,000 examples; all conditions use the same 300 held-out underlying examples, balanced by label. The smaller adaptation sets are nested within the original 200.

| Evaluation condition                              | Accuracy | Macro-F1 |
| ------------------------------------------------- | -------: | -------: |
| English checkpoint → English                      |   57.33% |   0.5716 |
| English checkpoint → Spanish (zero-shot baseline) |   56.00% |   0.5560 |
| Spanish adaptation: 50                            |   59.00% |   0.5906 |
| Spanish adaptation: 100                           |   57.33% |   0.5742 |
| Spanish adaptation: 200                           |   59.00% |   0.5845 |
| Translate-test (NLLB → English checkpoint)        |   59.33% |   0.5934 |

All reported gains over the Spanish zero-shot baseline have paired 95% intervals including zero. There is no established winning method. The learning curve is exploratory: it was added after initial test inspection, uses one seed/subset chain, and holds epochs rather than optimizer updates constant.

## Start here

- [Results and baseline preservation](results/README.md): authoritative artifacts, caveats, and review status.
- [Runbook](docs/RUNBOOK.md): setup, Mac/CUDA commands, seeds, data safeguards and reproduction.
- [Colab runner](notebooks/colab_runner.ipynb): optional GPU orchestration; no need to use Colab for analysis.
- [30-case human review](outputs/error_review_final/manual_review_all_conditions.csv) and [readable packet](outputs/error_review_final/review_packet.md).
- [Report outline](report/outline.md).

## Verify without retraining

Use Python 3.11/3.12. Create/activate a virtual environment, install `requirements.txt`, then run:

```sh
python scripts/verify_results.py
```

The submission repository does not include the development test suite. Result verification checks frozen file hashes, the six conditions' test IDs and labels, and metrics recomputed from saved predictions. Model weights, full datasets and translation-model inference are not required for this check. GPU model loading/training is separately exercised by the runbook.

## Repository organization

- `src/`: language alignment, nested subsets, metrics, prediction analysis, plotting, model loading and file utilities.
- `scripts/`: explicit commands for preparation, training, translation, evaluation, analysis, review and provenance export.
- `configs/`: English and 50/100/200 Spanish adaptation settings for Mac and CUDA.
- `outputs/predictions/`, `outputs/analysis/`, `outputs/learning_curve/`: shareable predictions, historical original results and exploratory extension.
- `outputs/error_review_final/`: completed human annotations in `manual_review_all_conditions.csv`. The CSV is the authoritative review record; the accompanying Markdown packet was generated before annotation and may still contain pending placeholders.
- `results/`: checksums, provenance and documentation. `data/`, `outputs/mac/`, caches, weights and review drafts stay local.

The original baseline is **the English-trained checkpoint evaluated directly on Spanish**, represented by `outputs/predictions/spanish.jsonl`. It is never replaced by the highest-scoring condition. Existing predictions and analyses are protected from overwrite; use new output paths for reproduction.

## Research and submission notes

Track: **Cross-Lingual Transfer**. Training used full fine-tuning of XLM-R and its classifier. XLM-R already had multilingual pretraining; “English-only” refers to supervised NLI training. Translate-test uses actual NLLB translations, not XNLI's English references. Report translation/source-data issues, one-seed uncertainty, and the class tradeoffs. Do not silently remove disputed test cases or alter primary metrics.

The 30-case review contains targeted examples of regressions, corrections and translation-fidelity problems. Cases were selected to cover specific prediction patterns, not sampled randomly, so the review is not representative and cannot estimate failure prevalence. One English–Spanish premise mismatch was verified in the cached Hugging Face release; see results documentation. The manually completed review should be reported as qualitative evidence, with uncertainty and source/translation issues noted.

For Canvas, package code and the 6–8-page NeurIPS 2026 report, with the unlisted 5–6-minute video link near the top. Exclude datasets, model weights and video files. Prediction/review files include dataset text and should be omitted from the submission ZIP unless permitted; they are shared here for partner analysis. Cite external sources and assistance according to the checked course policy.

References: [XNLI](https://aclanthology.org/D18-1269/), [XLM-R](https://aclanthology.org/2020.acl-main.747/), [dataset](https://huggingface.co/datasets/facebook/xnli), [NLLB model and CC BY-NC 4.0 license](https://huggingface.co/facebook/nllb-200-distilled-600M).
