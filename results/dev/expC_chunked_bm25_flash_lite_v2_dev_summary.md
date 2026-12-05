# Evaluation Report — `expC_chunked_bm25_flash_lite_v2_dev` (dev split)

## Headline Metrics

| Metric | Value |
|---|---:|
| Contracts evaluated | 50 / 50 (skipped: 0) |
| **Span Micro F1** (Jaccard >= 0.5) | **0.5751** (P=0.7930, R=0.4511) |
| **Span Macro F1** (Jaccard >= 0.5) | **0.5424** (P=0.7512, R=0.4714) |
| **Presence Micro F1** | **0.8286** (P=0.8604, R=0.7992) |
| **Presence Macro F1** | **0.7791** (P=0.8451, R=0.7941) |
| Hallucination rate | 8.37% (19/227 quotes) |
| Absent-clause FP rate | 11.88% (31/261) |
| Schema failure rate | 0.00% (0/50) |
| Cost per contract | $0.00472 (total: $0.2361) |
| Latency p50 / p95 | 5395.3 ms / 45946.6 ms |

## Per-Category Breakdown

| Category | Presence F1 | Span P | Span R | Span F1 | Absent FPR | Hallucination |
|---|---:|---:|---:|---:|---:|---:|
| Governing Law | 1.0000 | 1.0000 | 0.9362 | 0.9670 | 0.0% | 6.8% |
| Expiration Date | 0.7761 | 0.9615 | 0.5102 | 0.6667 | 0.0% | 7.7% |
| Anti-Assignment | 0.9867 | 0.9487 | 0.5522 | 0.6981 | 7.7% | 10.3% |
| Cap On Liability | 0.6000 | 0.8333 | 0.2083 | 0.3333 | 0.0% | 8.3% |
| Termination For Convenience | 0.8293 | 0.8000 | 0.6452 | 0.7143 | 16.1% | 12.0% |
| Exclusivity | 0.7222 | 0.4762 | 0.1961 | 0.2778 | 20.6% | 4.8% |
| Renewal Term | 0.8333 | 0.6923 | 0.5625 | 0.6207 | 7.7% | 7.7% |
| Change Of Control | 0.7429 | 0.4762 | 0.3226 | 0.3846 | 22.2% | 0.0% |
| Non-Compete | 0.5000 | 0.8000 | 0.0930 | 0.1667 | 0.0% | 20.0% |
| Uncapped Liability | 0.8000 | 0.5238 | 0.6875 | 0.5946 | 19.4% | 14.3% |

## Jaccard Threshold Sensitivity

| Jaccard Threshold | Span Micro P | Span Micro R | Span Micro F1 | Span Macro F1 |
|---:|---:|---:|---:|---:|
| >= 0.3 | 0.8018 | 0.4561 | 0.5815 | 0.5504 |
| >= 0.5 | 0.7930 | 0.4511 | 0.5751 | 0.5424 |
| >= 0.7 | 0.7533 | 0.4286 | 0.5463 | 0.5078 |
