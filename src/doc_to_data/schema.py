"""The shape of the data we want out of each document.

Pydantic does two jobs here:
1. It tells the LLM exactly which fields to return (via a JSON schema).
2. It rejects anything malformed before it reaches our results.
"""
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class DividendAnnouncement(BaseModel):
    company_name: str = Field(description="Company name exactly as written in the document")
    dividend_type: Literal["interim", "final", "special"] = Field(
        description="Type of dividend declared or recommended"
    )
    dividend_per_share: float = Field(
        gt=0, description="Dividend amount in rupees per equity share, e.g. 5.5"
    )
    record_date: date | None = Field(
        default=None, description="Record date for dividend eligibility (YYYY-MM-DD), if stated"
    )
    source_quote: str = Field(
        description="The exact sentence copied from the document that states the dividend amount"
    )
    confidence: Literal["high", "medium", "low"] = Field(
        description="How sure you are that every field above is correct"
    )
