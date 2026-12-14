"""Shared state for the research agent graph."""
from typing import TypedDict


class Finding(TypedDict):
    sub_question: str
    doc_id: str
    doc_title: str
    snippet: str


class Claim(TypedDict):
    text: str
    citations: list[str]


class ResearchState(TypedDict, total=False):
    question: str
    plan: list[str]
    findings: list[Finding]
    claims: list[Claim]
    verification: dict
    report: str
    retries: int
    trace: list[str]
