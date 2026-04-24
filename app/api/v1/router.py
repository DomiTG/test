from __future__ import annotations

from fastapi import APIRouter
from app.api.v1.endpoints import sources, municipalities, search, parcels, reports

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(sources.router)
api_router.include_router(municipalities.router)
api_router.include_router(search.router)
api_router.include_router(parcels.router)
api_router.include_router(reports.router)
