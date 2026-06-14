from fastapi import APIRouter

from app.api.routes import companies, filings, health, reports, ui


api_router = APIRouter()
api_router.include_router(ui.router, tags=["ui"])
api_router.include_router(health.router, tags=["health"])
api_router.include_router(companies.router, prefix="/companies", tags=["companies"])
api_router.include_router(filings.router, prefix="/filings", tags=["filings"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])
