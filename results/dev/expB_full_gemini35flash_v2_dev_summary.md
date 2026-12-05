# Evaluation Report — `expB_full_gemini35flash_v2_dev` (dev split)

## Headline Metrics

| Metric | Value |
|---|---:|
| Contracts evaluated | 49 / 49 (skipped: 0) |
| **Span Micro F1** (Jaccard >= 0.5) | **0.6274** (P=0.7976, R=0.5171) |
| **Span Macro F1** (Jaccard >= 0.5) | **0.5954** (P=0.7497, R=0.5310) |
| **Presence Micro F1** | **0.8650** (P=0.8471, R=0.8836) |
| **Presence Macro F1** | **0.8268** (P=0.8140, R=0.8888) |
| Hallucination rate | 7.29% (18/247 quotes) |
| Absent-clause FP rate | 14.34% (37/258) |
| Schema failure rate | 0.00% (0/49) |
| Cost per contract | $0.01842 (total: $0.9026) |
| Latency p50 / p95 | 19005.1 ms / 157370.6 ms |

## Per-Category Breakdown

| Category | Presence F1 | Span P | Span R | Span F1 | Absent FPR | Hallucination |
|---|---:|---:|---:|---:|---:|---:|
| Governing Law | 0.9885 | 0.9773 | 0.9348 | 0.9556 | 16.7% | 6.8% |
| Expiration Date | 0.9351 | 0.9211 | 0.7292 | 0.8140 | 11.1% | 7.9% |
| Anti-Assignment | 0.9730 | 0.9211 | 0.5469 | 0.6863 | 15.4% | 10.5% |
| Cap On Liability | 0.5263 | 0.7273 | 0.1702 | 0.2759 | 4.5% | 9.1% |
| Termination For Convenience | 0.8947 | 0.9091 | 0.6452 | 0.7547 | 6.7% | 9.1% |
| Exclusivity | 0.7778 | 0.5714 | 0.2727 | 0.3692 | 20.6% | 4.8% |
| Renewal Term | 0.8000 | 0.6000 | 0.6000 | 0.6000 | 12.8% | 0.0% |
| Change Of Control | 0.7059 | 0.5455 | 0.4444 | 0.4898 | 25.0% | 4.5% |
| Non-Compete | 0.8667 | 0.8000 | 0.2791 | 0.4138 | 5.9% | 6.7% |
| Uncapped Liability | 0.8000 | 0.5238 | 0.6875 | 0.5946 | 20.0% | 9.5% |

## Jaccard Threshold Sensitivity

| Jaccard Threshold | Span Micro P | Span Micro R | Span Micro F1 | Span Macro F1 |
|---:|---:|---:|---:|---:|
| >= 0.3 | 0.8097 | 0.5249 | 0.6369 | 0.6083 |
| >= 0.5 | 0.7976 | 0.5171 | 0.6274 | 0.5954 |
| >= 0.7 | 0.7692 | 0.4987 | 0.6051 | 0.5713 |
