import os
import subprocess
from dataclasses import dataclass
from typing import Optional


@dataclass
class AlarmState:
    process: Optional[subprocess.Popen] = None
    active: bool = False
    time: Optional[str] = None  # keep as string; you can change later


_state = AlarmState()


def get_alarm_status():
    is_playing = bool(_state.process and _state.process.poll() is None)
    return {
        "playing": is_playing,
        "is_armed": _state.active,
        "set_time": _state.time,
        "status": "triggered" if is_playing else ("armed" if _state.active else "idle"),
    }


def play_alarm():
    # If already playing, stop it first
    if _state.process and _state.process.poll() is None:
        _state.process.terminate()
        _state.process = None

    try:
        sound_path = "/home/pi/Music/alarm.mp3"
        _state.process = subprocess.Popen(["mpg123", "--loop", "0", "-q", sound_path])
        return {"status": "playing"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def stop_alarm():
    # Kill our tracked process
    if _state.process:
        _state.process.terminate()
        _state.process = None

    # “nuclear option”
    os.system("pkill mpg123")
    return {"status": "stopped"}
