from typing import Dict

from kasa import Credentials, Device

from app.core.settings import TP_PASSWORD, TP_USERNAME

# Cache bulb objects by IP
bulbs: Dict[str, Device] = {}

# Cache other devices (switch/plug) by IP
devices: Dict[str, Device] = {}

KASA_CREDS = Credentials(TP_USERNAME, TP_PASSWORD) if TP_USERNAME and TP_PASSWORD else None
