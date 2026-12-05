| Configuration | Split | Span F1 (Micro) | Span F1 (Macro) | Presence F1 | Hallucination | Absent FPR | Cost / Contract | Latency p50 / p95 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `full_context_gemini35_flash_lite_v2_raw_test92` | test | **0.6181** | 0.5948 | 0.8571 | 5.52% | 10.3% | $0.00517 | 3876 / 46724 ms |
| `full_context_gemini35_flash_lite_v2_verified_test93` | test | **0.5961** | 0.5700 | 0.8273 | 0.00% | 10.2% | $0.00514 | 3880 / 47929 ms |
| `full_context_gemini31_flash_lite_v2_raw_test` | test | **0.5849** | 0.5684 | 0.8446 | 6.30% | 13.1% | $0.00380 | 2886 / 38185 ms |
| `chunked_bm25_gemini31_flash_lite_v2_raw_test` | test | **0.5827** | 0.5630 | 0.8380 | 5.00% | 11.6% | $0.00310 | 2331 / 39324 ms |
| `chunked_bm25_gemini31_flash_lite_v2_verified_test` | test | **0.5668** | 0.5480 | 0.8192 | 0.00% | 10.9% | $0.00310 | 2331 / 39324 ms |
| `full_context_gemini31_flash_lite_v2_verified_test` | test | **0.5658** | 0.5512 | 0.8207 | 0.00% | 12.2% | $0.00380 | 2886 / 38185 ms |
| `baseline_keywords_test` | test | **0.2535** | 0.2282 | 0.4917 | 0.00% | 7.4% | $0.00000 | 42 / 237 ms |
