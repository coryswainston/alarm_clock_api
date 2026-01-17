from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.alarm import router as alarm_router
from app.routers.kasa_bulbs import router as bulbs_router
from app.routers.kasa_switches import router as switches_router


def create_app() -> FastAPI:
    fastapi_app = FastAPI()

    fastapi_app.include_router(alarm_router, prefix="/alarm", tags=["alarm"])
    fastapi_app.include_router(bulbs_router, prefix="/bulb", tags=["bulb"])
    fastapi_app.include_router(switches_router, prefix="/switch", tags=["switch"])

    fastapi_app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    return fastapi_app


app = create_app()
