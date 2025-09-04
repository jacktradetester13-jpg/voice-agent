from fastapi import FastAPI
from app.api.v1 import endpoints
from app.middleware.middleware import dispatch

app = FastAPI(
    title="Content Generation API",
    description="API for generating and managing content",
    version="1.0.0"
)

# app.middleware("http")(dispatch)
for route in endpoints.__all__:
    app.include_router(getattr(endpoints, route), prefix="/api/v1")

# app.include_router(content_generation_router.router, prefix="/api/v1")
# app.include_router(voice_agent_websocket.router, tags=["Voice Agent"])