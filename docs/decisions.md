# Research Decisions (researcher-approved 2026-12-07)

| # | Question | Decision | Consequence |
|---|---|---|---|
| Q1 | Framing | **Disclosure similarity**. Edges measure similarity of *disclosed* FinTech portfolios. Adoption treated as an unverified latent construct. | Title/abstract must say "được đề cập trong báo cáo" (as disclosed). All 270 cells usable. No adoption claims. |
| Q2 | Network B | **Context-rule classifier on 199 cells** (IMPLEMENTED/PLANNED/GENERIC/NEGATED). | Plus a matched Network A restricted to the same 199 cells, so A-vs-B differences are not confounded with sample. |
| Q3 | Network C | **Not constructed.** | Limitations states exact counts (30/592 rows, 5 vendors, 2025–26) and names the data required for future work. |

| Q4 | **2026 inclusion** (decided 2026-12-07, superseding the earlier exclusion) | **Include 2026 in the main network**, measured from press coverage. | No annual report for fiscal 2026 exists (they publish in 2027): `documents_log` holds 0 annual reports and 1,073 news items. The panel therefore spans 2016–2026 (297 bank-year cells), with a sixth coverage state `NEWS_ONLY` and a `source_regime` column on every output so the instrument change stays visible. Robustness check R9 reports the headline trend with 2026 in, with it out, and with the technology set held fixed. |

### Q4 — what the researcher should know when reading 2026

The decision is implemented in full, and the data does not hide what it costs:

- **2026 is measured with a different instrument.** Press coverage, not bank disclosure.
- **At 2025, where both instruments observe the same 19 banks**, news-derived breadth
  averages **3.68** technologies against **18.21** from annual reports (ratio 0.20), and
  the two rank banks **differently** (Spearman **−0.106**). News is not a weaker proxy for
  disclosure — it measures what journalists wrote about.
- **17 of 25 technologies** are reachable from 2026 press coverage; the other 8 are coded
  `NaN`, never 0, because no disclosure document exists to check them against.
- **2026 carries no implementation evidence** (`implemented` is `NaN` for every 2026 cell):
  the context classifier runs on report text, which does not exist for 2026.
- Consequently **any 2026-vs-2025 movement confounds the instrument with the phenomenon**
  and must not be read as banks changing behaviour.

Seed 42 throughout. `Data/` is read-only.
