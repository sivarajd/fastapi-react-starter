from fastapi import FastAPI
import time

def setup_metrics(app: FastAPI) -> None:
    """Setup basic metrics for the FastAPI app."""
    
    # Add basic metrics endpoint
    @app.get("/metrics")
    async def get_metrics():
        return {
            "status": "healthy",
            "timestamp": time.time(),
            "uptime": "metrics available"
        }