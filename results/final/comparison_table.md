| Configuration | Split | Span F1 (Micro) | Span F1 (Macro) | Presence F1 | Hallucination | Absent FPR | Cost / Contract | Latency p50 / p95 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `full_context_flash_lite_v2_raw_test` | test | **0.6081** | 0.5867 | 0.8556 | 6.84% | 10.7% | $0.00504 | 3846 / 46927 ms |
| `chunked_bm25_flash_lite_v2_raw_test` | test | **0.6026** | 0.5751 | 0.8446 | 6.08% | 10.3% | $0.00418 | 4847 / 40337 ms |
| `full_context_flash_lite_v2_sec_verified_test` | test | **0.5964** | 0.5679 | 0.8381 | 3.21% | 10.3% | $0.00504 | 3846 / 46927 ms |
| `chunked_bm25_flash_lite_v2_sec_verified_test` | test | **0.5931** | 0.5601 | 0.8316 | 2.80% | 9.8% | $0.00418 | 4847 / 40337 ms |
| `full_context_gemini31_flash_lite_v2_raw_test` | test | **0.5849** | 0.5684 | 0.8446 | 6.30% | 13.1% | $0.00380 | 2886 / 38185 ms |
| `chunked_bm25_flash_lite_v2_strict_verified_test` | test | **0.5836** | 0.5551 | 0.8190 | 0.00% | 9.6% | $0.00418 | 4847 / 40337 ms |
| `full_context_flash_lite_v2_strict_verified_test` | test | **0.5828** | 0.5580 | 0.8216 | 0.00% | 10.1% | $0.00504 | 3846 / 46927 ms |
| `chunked_bm25_gemini31_flash_lite_v2_raw_test` | test | **0.5827** | 0.5630 | 0.8380 | 5.00% | 11.6% | $0.00310 | 2331 / 39324 ms |
| `chunked_bm25_gemini31_flash_lite_v2_verified_test` | test | **0.5668** | 0.5480 | 0.8192 | 0.00% | 10.9% | $0.00310 | 2331 / 39324 ms |
| `full_context_gemini31_flash_lite_v2_verified_test` | test | **0.5658** | 0.5512 | 0.8207 | 0.00% | 12.2% | $0.00380 | 2886 / 38185 ms |
| `baseline_keywords_test` | test | **0.2535** | 0.2282 | 0.4917 | 0.00% | 7.4% | $0.00000 | 42 / 237 ms |
