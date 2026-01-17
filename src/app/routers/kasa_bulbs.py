from fastapi import APIRouter

from app.services.bulbs import get_bulb_status, set_bulb_scene

router = APIRouter()


@router.get("/{ip}/status")
async def status(ip: str):
    return await get_bulb_status(ip)


@router.get("/{ip}/scene/{mode}")
async def scene(ip: str, mode: str):
    return await set_bulb_scene(ip, mode)
