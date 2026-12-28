# Validation Sample

300 records, stratified by predicted status x period x bank tier x technology category, seed 42.

## Allocation by predicted status

| implementation_status   |   sampled |   corpus % |
|:------------------------|----------:|-----------:|
| MENTIONED               |       127 |       65.9 |
| IMPLEMENTED             |        60 |       12.6 |
| PLANNED                 |        55 |       13.8 |
| GENERIC                 |        36 |        7.2 |
| NEGATED                 |        22 |        0.5 |

Rare classes are deliberately oversampled relative to the corpus: a simple random sample would contain roughly one NEGATED record and support no inference about that class.

## Allocation by period and bank tier

| period    |   large |   mid |   small |
|:----------|--------:|------:|--------:|
| 2016-2018 |      23 |    21 |      16 |
| 2019-2021 |      28 |    21 |      22 |
| 2022-2025 |     102 |    41 |      26 |

## Labelling status

**300/300 labelled.** `manual_status` was produced by **Claude Opus (AI), not a human
reader**, at the author's explicit request; the `label_source` column records this. The
resulting figures (accuracy 0.347, kappa 0.172) are therefore **self-grading, not
independent validation** — the classification rules and the reference labels share one
source. `manual_status_v1` holds a first pass (accuracy 0.310) made before a codebook
mismatch on awards was corrected; both columns are kept so the correction is auditable.

To turn this into real validation, an independent human reader should re-label at least
part of the sample and report kappa against the AI labels.

## How to label

1. Open `validation_sample.csv`.
2. Read `evidence_text` and fill `manual_status` with one of `IMPLEMENTED` / `PLANNED` / `MENTIONED` / `GENERIC` / `NEGATED`.
3. **Do not look at the `implementation_status` column while labelling** - it is the prediction under test. Hide or delete it in your editor if helpful.
4. Set `SCORE_MODE = True` in the parameter cell of `notebooks/11_validation_metrics.ipynb` and re-run it.

A blind, resumable labelling helper is provided: run `python notebooks/label_validation_sample.py --labeller "<your name> (human)"`. It refuses to write labels without `--labeller`, stamps `label_source`, and preserves any previous pass in `manual_status_v1`. It hides the prediction, saves after every record, and can be stopped and resumed at any time.

Metrics are computed on the labelled sample only, with Wilson intervals and the sample size beside every figure, so they cannot be mistaken for corpus-wide performance.