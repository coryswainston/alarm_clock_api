from fastapi import HTTPException
from kasa import DeviceType, Discover

from app.services.kasa_cache import bulbs


async def get_bulb(ip: str):
    """
    Connects to the bulb using discover_single and caches the device by IP.
    """
    if ip not in bulbs:
        try:
            device = await Discover.discover_single(ip)

            if device.device_type != DeviceType.Bulb:
                raise HTTPException(status_code=400, detail="Device at this IP is not a bulb")

            bulbs[ip] = device
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=404, detail=f"Could not find bulb: {str(e)}")

    bulb = bulbs[ip]
    await bulb.update()
    return bulb


async def get_bulb_status(ip: str):
    bulb = await get_bulb(ip)
    if not bulb.is_on:
        return {"current_scene": "off", "is_on": False}

    curr_br = bulb.brightness
    curr_temp = bulb.color_temp
    curr_hsv = bulb.hsv  # (h, s, v) or None

    detected_scene = "custom"

    # Match your original logic exactly
    if curr_hsv:
        if abs(curr_temp - 2500) < 100 and curr_br <= 10:
            detected_scene = "night"
    elif curr_temp:
        if abs(curr_temp - 3000) < 100 and curr_br >= 90:
            detected_scene = "bright"

    return {
        "current_scene": detected_scene,
        "is_on": bulb.is_on,
        "details": {
            "brightness": curr_br,
            "color_temp": curr_temp,
            "hsv": curr_hsv,
        },
    }


async def set_bulb_scene(ip: str, mode: str):
    bulb = await get_bulb(ip)
    mode = mode.lower()

    if mode == "bright":
        await bulb.turn_on()
        await bulb.set_color_temp(3000)
        await bulb.set_brightness(100)

    elif mode == "night":
        await bulb.turn_on()
        await bulb.set_color_temp(2500)
        await bulb.set_brightness(5)

    elif mode == "off":
        await bulb.turn_off()

    else:
        raise HTTPException(status_code=400, detail="Modes: bright, night, off")

    return {"status": "success", "mode": mode}
