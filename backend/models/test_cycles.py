# ================================================================
# Orbit API
# Description: FastAPI backend for the Orbit application.
# Author: Jerry
# License: MIT
# ================================================================

# model/cycles.py

from pydantic import BaseModel, ConfigDict


class TestCycleBase(BaseModel):
    title: str | None = None
    description: str | None = None
    created_at: str | None = None
    status: str | None = None
    folder: str | None = None
    executions: dict | None = {}
    model_config = ConfigDict(extra="ignore")


class TestCycle(TestCycleBase):
    _id: str
    test_cycle_key: str
    project_key: str
    updated_at: str | None = None


class TestCycleCreate(TestCycleBase):
    test_cycle_key: str | None = None


class TestCycleUpdate(TestCycleBase):
    executions: dict | None = None
