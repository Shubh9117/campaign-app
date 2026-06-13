import logging
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.core.config import settings
from app.core.database import close_db, init_db
from app.core.middleware import ExceptionHandlerMiddleware, RequestLoggingMiddleware
from app.core.redis_client import close_redis

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.JSONRenderer()
        if settings.LOG_FORMAT == "json"
        else structlog.dev.ConsoleRenderer(),
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logging.basicConfig(level=getattr(logging, settings.LOG_LEVEL))


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await close_db()
    await close_redis()


limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="AccrediFlow API",
    description="Accreditation Feedback & Indirect Attainment Management System",
    version="1.0.0",
    docs_url="/api/docs" if not settings.is_production else None,
    redoc_url="/api/redoc" if not settings.is_production else None,
    openapi_url="/api/openapi.json" if not settings.is_production else None,
    lifespan=lifespan,
)

# Rate limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom middlewares
app.add_middleware(ExceptionHandlerMiddleware)
app.add_middleware(RequestLoggingMiddleware)

# Routers
from app.routers.auth import router as auth_router
from app.routers.users import router as users_router
from app.routers.departments import router as departments_router
from app.routers.programs import router as programs_router
from app.routers.academic import router as academic_router
from app.routers.templates import router as templates_router
from app.routers.campaigns import router as campaigns_router
from app.routers.public import router as public_router
from app.routers.config import router as config_router

app.include_router(auth_router, prefix=settings.API_V1_PREFIX)
app.include_router(users_router, prefix=settings.API_V1_PREFIX)
app.include_router(departments_router, prefix=settings.API_V1_PREFIX)
app.include_router(programs_router, prefix=settings.API_V1_PREFIX)
app.include_router(academic_router, prefix=settings.API_V1_PREFIX)
app.include_router(templates_router, prefix=settings.API_V1_PREFIX)
app.include_router(campaigns_router, prefix=settings.API_V1_PREFIX)
app.include_router(config_router, prefix=settings.API_V1_PREFIX)
# Public (no auth) — registered without prefix restriction
app.include_router(public_router, prefix=settings.API_V1_PREFIX)

# Feedback Modules 1–8
from app.routers.feedback.co_feedback import router as co_feedback_router
from app.routers.feedback.po_feedback import router as po_feedback_router
from app.routers.feedback.pso_feedback import router as pso_feedback_router
from app.routers.feedback.alumni_feedback import router as alumni_feedback_router
from app.routers.feedback.recruiter_feedback import router as recruiter_feedback_router
from app.routers.feedback.parent_feedback import router as parent_feedback_router
from app.routers.feedback.faculty_feedback import router as faculty_feedback_router
from app.routers.feedback.exit_survey import router as exit_survey_router

app.include_router(co_feedback_router, prefix=settings.API_V1_PREFIX)
app.include_router(po_feedback_router, prefix=settings.API_V1_PREFIX)
app.include_router(pso_feedback_router, prefix=settings.API_V1_PREFIX)
app.include_router(alumni_feedback_router, prefix=settings.API_V1_PREFIX)
app.include_router(recruiter_feedback_router, prefix=settings.API_V1_PREFIX)
app.include_router(parent_feedback_router, prefix=settings.API_V1_PREFIX)
app.include_router(faculty_feedback_router, prefix=settings.API_V1_PREFIX)
app.include_router(exit_survey_router, prefix=settings.API_V1_PREFIX)

# Feedback Modules 9–16
from app.routers.feedback.curriculum_feedback import router as curriculum_feedback_router
from app.routers.feedback.event_feedback import router as event_feedback_router
from app.routers.feedback.infrastructure_feedback import router as infrastructure_feedback_router
from app.routers.feedback.library_feedback import router as library_feedback_router
from app.routers.feedback.ict_feedback import router as ict_feedback_router
from app.routers.feedback.placement_feedback import router as placement_feedback_router
from app.routers.feedback.mentoring_feedback import router as mentoring_feedback_router
from app.routers.feedback.custom_builder import router as custom_builder_router

app.include_router(curriculum_feedback_router, prefix=settings.API_V1_PREFIX)
app.include_router(event_feedback_router, prefix=settings.API_V1_PREFIX)
app.include_router(infrastructure_feedback_router, prefix=settings.API_V1_PREFIX)
app.include_router(library_feedback_router, prefix=settings.API_V1_PREFIX)
app.include_router(ict_feedback_router, prefix=settings.API_V1_PREFIX)
app.include_router(placement_feedback_router, prefix=settings.API_V1_PREFIX)
app.include_router(mentoring_feedback_router, prefix=settings.API_V1_PREFIX)
app.include_router(custom_builder_router, prefix=settings.API_V1_PREFIX)

# Phase 6 — Analytics Engine & Reports
from app.routers.analytics import router as analytics_router
from app.routers.reports import router as reports_router

app.include_router(analytics_router, prefix=settings.API_V1_PREFIX)
app.include_router(reports_router, prefix=settings.API_V1_PREFIX)


@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": "1.0.0",
        "env": settings.APP_ENV,
    }


@app.get("/", tags=["Root"])
async def root():
    return {
        "message": f"Welcome to {settings.APP_NAME} API",
        "docs": f"{settings.API_V1_PREFIX}/docs" if not settings.is_production else "disabled",
    }
