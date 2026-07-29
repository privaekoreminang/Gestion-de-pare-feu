import requests
from app.config import Config

def get(endpoint):
    """Effectue un GET sur l'API REST FortiGate."""
    url = f"{Config.BASE_URL}/api/v2/{endpoint}"
    try:
        r = requests.get(url, headers=Config.HEADERS, timeout=10)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        return {"error": "Impossible de joindre le FortiGate"}
    except requests.exceptions.Timeout:
        return {"error": "Timeout — FortiGate ne répond pas"}
    except requests.exceptions.HTTPError as e:
        return {"error": f"Erreur HTTP {e.response.status_code}"}
    except Exception as e:
        return {"error": str(e)}

def verifier_connexion():
    """Vérifie que la connexion API fonctionne."""
    data = get("monitor/system/status")
    if "error" in data:
        return False, data["error"]
    return True, data