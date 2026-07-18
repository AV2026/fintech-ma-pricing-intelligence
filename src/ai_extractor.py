"""
Module 5 — AI Filing Analysis

Uses the Claude API (or OpenAI API as a fallback) to read parsed filing
sections and extract structured qualitative deal information as JSON —
the things that can't be regexed out of a filing: rationale, synergies,
negotiation dynamics, risks, and key quotes.

Also powers Module 9 (natural language -> SQL search) and Module 15/16
(AI risk scoring / synergy classification), which reuse the same client.
"""

import json
import os
from dataclasses import dataclass, asdict
from typing import Optional

ANTHROPIC_MODEL = "claude-sonnet-4-6"

AI_INSIGHTS_SCHEMA = {
    "deal_rationale": "string",
    "strategic_objectives": ["string"],
    "revenue_synergies": "string | null",
    "cost_synergies": "string | null",
    "technology_synergies": "string | null",
    "competitive_landscape": "string",
    "integration_risks": ["string"],
    "board_concerns": ["string"],
    "regulatory_risks": ["string"],
    "antitrust_concerns": "string | null",
    "negotiation_timeline_summary": "string",
    "number_of_bidders": "integer | null",
    "initial_offer": "number | null",
    "final_offer": "number | null",
    "price_negotiation_summary": "string",
    "alternative_bidders": ["string"],
    "management_motivations": "string",
    "key_quotes": ["string"],
}


@dataclass
class AIInsights:
    deal_id: int
    raw_json: dict


def build_extraction_prompt(section_text: str) -> str:
    """
    Constructs the system + user prompt instructing the model to return
    ONLY JSON matching AI_INSIGHTS_SCHEMA, no preamble or markdown fences.

    TODO: implement full prompt text.
    """
    raise NotImplementedError


def call_claude(prompt: str, api_key: Optional[str] = None) -> str:
    """
    Calls the Anthropic /v1/messages endpoint with ANTHROPIC_MODEL and
    returns the raw text response.

    TODO: implement using the `anthropic` Python SDK or raw requests.
    """
    raise NotImplementedError


def parse_ai_json(raw_response: str) -> dict:
    """
    Strips markdown fences if present and json.loads()'s the response.
    Raises a clear error if the model did not return valid JSON so the
    caller can retry with a stricter prompt.

    TODO: implement.
    """
    raise NotImplementedError


def extract_insights(deal_id: int, background_text: str, risks_text: str,
                      synergies_text: str) -> AIInsights:
    """Full pipeline: build prompt -> call model -> parse -> AIInsights."""
    raise NotImplementedError


def natural_language_to_sql(question: str, schema_description: str) -> str:
    """
    Module 9. Converts a natural-language question ("Show AI fintech
    acquisitions over $1B with premiums above 30%") into a read-only SQL
    query against the deals database schema.

    TODO: implement with strict prompting to only emit SELECT statements.
    """
    raise NotImplementedError


if __name__ == "__main__":
    print("ai_extractor.py — Claude-powered structured extraction module")
