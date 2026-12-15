# ================================================================
# Orbit API
# Description: FastAPI backend for the Orbit application.
# Author: Jerry
# License: MIT
# ================================================================

# routes/projects.py

import asyncio

from fastapi import (
    APIRouter,
    HTTPException,
    Request,
    status,
    Response
)

from backend.app.app_def import (
    API_VERSION,
    DB_COLLECTION_TM_PRJ,
    DB_COLLECTION_TM_TC,
    DB_COLLECTION_TM_TE,
    DB_COLLECTION_TM_TCY,
    DB_NAME_TM,
    P_CACHE_KEY_PREFIX,
    TC_CACHE_KEY_PREFIX,
    TE_CACHE_KEY_PREFIX,
    TCY_CACHE_KEY_PREFIX
)
from backend.app.cache import (
    cache_get,
    cache_set,
    cache_invalidate, cache_invalidate_prefix
)
from backend.app.utility import (
    utc_time
)
from backend.models.projects import (
    Project,
    ProjectCreate,
    ProjectUpdate
)

router = APIRouter()

DB_NAME_TM = DB_NAME_TM.name
DB_COLLECTION_TM_PRJ = DB_COLLECTION_TM_PRJ.name
DB_COLLECTION_TM_TC = DB_COLLECTION_TM_TC.name
DB_COLLECTION_TM_TE = DB_COLLECTION_TM_TE.name
DB_COLLECTION_TM_TCY = DB_COLLECTION_TM_TCY.name


@router.get(f"/api/{API_VERSION}/tm/projects",
            tags=[DB_COLLECTION_TM_PRJ],
            response_model=list[Project],
            status_code=status.HTTP_200_OK)
async def get_all_projects(request: Request):
    """Endpoint to get projects"""

    db = request.app.state.mdb

    # Retrieve all projects from database
    projects = await db.find(
        DB_NAME_TM,
        DB_COLLECTION_TM_PRJ,
        {}
    )

    # Concurrently fetch test case and cycle counts for all projects
    async def fetch_counts(project):
        tc_count, tcy_count = await asyncio.gather(
            db.count(
                DB_NAME_TM,
                DB_COLLECTION_TM_TC,
                {"project_key": project["project_key"]}
            ),
            db.count(
                DB_NAME_TM,
                DB_COLLECTION_TM_TCY,
                {"project_key": project["project_key"]}
            )
        )
        project["test_case_count"] = tc_count
        project["test_cycle_count"] = tcy_count
        return project

    projects = list(await asyncio.gather(*[fetch_counts(p) for p in projects]))

    return projects


@router.post(f"/api/{API_VERSION}/tm/projects",
             tags=[DB_COLLECTION_TM_PRJ],
             response_model=Project,
             status_code=status.HTTP_201_CREATED)
async def create_project_by_key(request: Request, project: ProjectCreate):
    """Endpoint to create project"""

    db = request.app.state.mdb

    # Prepare request data
    request_data = project.model_dump()
    project_key = request_data["project_key"]

    # Check for duplicate labels
    if request_data["labels"] and len(request_data["labels"]) != len(set(request_data["labels"])):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Duplicated labels in request"
        )

    # Check project exists with direct find_one (no need for counts)
    existing = await db.find_one(
        DB_NAME_TM,
        DB_COLLECTION_TM_PRJ,
        {"project_key": project_key}
    )

    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{project_key} already exists"
        )

    # Initialize counts and timestamps
    current_time = utc_time()
    request_data["created_at"] = current_time
    request_data["updated_at"] = current_time
    request_data["test_case_count"] = 0
    request_data["test_cycle_count"] = 0

    # Assign _id
    db_insert = Project(**request_data).model_dump()
    db_insert["_id"] = project_key

    # Create the project in the database
    await db.create(DB_NAME_TM, DB_COLLECTION_TM_PRJ, db_insert)

    return request_data


@router.get(f"/api/{API_VERSION}/tm/projects/{{project_key}}",
            tags=[DB_COLLECTION_TM_PRJ],
            response_model=Project,
            status_code=status.HTTP_200_OK)
async def get_project_by_key(request: Request,
                             project_key: str):
    """Endpoint to get project"""

    cache_key = f"{P_CACHE_KEY_PREFIX}:{project_key}"
    cached = cache_get(cache_key)
    if cached is not None:
        return cached

    db = request.app.state.mdb

    # Concurrently fetch project, test case count, and cycle count
    project, tc_count, tcy_count = await asyncio.gather(
        db.find_one(
            DB_NAME_TM,
            DB_COLLECTION_TM_PRJ,
            {"project_key": project_key}
        ),
        db.count(
            DB_NAME_TM,
            DB_COLLECTION_TM_TC,
            {"project_key": project_key}
        ),
        db.count(
            DB_NAME_TM,
            DB_COLLECTION_TM_TCY,
            {"project_key": project_key}
        )
    )

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{project_key} not found"
        )

    # Assign counts to project
    project["test_case_count"] = tc_count
    project["test_cycle_count"] = tcy_count

    cache_set(cache_key, project)

    return project


@router.patch(f"/api/{API_VERSION}/tm/projects/{{project_key}}",
              tags=[DB_COLLECTION_TM_PRJ],
              response_model=Project,
              status_code=status.HTTP_200_OK)
async def update_project_by_key(request: Request,
                                project_key: str,
                                project_update: ProjectUpdate):
    """Endpoint to update project"""

    # Prepare request data, excluding None values
    update_data = project_update.model_dump(exclude_unset=True, exclude_none=True)

    # Reject requests with no fields to update
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="no fields provided to update"
        )

    update_data["updated_at"] = utc_time()

    db = request.app.state.mdb

    # Check for duplicate labels
    if len(update_data["labels"]) != len(set(update_data["labels"])):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Duplicate labels are not allowed"
        )

    # Concurrently fetch test case and cycle counts
    tc_count, tcy_count = await asyncio.gather(
        db.count(
            DB_NAME_TM,
            DB_COLLECTION_TM_TC,
            {"project_key": project_key}
        ),
        db.count(
            DB_NAME_TM,
            DB_COLLECTION_TM_TCY,
            {"project_key": project_key}
        )
    )
    update_data["test_case_count"] = tc_count
    update_data["test_cycle_count"] = tcy_count

    # Atomically update the activity and fetch the updated document
    updated_project = await db.find_one_and_update(
        DB_NAME_TM,
        DB_COLLECTION_TM_PRJ,
        update_data,
        {"project_key": project_key}
    )

    # Invalidate stale cached entries for this project
    cache_invalidate(f"{P_CACHE_KEY_PREFIX}:{project_key}")

    return updated_project


@router.delete(f"/api/{API_VERSION}/tm/projects/{{project_key}}",
               tags=[DB_COLLECTION_TM_PRJ],
               status_code=status.HTTP_204_NO_CONTENT)
async def delete_project_by_key(request: Request,
                                project_key: str,
                                force: dict | None = None):
    """Endpoint to delete project"""

    db = request.app.state.mdb

    # Check project exists with direct find_one
    existing = await db.find_one(
        DB_NAME_TM,
        DB_COLLECTION_TM_PRJ,
        {"project_key": project_key}
    )

    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{project_key} not found"
        )

    # Check force flag
    if force and force.get("force", None) is False:
        # Concurrently count all linked collections
        tc_count, te_count, tcy_count = await asyncio.gather(
            db.count(
                DB_NAME_TM,
                DB_COLLECTION_TM_TC,
                {"project_key": project_key}
            ),
            db.count(
                DB_NAME_TM,
                DB_COLLECTION_TM_TE,
                {"project_key": project_key}
            ),
            db.count(
                DB_NAME_TM,
                DB_COLLECTION_TM_TCY,
                {"project_key": project_key}
            )
        )
        if tc_count > 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Project {project_key} contains linked test-cases"
            )
        if te_count > 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Project {project_key} contains linked test-executions"
            )
        if tcy_count > 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Project {project_key} contains linked test-cycles"
            )

    else:
        # Concurrently force delete all linked collections
        await asyncio.gather(
            db.delete(
                DB_NAME_TM,
                DB_COLLECTION_TM_TCY,
                {"project_key": project_key}
            ),
            db.delete(
                DB_NAME_TM,
                DB_COLLECTION_TM_TE,
                {"project_key": project_key}
            ),
            db.delete(
                DB_NAME_TM,
                DB_COLLECTION_TM_TC,
                {"project_key": project_key}
            )
        )

    # Delete the project from the database
    await db.delete(
        DB_NAME_TM,
        DB_COLLECTION_TM_PRJ,
        {"project_key": project_key}
    )

    # Invalidate all project-related cache entries
    cache_invalidate_prefix(f"{P_CACHE_KEY_PREFIX}:{project_key}")
    cache_invalidate_prefix(f"{TC_CACHE_KEY_PREFIX}:{project_key}")
    cache_invalidate_prefix(f"{TE_CACHE_KEY_PREFIX}:{project_key}")
    cache_invalidate_prefix(f"{TCY_CACHE_KEY_PREFIX}:{project_key}")

    return Response(status_code=status.HTTP_204_NO_CONTENT)
