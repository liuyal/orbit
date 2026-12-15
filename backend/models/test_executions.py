# ================================================================
# Orbit API
# Description: FastAPI backend for the Orbit application.
# Author: Jerry
# License: MIT
# ================================================================

# model/execution.py

from pydantic import BaseModel, ConfigDict


class TestExecutionBase(BaseModel):
    result: str | None = None
    custom_fields: dict | None = {}
    comments: str | None = None
    started_at: str | None = None
    finished_at: str | None = None
    links: list | None = []
    model_config = ConfigDict(extra="ignore")


class TestExecution(TestExecutionBase):
    _id: str
    execution_key: str
    project_key: str
    test_case_key: str
    test_cycle_key: str | None = None


class TestExecutionCreate(TestExecutionBase):
    execution_key: str | None = None
    test_case_key: str | None = None
    test_cycle_key: str | None = None


class TestExecutionUpdate(TestExecutionBase):
    links: list | None = None
