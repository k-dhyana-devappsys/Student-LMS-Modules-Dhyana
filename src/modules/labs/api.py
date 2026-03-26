"""Labs API endpoints — start, stop, status, and extend lab sandbox sessions.

Manages remote (Theia in Docker) and local sandbox lab sessions for hands-on
learning exercises including provisioning, lifecycle, and health monitoring.
"""

from fastapi import APIRouter, Depends

router = APIRouter(prefix="/labs", tags=["labs"])


@router.post("/start-lab")
async def start_lab():
    """Start a new lab sandbox session for a learner.

    TODO: Validate lab template, check quotas, provision container (remote or local),
          return connection URL and credentials.
    """
    # TODO: Implement lab start
    ...


@router.post("/stop-lab/{session_id}")
async def stop_lab(session_id: str):
    """Stop and clean up a running lab session.

    TODO: Gracefully stop container, save work snapshot, release resources.
    """
    # TODO: Implement lab stop
    ...


@router.get("/lab-status/{session_id}")
async def get_lab_status(session_id: str):
    """Get the current status of a lab session.

    TODO: Check container health, return status, resource usage, time remaining.
    """
    # TODO: Implement status check
    ...


@router.post("/extend-lab/{session_id}")
async def extend_lab(session_id: str):
    """Extend the duration of an active lab session.

    TODO: Validate extension limits, update expiry, charge if applicable.
    """
    # TODO: Implement lab extension
    ...


@router.get("/templates")
async def list_lab_templates():
    """List available lab templates.

    TODO: Filter by technology, difficulty, return template metadata.
    """
    # TODO: Implement template listing
    ...


@router.get("/sessions")
async def list_user_sessions():
    """List lab sessions for the current user.

    TODO: Include active and recent sessions, status, time remaining.
    """
    # TODO: Implement session listing
    ...
