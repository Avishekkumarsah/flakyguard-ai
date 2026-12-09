from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.database.connection import engine, Base
from app.api.projects import router as projects_router
from app.api.test_runs import router as test_runs_router
from app.api.analysis import router as analysis_router
from app.api.reports import router as reports_router
from app.api.dashboard import router as dashboard_router

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Automated platform for project testing, repeated execution, ML-based flaky test detection, failure analysis, and PDF reporting.",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

@app.on_event("startup")
def on_startup():
    try:
        Base.metadata.create_all(bind=engine)
        print("[Startup] Connected to PostgreSQL 16 (flaky_test_db on port 5433) successfully.")
    except Exception as e:
        print(f"[Startup Warning] PostgreSQL connection check: {e}")

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for local development and container communication
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API routers
app.include_router(projects_router, prefix=settings.API_V1_STR)
app.include_router(test_runs_router, prefix=settings.API_V1_STR)
app.include_router(analysis_router, prefix=settings.API_V1_STR)
app.include_router(reports_router, prefix=settings.API_V1_STR)
app.include_router(dashboard_router, prefix=settings.API_V1_STR)

@app.get("/api/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "database": "postgresql",
        "docker_support": settings.DOCKER_ENABLED
    }

if __name__ == "__main__":
    import os
    import uvicorn
    port = int(os.getenv("BACKEND_PORT", 8001))
    uvicorn.run("app.main:app", host="127.0.0.1", port=port, reload=True, reload_dirs=["app"])
