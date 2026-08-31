import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.core.security import validate_paper_trading_safety
from app.core.database import init_db
from app.api import system, events, workflow, scanner, council, strategist, portfolio, futures, arena, order, guardian, twin, evaluator, audit

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("edgekeeper")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup validation
    logger.info("Initializing %s Backend Core...", settings.APP_NAME)
    validate_paper_trading_safety()
    init_db()
    logger.info("Database initialized successfully.")
    yield
    # Shutdown logic
    logger.info("Shutting down %s Core.", settings.APP_NAME)


app = FastAPI(
    title="EdgeKeeper API",
    description="Autonomous AI Options Trading + Execution Intelligence Platform API",
    version="0.1.0",
    lifespan=lifespan
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(system.router)
app.include_router(events.router)
app.include_router(workflow.router)
app.include_router(scanner.router)
app.include_router(council.router)
app.include_router(strategist.router)
app.include_router(portfolio.router)
app.include_router(futures.router)
app.include_router(arena.router)
app.include_router(order.router)
app.include_router(guardian.router)
app.include_router(twin.router)
app.include_router(evaluator.router)
app.include_router(audit.router)














@app.get("/")
def root():
    return {
        "app": settings.APP_NAME,
        "mode": "PAPER_TRADING_ONLY",
        "version": "0.1.0",
        "docs": "/docs"
    }
