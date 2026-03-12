"""
GramShree Platform - Main FastAPI Application
Voice-first rural commerce platform for India
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from database import engine, Base
from routes import voice, listings, orders, logistics
import logging
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="GramShree API",
    description="Voice-first rural commerce platform enabling farmers to sell products via phone calls",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # React dev server
        "http://localhost:5173",  # Vite dev server
        os.getenv("FRONTEND_URL", "*")
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create database tables
Base.metadata.create_all(bind=engine)
logger.info("Database tables created/verified")

# Include routers
app.include_router(voice.router)
app.include_router(listings.router)
app.include_router(orders.router)
app.include_router(logistics.router)


@app.get("/")
async def root():
    """Health check and API info"""
    return {
        "name": "GramShree API",
        "status": "running",
        "version": "1.0.0",
        "description": "Voice-first rural commerce platform",
        "endpoints": {
            "voice": "/api/voice",
            "listings": "/api/listings",
            "orders": "/api/orders",
            "logistics": "/api/logistics"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring"""
    return {"status": "healthy", "service": "gramshree-api"}


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error. Please try again later."}
    )


if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", 8000))
    
    logger.info(f"Starting GramShree API on port {port}")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=True,  # Enable auto-reload for development
        log_level="info"
    )
