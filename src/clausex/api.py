"""Optional minimal FastAPI microservice exposing `POST /extract` (Step 7.1).

Run locally with:
    uvicorn clausex.api:app --host 0.0.0.0 --port 8000
"""

from __future__ import annotations

from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from clausex.config import CATEGORIES
from clausex.extractors.baseline_keywords import BaselineKeywordsExtractor
from clausex.extractors.chunked_bm25 import ChunkedBM25Extractor
from clausex.extractors.full_context import FullContextExtractor
from clausex.prompts import DEFAULT_PROMPT_VERSION
from clausex.verify import verify_extraction

app = FastAPI(
    title="clausex — Contract Clause Extraction API",
    version="1.0.0",
    description="Extract verified verbatim legal clauses from commercial contracts into a strict Pydantic schema.",
)


class ExtractRequest(BaseModel):
    contract_text: str = Field(..., min_length=20, description="Full plain-text commercial contract.")
    extractor: Literal["full_context", "chunked_bm25", "baseline_keywords"] = "full_context"
    model: str = "haiku"
    prompt_version: Literal["v1", "v2", "v3"] = DEFAULT_PROMPT_VERSION  # type: ignore[assignment]
    post_hoc_verify: bool = True
    categories: list[str] | None = None


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/extract")
def extract_clauses(req: ExtractRequest) -> dict:
    target_cats = req.categories or list(CATEGORIES)
    invalid = [c for c in target_cats if c not in CATEGORIES]
    if invalid:
        raise HTTPException(status_code=400, detail=f"Unsupported categories: {invalid}")

    try:
        if req.extractor == "baseline_keywords":
            ext = BaselineKeywordsExtractor()
        elif req.extractor == "chunked_bm25":
            ext = ChunkedBM25Extractor(
                model=req.model,
                prompt_version=req.prompt_version,
                post_hoc_verify=req.post_hoc_verify,
            )
        else:
            ext = FullContextExtractor(
                model=req.model,
                prompt_version=req.prompt_version,
                post_hoc_verify=req.post_hoc_verify,
            )
        run = ext.extract(req.contract_text, contract_id="api_request", categories=target_cats)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    verification = (
        verify_extraction(run.extraction, req.contract_text) if run.extraction is not None else None
    )

    return {
        "extractor": ext.name,
        "schema_failed": run.schema_failed,
        "skipped_too_long": run.skipped_too_long,
        "cached": run.cached,
        "cost_usd": run.cost_usd,
        "latency_ms": run.latency_ms,
        "hallucination_rate": round(verification.hallucination_rate, 4) if verification else None,
        "extraction": run.extraction.model_dump() if run.extraction is not None else None,
        "error": run.error,
    }
