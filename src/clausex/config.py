"""Configuration, model registry, pricing, and category definitions for clausex."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Project root resolved relative to src/clausex/config.py
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.getenv("CLAUSEX_DATA_DIR", str(PROJECT_ROOT / "data")))
CACHE_DIR = Path(os.getenv("CLAUSEX_CACHE_DIR", str(PROJECT_ROOT / "cache")))
RESULTS_DIR = Path(os.getenv("CLAUSEX_RESULTS_DIR", str(PROJECT_ROOT / "results")))
LOGS_DIR = Path(os.getenv("CLAUSEX_LOGS_DIR", str(PROJECT_ROOT / "logs")))

# 10 curated CUAD v1 categories spanning high, medium, and low prevalence
# (the 3 lowest-prevalence categories are absent in >75% of contracts, directly testing hallucination).
CATEGORIES: tuple[str, ...] = (
    "Governing Law",
    "Expiration Date",
    "Anti-Assignment",
    "Cap On Liability",
    "Termination For Convenience",
    "Exclusivity",
    "Renewal Term",
    "Change Of Control",
    "Non-Compete",
    "Uncapped Liability",
)

# Concise legal definitions aligned with the official CUAD v1 datasheet (Hendrycks et al., 2021)
CATEGORY_DEFINITIONS: dict[str, str] = {
    "Governing Law": (
        "Which state or country's law governs the interpretation and enforcement of the contract."
    ),
    "Expiration Date": (
        "The date or duration on which the contract's initial term expires."
    ),
    "Anti-Assignment": (
        "Consent or notice requirements before a party may assign the contract to a third party."
    ),
    "Cap On Liability": (
        "A clause setting an upper monetary limit or formula capping a party's liability for damages."
    ),
    "Termination For Convenience": (
        "Whether a party can terminate the contract without cause (solely by giving notice or at will)."
    ),
    "Exclusivity": (
        "An exclusive dealing commitment restricting a party to deal exclusively with the counterparty "
        "in a territory, product line, or market."
    ),
    "Renewal Term": (
        "The renewal period (automatic or optional) after the initial term expires."
    ),
    "Change Of Control": (
        "Rights or obligations triggered if a party undergoes a merger, acquisition, or change of ownership/control."
    ),
    "Non-Compete": (
        "A restriction preventing a party from competing with the counterparty in a business, market, or territory."
    ),
    "Uncapped Liability": (
        "A clause explicitly stating that a party's liability is unlimited or uncapped (in general or for specific carve-outs)."
    ),
}

# Richer definitions with edge-case disambiguation used in prompt v2/v3
CATEGORY_DETAILED_GUIDANCE: dict[str, str] = {
    "Governing Law": (
        "Extract the clause stating which jurisdiction's substantive law governs the agreement "
        "(do NOT include pure venue/arbitration sentences unless they also state the governing law)."
    ),
    "Expiration Date": (
        "Extract the sentence specifying the end date or fixed duration of the initial term "
        "(e.g., 'shall remain in effect for three (3) years' or 'expires on December 31, 2025'). "
        "Do NOT confuse with the Effective Date or Agreement Date."
    ),
    "Anti-Assignment": (
        "Extract clauses prohibiting assignment without prior written consent, permitting assignment "
        "only to affiliates/successors, or restricting delegation/transfer of rights under the agreement."
    ),
    "Cap On Liability": (
        "Extract language capping aggregate damages (e.g., 'shall not exceed the fees paid in the "
        "preceding 12 months' or a specific dollar cap). Exclude boilerplate disclaimers of consequential "
        "damages unless tied to a liability cap."
    ),
    "Termination For Convenience": (
        "Extract clauses allowing either party to terminate without cause / for any reason / at will "
        "(often with advance written notice, e.g., 30 or 60 days). Do NOT include termination solely "
        "for material breach, insolvency, or cause."
    ),
    "Exclusivity": (
        "Extract clauses granting exclusive rights (exclusive distributor, exclusive license, "
        "sole supplier) or prohibiting dealing with competitors for the covered products/territory."
    ),
    "Renewal Term": (
        "Extract clauses describing automatic or optional renewal periods (e.g., 'automatically renew "
        "for successive one-year periods'). Do NOT extract only the initial term."
    ),
    "Change Of Control": (
        "Extract clauses referencing merger, consolidation, sale of substantially all assets, or "
        "transfer of >50% voting stock/control and its effect on the contract (e.g., deemed assignment "
        "or termination right)."
    ),
    "Non-Compete": (
        "Extract covenants restricting a party from engaging in, developing, marketing, or selling "
        "competing products or services. Do NOT confuse with pure confidentiality or non-solicitation."
    ),
    "Uncapped Liability": (
        "Extract clauses explicitly making liability uncapped/unlimited OR carving out specific claims "
        "(e.g., indemnification, confidentiality breach, IP infringement, gross negligence, willful misconduct) "
        "from the limitation of liability cap."
    ),
}


@dataclass(frozen=True)
class ModelSpec:
    """Specification and pricing metadata for an LLM model (Google Gemini or Anthropic Claude)."""

    alias: str
    model_id: str
    provider: str  # "gemini" | "anthropic"
    context_window_tokens: int
    max_output_tokens: int
    input_cost_per_mtok: float
    output_cost_per_mtok: float
    long_context_threshold_tokens: int | None = None
    long_input_cost_per_mtok: float | None = None
    long_output_cost_per_mtok: float | None = None
    supports_forced_tool_choice: bool = True
    supports_structured_outputs: bool = True

    def estimate_cost_usd(self, input_tokens: int, output_tokens: int) -> float:
        """Compute estimated USD cost accounting for tiered long-context pricing."""
        use_long = (
            self.long_context_threshold_tokens is not None
            and input_tokens > self.long_context_threshold_tokens
        )
        in_rate = (
            self.long_input_cost_per_mtok
            if use_long and self.long_input_cost_per_mtok is not None
            else self.input_cost_per_mtok
        )
        out_rate = (
            self.long_output_cost_per_mtok
            if use_long and self.long_output_cost_per_mtok is not None
            else self.output_cost_per_mtok
        )
        return (input_tokens / 1_000_000.0) * in_rate + (output_tokens / 1_000_000.0) * out_rate


# Verified against official Google Gemini (ai.google.dev) and Anthropic (docs.claude.com) docs
MODEL_REGISTRY: dict[str, ModelSpec] = {
    # Google Gemini 3.x family (1.05M context window, native JSON schema structured outputs)
    "gemini-3-1-flash-lite": ModelSpec(
        alias="gemini-3-1-flash-lite",
        model_id="gemini-3.1-flash-lite",
        provider="gemini",
        context_window_tokens=1_048_576,
        max_output_tokens=65_536,
        input_cost_per_mtok=0.25,
        output_cost_per_mtok=1.50,
    ),
    "gemini-flash-lite": ModelSpec(
        alias="gemini-flash-lite",
        model_id="gemini-3.5-flash-lite",
        provider="gemini",
        context_window_tokens=1_048_576,
        max_output_tokens=65_536,
        input_cost_per_mtok=0.30,
        output_cost_per_mtok=2.50,
    ),
    "gemini-flash": ModelSpec(
        alias="gemini-flash",
        model_id="gemini-3.8-flash",
        provider="gemini",
        context_window_tokens=1_048_576,
        max_output_tokens=65_536,
        input_cost_per_mtok=0.75,
        output_cost_per_mtok=3.75,
    ),
    "gemini-3-5-flash": ModelSpec(
        alias="gemini-3-5-flash",
        model_id="gemini-3.5-flash",
        provider="gemini",
        context_window_tokens=1_048_576,
        max_output_tokens=65_536,
        input_cost_per_mtok=0.50,
        output_cost_per_mtok=3.00,
    ),
    # Anthropic Claude 5.5 family
    "haiku": ModelSpec(
        alias="haiku",
        model_id="claude-haiku-5-5",
        provider="anthropic",
        context_window_tokens=1_000_000,
        max_output_tokens=128_000,
        input_cost_per_mtok=0.10,
        output_cost_per_mtok=0.50,
        long_context_threshold_tokens=100_000,
        long_input_cost_per_mtok=0.50,
        long_output_cost_per_mtok=2.50,
        supports_forced_tool_choice=True,
        supports_structured_outputs=True,
    ),
    "sonnet": ModelSpec(
        alias="sonnet",
        model_id="claude-sonnet-5-5",
        provider="anthropic",
        context_window_tokens=1_000_000,
        max_output_tokens=128_000,
        input_cost_per_mtok=2.00,
        output_cost_per_mtok=10.00,
        supports_forced_tool_choice=False,
        supports_structured_outputs=True,
    ),
    "haiku-4-5": ModelSpec(
        alias="haiku-4-5",
        model_id="claude-haiku-4-5",
        provider="anthropic",
        context_window_tokens=200_000,
        max_output_tokens=64_000,
        input_cost_per_mtok=1.00,
        output_cost_per_mtok=5.00,
        supports_forced_tool_choice=True,
        supports_structured_outputs=True,
    ),
    "sonnet-4-5": ModelSpec(
        alias="sonnet-4-5",
        model_id="claude-sonnet-4-5",
        provider="anthropic",
        context_window_tokens=200_000,
        max_output_tokens=64_000,
        input_cost_per_mtok=3.00,
        output_cost_per_mtok=15.00,
        supports_forced_tool_choice=True,
        supports_structured_outputs=True,
    ),
}


def resolve_model(name: str) -> ModelSpec:
    """Resolve either a short alias ('gemini-flash', 'haiku', etc.) or a full model ID."""
    key = name.strip()
    if key in MODEL_REGISTRY:
        return MODEL_REGISTRY[key]
    for spec in MODEL_REGISTRY.values():
        if spec.model_id == key:
            return spec
    available = ", ".join(sorted(MODEL_REGISTRY))
    raise ValueError(f"Unknown model '{name}'. Supported aliases: {available}")


def get_anthropic_api_key() -> str:
    """Return ANTHROPIC_API_KEY from the environment or raise a clear actionable error."""
    api_key = os.getenv("ANTHROPIC_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Create a local .env file (copied from .env.example) "
            "or export ANTHROPIC_API_KEY in your shell before calling the Anthropic API."
        )
    return api_key


def get_gemini_api_key() -> str:
    """Return GEMINI_API_KEY (or GOOGLE_API_KEY) from the environment."""
    api_key = (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or "").strip()
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Create a local .env file (copied from .env.example) "
            "or export GEMINI_API_KEY in your shell before calling the Google Gemini API."
        )
    return api_key


def use_vertexai_express() -> bool:
    """Return True if GOOGLE_GENAI_USE_VERTEXAI is explicitly enabled."""
    return os.getenv("GOOGLE_GENAI_USE_VERTEXAI", "false").strip().lower() in ("1", "true", "yes")
