# CUAD v1 Dataset Summary

- **Total contracts:** 510
- **Total annotations (all 41 categories):** 13,823
- **Selected categories for evaluation:** 10 / 41

## Contract Length Distribution

| Unit | Min | Median | Mean | P95 | Max |
|---|---:|---:|---:|---:|---:|
| Characters | 645 | 33,143 | 52,563 | 162,491 | 338,211 |
| Words | 109 | 5,006 | 7,861 | 25,203 | 47,733 |
| Approx. Tokens (~4 chars/tok) | 161 | 8,286 | 13,141 | 40,623 | 84,553 |

## Context Window Headroom

- Contracts > 32K approx. tokens: **49** / 510
- Contracts > 64K approx. tokens: **7** / 510
- Contracts > 100K approx. tokens (Haiku 5.5 long-context pricing tier): **0** / 510
- Contracts > 200K approx. tokens: **0** / 510

## Selected Category Prevalence (All 510 Contracts)

| Category | Present | Absent | Prevalence | Total Spans | Avg Spans (when present) | Median Span Words |
|---|---:|---:|---:|---:|---:|---:|
| Governing Law | 437 | 73 | 85.7% | 464 | 1.06 | 29.0 |
| Expiration Date | 413 | 97 | 81.0% | 467 | 1.13 | 31.0 |
| Anti-Assignment | 374 | 136 | 73.3% | 654 | 1.75 | 35.0 |
| Cap On Liability | 275 | 235 | 53.9% | 672 | 2.44 | 49.0 |
| Termination For Convenience | 183 | 327 | 35.9% | 246 | 1.34 | 27.0 |
| Exclusivity | 180 | 330 | 35.3% | 410 | 2.28 | 46.0 |
| Renewal Term | 176 | 334 | 34.5% | 210 | 1.19 | 44.0 |
| Change Of Control | 121 | 389 | 23.7% | 253 | 2.09 | 49.0 |
| Non-Compete | 119 | 391 | 23.3% | 259 | 2.18 | 48.0 |
| Uncapped Liability | 111 | 399 | 21.8% | 167 | 1.50 | 65.0 |
