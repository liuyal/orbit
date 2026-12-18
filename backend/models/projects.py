# ================================================================
# Orbit API
# Description: FastAPI backend for the Orbit application.
# Author: Jerry
# License: MIT
# ================================================================

# model/projects.py

from pydantic import BaseModel, ConfigDict


class Project(BaseModel):
    _id: str
    project_key: str
    description: str
    created_at: str
    updated_at: str | None
    is_active: bool | None
    test_case_count: int | None
    test_cycle_count: int | None
    labels: list | None = []
    model_config = ConfigDict(extra="ignore")


class ProjectCreate(BaseModel):
    project_key: str
    description: str | None = None
    is_active: bool | None = None
    labels: list | None = None
    model_config = ConfigDict(extra="ignore")


class ProjectUpdate(BaseModel):
    description: str | None = None
    is_active: bool | None = None
    labels: list | None = None
    model_config = ConfigDict(extra="ignore")
