"""schemas.py - PHASE 5: the CONTRACT between the AI and your code.

The AI must describe the dashboard as JSON in exactly this shape.
pydantic checks it. If the AI invents a field or a wrong type, validation
fails and we ask the AI to fix it. This is "structured output + validation".

Key safety idea: the AI picks columns and aggregations, but it NEVER types a
number. Your code computes every number, so every number is traceable.
"""
from typing import List, Literal, Optional

from pydantic import BaseModel, Field

Agg = Literal["sum", "mean", "median", "min", "max", "count", "nunique"]


class KPISpec(BaseModel):
    label: str = Field(description="Short card title, e.g. 'Total profit'")
    column: str
    agg: Agg = "sum"
    note: str = ""


class ChartSpec(BaseModel):
    kind: Literal["bar", "line", "scatter", "histogram", "pie", "box"]
    title: str
    x: str
    y: Optional[str] = None
    agg: Agg = "sum"
    color: Optional[str] = None
    time_grain: Optional[Literal["day", "week", "month"]] = None
    top_n: Optional[int] = Field(default=None, ge=1, le=50)
    insight: str = ""


class DashboardSpec(BaseModel):
    title: str
    summary: str
    kpis: List[KPISpec] = Field(min_length=1, max_length=6)
    charts: List[ChartSpec] = Field(min_length=1, max_length=8)