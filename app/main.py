from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.config import settings
from app.api.routes import router
from app.database import engine, Base


logging.basicConfig(
    level=logging.INFO if settings.DEBUG else logging.WARNING,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting PiePay Backend API...")
    logger.info(f"Database: {settings.DATABASE_URL.split('@')[-1]}")  # Hide credentials

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    logger.info("✓ Database tables created/verified")
    logger.info(f"✓ API running on {settings.HOST}:{settings.PORT}")

    yield

    logger.info("Shutting down PiePay Backend API...")
    await engine.dispose()
    logger.info("✓ Database connections closed")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="""
    PiePay Backend API - Flipkart Offers Management Service
    
    ## Features
    
    * **Store Offers**: Parse and store offers from Flipkart's API response
    * **Calculate Discounts**: Find the best discount for user's payment details
    * **Duplicate Detection**: Automatically handle duplicate offers
    
    ## Endpoints
    
    * `POST /offer` - Store offers from Flipkart
    * `GET /highest-discount` - Calculate highest discount
    * `GET /offers` - List all stored offers (debug)
    * `DELETE /offers` - Clear all offers (testing)
    """,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(router, tags=["Offers"])


@app.get(
    "/", summary="API Information", description="Get basic information about the API"
)
async def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.VERSION,
        "status": "running",
        "endpoints": {
            "store_offers": "POST /offer",
            "calculate_discount": "GET /highest-discount",
            "list_offers": "GET /offers",
            "delete_offers": "DELETE /offers",
            "health": "GET /health",
            "docs": "/docs",
            "redoc": "/redoc",
        },
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app", host=settings.HOST, port=settings.PORT, reload=settings.DEBUG
    )
