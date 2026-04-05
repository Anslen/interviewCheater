from fastapi import APIRouter
from fastapi.responses import FileResponse
import os

router = APIRouter()

@router.get("/ui", include_in_schema=False)
async def get_ui():
    """Serve the main frontend UI."""
    return FileResponse("app/static/index.html")
