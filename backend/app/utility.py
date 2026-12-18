# ================================================================
# Orbit API
# Description: FastAPI backend for the Orbit application.
# Author: Jerry
# License: MIT
# ================================================================

# app/utility.py

import pathlib
from collections import Counter
from datetime import datetime, timezone

import yaml

from backend.app.app_def import (
    TMP_DIR,
    P_CACHE_KEY_PREFIX,
    TC_CACHE_KEY_PREFIX,
    TE_CACHE_KEY_PREFIX,
    TCY_CACHE_KEY_PREFIX
)
from backend.app.cache import (
    cache_invalidate,
    cache_invalidate_prefix
)


def configure_logging(file_path: pathlib.Path,
                      debug: bool = False) -> str:
    """ Configure logging from file. """

    with open(file_path, 'r') as f:
        conf_text = f.read()

        if debug:
            conf_text = conf_text.replace('<LEVEL>', "DEBUG")

        else:
            conf_text = conf_text.replace('<LEVEL>', "INFO")

        log_conf_text = yaml.safe_load(conf_text)

    with open(TMP_DIR / file_path.name, 'w') as f:
        yaml.dump(log_conf_text, f)

    return str(TMP_DIR / file_path.name)


def utc_time():
    """Get the current UTC time as an ISO formatted string."""

    current_utc_iso = datetime.now(timezone.utc).replace(microsecond=0)
    current_utc_iso = current_utc_iso.isoformat().replace("+00:00", "Z")

    return current_utc_iso


def calculate_cycle_status(cycle_data: dict):
    """Calculate cycle status from cycle data."""

    # Count cycle status
    counts = Counter(cycle_data["executions"].values())

    # assign status of cycle base on execution status
    if counts.get("NOT_EXECUTED", 0) > 0:
        if counts.get("NOT_EXECUTED", 0) == len(cycle_data["executions"]):
            cycle_data["status"] = "NOT_STARTED"

        else:
            cycle_data["status"] = "IN_PROGRESS"

    else:
        if len(cycle_data["executions"]) == 0:
            cycle_data["status"] = "NOT_STARTED"

        else:
            cycle_data["status"] = "COMPLETE"

    return cycle_data


# Cache key builders
# Single -> exact key for one entry.
# Prefix -> trailing ":" so "ABC" never matches "ABCD".

def p_cache_key(project_key: str) -> str:
    """Cache key for a single project."""

    return f"{P_CACHE_KEY_PREFIX}:{project_key}"


def tc_cache_key(project_key: str, test_case_key: str) -> str:
    """Cache key for a single test case."""

    return f"{TC_CACHE_KEY_PREFIX}:{project_key}:{test_case_key}"


def tc_cache_prefix(project_key: str) -> str:
    """Prefix matching every cached test case of a project."""

    return f"{TC_CACHE_KEY_PREFIX}:{project_key}:"


def te_cache_prefix(project_key: str) -> str:
    """Prefix matching every cached test execution of a project."""

    return f"{TE_CACHE_KEY_PREFIX}:{project_key}:"


def tcy_cache_prefix(project_key: str) -> str:
    """Prefix matching every cached test cycle of a project."""

    return f"{TCY_CACHE_KEY_PREFIX}:{project_key}:"


def cache_invalidate_project(project_key: str) -> None:
    """Remove every cached entry belonging to a project."""

    cache_invalidate(p_cache_key(project_key))
    cache_invalidate_prefix(tc_cache_prefix(project_key))
