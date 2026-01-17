from fastapi import APIRouter

from app.services.switches import control_switch, get_switch_status

router = APIRouter()

@router.get("/{ip}/status")
async def status(ip: str):
    return await get_switch_status(ip)

@router.get("/{ip}/{state}")
async def control(ip: str, state: str):
    return await control_switch(ip, state)
