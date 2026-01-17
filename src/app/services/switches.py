from fastapi import HTTPException
from kasa import Discover

from app.services.kasa_cache import KASA_CREDS, devices


async def get_switch(ip: str):
    """
    Connects to a Switch/Plug using credentials (required for your auth-needed device),
    caches the device by IP, and refreshes state.
    """
    if not KASA_CREDS:
        raise HTTPException(
            status_code=500,
            detail="Missing TP_USERNAME/TP_PASSWORD (set in .env on this machine).",
        )

    if ip not in devices:
        try:
            device = await Discover.discover_single(ip, credentials=KASA_CREDS)
            devices[ip] = device
        except Exception as e:
            # keep it simple; if you want full repr like your original, log it here
            raise HTTPException(status_code=404, detail=f"Switch not found: {e}")

    device = devices[ip]
    await device.update()
    return device


async def get_switch_status(ip: str):
    sw = await get_switch(ip)
    return {
        "is_on": sw.is_on,
        "name": sw.alias,
        "model": sw.model,
    }


async def control_switch(ip: str, state: str):
    sw = await get_switch(ip)
    s = state.lower()

    if s == "on":
        await sw.turn_on()
    elif s == "off":
        await sw.turn_off()
    elif s == "toggle":
        await (sw.turn_off() if sw.is_on else sw.turn_on())
    else:
        raise HTTPException(status_code=400, detail="Use 'on', 'off', or 'toggle'")

    # match your original response shape
    return {"status": "success", "is_on": sw.is_on}
