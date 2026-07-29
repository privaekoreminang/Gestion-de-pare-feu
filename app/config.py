import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # FortiGate
    FORTIGATE_IP       = os.getenv("FORTIGATE_IP", "172.16.31.1")
    FORTIGATE_TOKEN    = os.getenv("FORTIGATE_TOKEN")
    FORTIGATE_PORT     = int(os.getenv("FORTIGATE_PORT", 80))
    FORTIGATE_PROTOCOL = os.getenv("FORTIGATE_PROTOCOL", "http")
    FORTIGATE_USER     = os.getenv("FORTIGATE_USER", "admin")
    FORTIGATE_PASSWORD = os.getenv("FORTIGATE_PASSWORD", "")
    BASE_URL           = f"{FORTIGATE_PROTOCOL}://{FORTIGATE_IP}:{FORTIGATE_PORT}"
    HEADERS            = {"Authorization": f"Bearer {FORTIGATE_TOKEN}"}

    # Flask
    APP_HOST  = os.getenv("APP_HOST", "0.0.0.0")
    APP_PORT  = int(os.getenv("APP_PORT", 5000))
    APP_DEBUG = os.getenv("APP_DEBUG", "True") == "True"

    # Seuils d'alertes
    SEUIL_CPU      = 80
    SEUIL_RAM      = 90
    SEUIL_SESSIONS = 1000