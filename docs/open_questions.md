# Open Questions for the Researcher

These three decisions change the nature of the study. Per PHẦN 1 rule 11 and the brief's
"Chỉ dừng lại và hỏi tôi khi..." clause, I am surfacing rather than deciding them silently.

---

## Q1. What does an edge actually measure? (framing)

**Evidence.** The corpus is keyword counts and ±220-char context windows from annual and
sustainability reports. No operational, vendor, contract or systems data at scale.

**The problem.** The title says "ứng dụng FinTech" (FinTech *application/adoption*). The data
supports "FinTech *được đề cập*" (FinTech *disclosure*). A bank with a strong IR team and a bank
with strong engineering are indistinguishable here. Disclosure volume also rises mechanically
over the decade (5.1 → 16.6 technologies per bank-year), partly reflecting reporting-standard
changes rather than technology.

**Options**
- **(A) Disclosure-similarity framing (recommended).** Object of study = similarity in *FinTech
  disclosure portfolios*. Fully supported by the data. Adoption is discussed as an unverified
  latent construct, with press/jobs used as weak triangulation.
- **(B) Adoption framing.** Matches the title but asserts more than the corpus can bear; a
  referee would attack it.
- **(C) Two-layer framing.** Disclosure as the measured object, adoption as a validated subset
  restricted to context-confirmed implementation evidence (199 cells).

---

## Q2. How should Network B (implementation) be built?

**Evidence.** Context windows exist for 29,599 hits covering **199 of 270** bank-years.
Linguistic markers are present and separable: implementation markers (`đã`, `triển khai thành
công`, `đưa vào`, `vận hành`, `chính thức`) in 25.3% of contexts; planning markers (`sẽ`, `dự
kiến`, `kế hoạch`, `lộ trình`) in 9.0%; negation (`không`, `chưa`, `ngừng`) in 8.7%.
`keyword_hits_raw.csv` also carries a `tier` field (`core` 20,680 / `broad` 8,919).

**The problem.** (i) Coverage asymmetry: Network A can use 270 cells, a context-based Network B
only 199 — so differences between A and B would confound *method* with *sample*. (ii) There is
no ground truth, so the status classifier's accuracy is unknown.

**Options**
- **(A) Context-rule classifier on 199 cells (recommended).** Honest; report the asymmetry and
  additionally run Network A restricted to the same 199 cells as a matched comparison.
- **(B) `tier=core` as an implementation proxy on all 270 cells.** Full coverage, cruder
  construct (a specific keyword ≠ evidence of operation). Good as a *robustness arm*.
- **(C) Drop Network B.** Loses a brief requirement; not recommended.

---

## Q3. What to do about Network C (technology co-use / shared vendor)?

**Evidence.** `jobs_cleaned.csv` has `fintech_vendors` populated in **30 of 592 rows**, naming
**5 vendors** (temenos 24, backbase 2, fico;nice actimize 2, temenos;fis 1, smartpay 1),
concentrated in 2025–2026. `press_signals.csv` has a `fintech_vendors` column, largely null.

**The problem.** Shared-vendor edges would rest on a handful of bank pairs in two years. The
brief itself forbids the tempting shortcut: *"Không suy diễn từ việc hai ngân hàng cùng đề cập
một công nghệ."*

**Options**
- **(A) Drop Network C (recommended).** Record in Limitations with the exact counts, and name
  the data that would be needed (procurement disclosures, vendor press releases, core-banking
  vendor registries).
- **(B) Descriptive-only version.** A bipartite bank–vendor diagram for 2025–2026, explicitly
  labelled underpowered, with no centrality or community statistics computed on it.

---

## My recommendation

**Q1 → (A)**, **Q2 → (A)** with (B) as a robustness arm, **Q3 → (A)**.

This keeps every published number defensible and still satisfies the brief's network
requirements (two networks, full robustness suite), with Network C's absence *documented as a
data finding* rather than concealed.

**Meanwhile I am proceeding** with phases 2, 4, 6–12 under these recommended defaults, since
none of them is invalidated by a different choice on Q1–Q3 — only the framing text and the
Network B cell set would change. Say the word if you prefer different options.
