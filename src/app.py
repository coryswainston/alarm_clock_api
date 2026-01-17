import os
import subprocess
from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
from kasa import Discover, DeviceType, Credentials

load_dotenv()

app = FastAPI()

alarm_process = None
alarm_active = False
alarm_time = None

@app.get("/alarm/status")
async def get_alarm_status():
    global alarm_process, alarm_active, alarm_time
    is_playing = bool(alarm_process and alarm_process.poll() is None)

    return {
        "playing": is_playing,
        "is_armed": alarm_active,
        "set_time": alarm_time,
        "status": "triggered" if is_playing else ("armed" if alarm_active else "idle"),
    }

@app.get("/alarm/play")
async def play_alarm():
    global alarm_process

    if alarm_process and alarm_process.poll() is None:
        alarm_process.terminate()

    try:
        sound_path = "/home/pi/Music/alarm.mp3"
        alarm_process = subprocess.Popen(["mpg123", "--loop", "0", "-q", sound_path])
        return {"status": "playing"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/alarm/stop")
async def stop_alarm():
    global alarm_process
    if alarm_process:
        alarm_process.terminate()
        alarm_process = None

    os.system("pkill mpg123")
    return {"status": "stopped"}


bulbs = {}
devices = {}

TP_USERNAME = os.getenv("TP_USERNAME")
TP_PASSWORD = os.getenv("TP_PASSWORD")
KASA_CREDS = Credentials(TP_USERNAME, TP_PASSWORD) if TP_USERNAME and TP_PASSWORD else None

async def get_bulb(ip: str):
    if ip not in bulbs:
        try:
            device = await Discover.discover_single(ip)
            if device.device_type != DeviceType.Bulb:
                raise HTTPException(status_code=400, detail="Device at this IP is not a bulb")
            bulbs[ip] = device
        except Exception as e:
            raise HTTPException(status_code=404, detail=f"Could not find bulb: {str(e)}")

    bulb = bulbs[ip]
    await bulb.update()
    return bulb

async def get_switch(ip: str):
    if not KASA_CREDS:
        raise HTTPException(status_code=500, detail="Missing TP_USERNAME/TP_PASSWORD in environment")

    if ip not in devices:
        try:
            device = await Discover.discover_single(ip, credentials=KASA_CREDS)
            devices[ip] = device
        except Exception as e:
            raise HTTPException(status_code=404, detail=f"Switch not found: {e}")

    device = devices[ip]
    await device.update()
    return device

@app.get("/status/{ip}")
async def get_status(ip: str):
    bulb = await get_bulb(ip)

    if not bulb.is_on:
        return {"current_scene": "off", "is_on": False}

    curr_br = bulb.brightness
    curr_temp = bulb.color_temp
    curr_hsv = bulb.hsv

    detected_scene = "custom"

    if curr_hsv:
        if abs(curr_temp - 2500) < 100 and curr_br <= 10:
            detected_scene = "night"
    elif curr_temp:
        if abs(curr_temp - 3000) < 100 and curr_br >= 90:
            detected_scene = "bright"

    return {
        "current_scene": detected_scene,
        "is_on": bulb.is_on,
        "details": {"brightness": curr_br, "color_temp": curr_temp, "hsv": curr_hsv},
    }

@app.get("/scene/{ip}/{mode}")
async def set_scene(ip: str, mode: str):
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

@app.get("/switch/{ip}/status")
async def get_switch_status(ip: str):
    sw = await get_switch(ip)
    return {"is_on": sw.is_on, "name": sw.alias, "model": sw.model}

@app.get("/switch/{ip}/{state}")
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

    return {"status": "success", "is_on": sw.is_on}
