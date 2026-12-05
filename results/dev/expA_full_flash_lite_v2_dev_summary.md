# Evaluation Report — `expA_full_flash_lite_v2_dev` (dev split)

## Headline Metrics

| Metric | Value |
|---|---:|
| Contracts evaluated | 50 / 50 (skipped: 0) |
| **Span Micro F1** (Jaccard >= 0.5) | **0.5741** (P=0.7745, R=0.4561) |
| **Span Macro F1** (Jaccard >= 0.5) | **0.5475** (P=0.7538, R=0.4813) |
| **Presence Micro F1** | **0.8365** (P=0.8491, R=0.8243) |
| **Presence Macro F1** | **0.7916** (P=0.8390, R=0.8278) |
| Hallucination rate | 8.94% (21/235 quotes) |
| Absent-clause FP rate | 13.41% (35/261) |
| Schema failure rate | 0.00% (0/50) |
| Cost per contract | $0.00584 (total: $0.2921) |
| Latency p50 / p95 | 7263.4 ms / 74475.1 ms |

## Per-Category Breakdown

| Category | Presence F1 | Span P | Span R | Span F1 | Absent FPR | Hallucination |
|---|---:|---:|---:|---:|---:|---:|
| Governing Law | 1.0000 | 1.0000 | 0.9362 | 0.9670 | 0.0% | 6.8% |
| Expiration Date | 0.8169 | 0.9333 | 0.5714 | 0.7089 | 11.1% | 10.0% |
| Anti-Assignment | 0.9867 | 0.9211 | 0.5224 | 0.6667 | 7.7% | 10.5% |
| Cap On Liability | 0.5263 | 0.8000 | 0.1667 | 0.2759 | 0.0% | 10.0% |
| Termination For Convenience | 0.8182 | 0.6786 | 0.6129 | 0.6441 | 22.6% | 14.3% |
| Exclusivity | 0.7500 | 0.4167 | 0.1961 | 0.2667 | 26.5% | 4.2% |
| Renewal Term | 0.8800 | 0.7143 | 0.6250 | 0.6667 | 7.7% | 14.3% |
| Change Of Control | 0.7429 | 0.5238 | 0.3548 | 0.4231 | 22.2% | 0.0% |
| Non-Compete | 0.5714 | 1.0000 | 0.1395 | 0.2449 | 0.0% | 33.3% |
| Uncapped Liability | 0.8235 | 0.5500 | 0.6875 | 0.6111 | 16.7% | 5.0% |

## Jaccard Threshold Sensitivity

| Jaccard Threshold | Span Micro P | Span Micro R | Span Micro F1 | Span Macro F1 |
|---:|---:|---:|---:|---:|
| >= 0.3 | 0.7915 | 0.4662 | 0.5868 | 0.5586 |
| >= 0.5 | 0.7745 | 0.4561 | 0.5741 | 0.5475 |
| >= 0.7 | 0.7319 | 0.4311 | 0.5426 | 0.5133 |
