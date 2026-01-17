from fastapi import APIRouter

from app.services.alarm_player import get_alarm_status, play_alarm, stop_alarm

router = APIRouter()

@router.get("/status")
async def status():
    return get_alarm_status()

@router.get("/play")
async def play():
    return play_alarm()

@router.get("/stop")
async def stop():
    return stop_alarm()
