# Comparison with the Anthropic Economic Index (2026)

An independent check of the AI applicability scores against newer public data. It does not replace the
published scores: the Copilot completion and impact scope measurements cannot be updated from public data.

## Findings

1. **The published scores reproduce exactly** from the files in this repository (maximum error 1.7e-16).
2. **Occupation rankings broadly agree across products.** Spearman correlation between the applicability
   score and AEI observed exposure is 0.60 across 756 occupations.
3. **The 0.05% coverage threshold matters a lot for some occupations.** Paralegals (23-2011) score 0.057.
   44% of their weight is on "Prepare legal or regulatory documents", whose user-goal share is 0.034%,
   just under the threshold. At 0.025% their score is 0.237. Across all occupations, rank correlation with
   the baseline is 0.92 at 0.025% and 0.96 at 0.1%.
4. **What people use Claude for changed.** "Gather information from physical or electronic sources" went
   from 3.3-4.7% of US usage (Apr-Sep 2024) to 9.7% in July 2025 and 17.6% in October 2026.
   "Edit written materials or documents" fell from 12-15% to 4.6%.
5. **There is no clear evidence here of broad growth in applicability.** With completion and scope held
   fixed, the global mean user-side score is 0.184 in March 2026 and 0.205 in April 2026. AEI changed its
   sampling and transcript format in April 2026, so that step should not be read as growth in AI use.

## Limitations

- Claude and Bing Copilot have different users, classifiers and category rules. Shares are not
  interchangeable, and correlation is not validation of either measure.
- AEI observed exposure uses Claude data from August and November 2025. The monthly series runs
  from April 2024 to October 2026, for selected months.
- AEI values are rounded to 0.01 percentage points and unpublished cells are treated as zero, so coverage
  near the 0.05% threshold is approximate. AEI data uses O\*NET 30.2; the weights here use O\*NET 29.0.
- Wages cover a hand-picked set of 72 occupations, not a representative sample. BLS reports no annual
  median for actors.
- None of these metrics measure the ability of AI to replace jobs.

## Reproduce

```
pip install pandas scipy
python extensions/aei_2026/analyze.py
python extensions/aei_2026/fetch_aei.py extensions/aei_2026/data/aei_iwa_monthly.csv  # optional refresh
```

`results/occupations.csv` has scores by threshold, `results/iwa_share_*.csv` has monthly activity shares,
and `results/monthly_summary.csv` has coverage by month.

## Sources

- [Anthropic Economic Index](https://huggingface.co/datasets/Anthropic/EconomicIndex), CC BY:
  `v1.0` (release-2026-10; monthly IWA rows extracted) and `labor_market_impacts/2026_12` (unmodified).
- [BLS OEWS](https://www.bls.gov/oes/), May 2025 median annual wages, retrieved through the BLS public API.
- O\*NET activity titles: USDOL/ETA, CC BY 4.0. See [NOTICE.md](../../NOTICE.md).
