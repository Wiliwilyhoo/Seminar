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

## How to label

1. Open `validation_sample.csv`.
2. Read `evidence_text` and fill `manual_status` with one of `IMPLEMENTED` / `PLANNED` / `MENTIONED` / `GENERIC` / `NEGATED`.
3. **Do not look at the `implementation_status` column while labelling** - it is the prediction under test. Hide or delete it in your editor if helpful.
4. Run `python src/11_validation_metrics.py --score`.

Metrics are computed on the labelled sample only, with Wilson intervals and the sample size beside every figure, so they cannot be mistaken for corpus-wide performance.