# Evaluation Report — `full_context_gemini31_flash_lite_v2_verified_test` (test split)

## Headline Metrics

| Metric | Value |
|---|---:|
| Contracts evaluated | 100 / 100 (skipped: 0) |
| **Span Micro F1** (Jaccard >= 0.5) | **0.5658** (P=0.7466, R=0.4555) |
| **Span Macro F1** (Jaccard >= 0.5) | **0.5512** (P=0.7001, R=0.4812) |
| **Presence Micro F1** | **0.8207** (P=0.8465, R=0.7965) |
| **Presence Macro F1** | **0.7918** (P=0.8118, R=0.8150) |
| Hallucination rate | 0.00% (0/446 quotes) |
| Absent-clause FP rate | 12.15% (66/543) |
| Schema failure rate | 0.00% (0/100) |
| Cost per contract | $0.00380 (total: $0.3800) |
| Latency p50 / p95 | 2885.8 ms / 38184.7 ms |

## Per-Category Breakdown

| Category | Presence F1 | Span P | Span R | Span F1 | Absent FPR | Hallucination |
|---|---:|---:|---:|---:|---:|---:|
| Governing Law | 0.9615 | 0.9605 | 0.8488 | 0.9012 | 5.0% | 0.0% |
| Expiration Date | 0.7231 | 0.8542 | 0.4659 | 0.6029 | 5.6% | 0.0% |
| Anti-Assignment | 0.9524 | 0.8684 | 0.5893 | 0.7021 | 8.0% | 0.0% |
| Cap On Liability | 0.6341 | 0.7500 | 0.1409 | 0.2373 | 4.3% | 0.0% |
| Termination For Convenience | 0.8406 | 0.6905 | 0.7436 | 0.7160 | 14.3% | 0.0% |
| Exclusivity | 0.8000 | 0.6111 | 0.3882 | 0.4748 | 23.4% | 0.0% |
| Renewal Term | 0.8333 | 0.8056 | 0.6905 | 0.7436 | 9.4% | 0.0% |
| Change Of Control | 0.6897 | 0.4444 | 0.3478 | 0.3902 | 20.5% | 0.0% |
| Non-Compete | 0.6500 | 0.5500 | 0.2558 | 0.3492 | 7.6% | 0.0% |
| Uncapped Liability | 0.8333 | 0.4667 | 0.3415 | 0.3944 | 8.9% | 0.0% |

## Jaccard Threshold Sensitivity

| Jaccard Threshold | Span Micro P | Span Micro R | Span Micro F1 | Span Macro F1 |
|---:|---:|---:|---:|---:|
| >= 0.3 | 0.7870 | 0.4802 | 0.5964 | 0.5817 |
| >= 0.5 | 0.7466 | 0.4555 | 0.5658 | 0.5512 |
| >= 0.7 | 0.6816 | 0.4159 | 0.5166 | 0.4996 |
