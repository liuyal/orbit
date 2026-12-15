# ================================================================
# Orbit API
# Description: FastAPI backend for the Orbit application.
# Author: Jerry
# License: MIT
# ================================================================

# models/test_cases.py

from pydantic import BaseModel, ConfigDict


class TestCaseBase(BaseModel):
    title: str | None = None
    description: str | None = None
    folder: str | None = None
    status: str | None = None
    priority: str | None = None
    test_script: str | None = None
    last_result: str | None = None
    last_execution_key: str | None = None
    failing_steps: str | None = None
    test_frequency: list | None = []
    labels: list | None = []
    links: list | None = []
    model_config = ConfigDict(extra="ignore")


class TestCase(TestCaseBase):
    _id: str
    test_case_key: str
    project_key: str
    created_at: str
    updated_at: str | None = None


class TestCaseCreate(TestCaseBase):
    test_case_key: str | None = None
    project_key: str | None = None


class TestCaseUpdate(TestCaseBase):
    test_frequency: list | None = None
    labels: list | None = None
    links: list | None = None
