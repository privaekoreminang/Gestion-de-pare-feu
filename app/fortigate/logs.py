import subprocess
from app.fortigate.connexion import get
from app.config import Config

def _ssh_command(commandes):
    """Exécute des commandes SSH avec mot de passe."""
    try:
        commande_str = "\n".join(commandes) + "\nexit\n"
        result = subprocess.run(
            [
                "sshpass", f"-p{Config.FORTIGATE_PASSWORD}",
                "ssh",
                "-o", "StrictHostKeyChecking=no",
                "-o", "KexAlgorithms=+diffie-hellman-group14-sha1",
                "-o", "HostKeyAlgorithms=+ssh-rsa",
                "-o", "PubkeyAuthentication=no",
                f"{Config.FORTIGATE_USER}@{Config.FORTIGATE_IP}",
            ],
            input=commande_str,
            capture_output=True,
            text=True,
            timeout=15,
        )
        return result.stdout
    except subprocess.TimeoutExpired:
        return ""
    except Exception as e:
        return f"ERREUR: {e}"

def get_logs_trafic(lignes=20):
    output = _ssh_command([
        "execute log filter category 0",
        "execute log filter view-lines 20",  # ← rows → view-lines
        "execute log display",
    ])
    if not output or output.startswith("ERREUR"):
        return {"source": "ssh", "lignes": []}
    lignes_log = [l for l in output.strip().split("\n") if l.strip()]
    return {"source": "ssh", "lignes": lignes_log[:lignes]}

def get_logs_evenements(lignes=20):
    output = _ssh_command([
        "execute log filter category 1",
        "execute log filter view-lines 20",  # ← rows → view-lines
        "execute log display",
    ])
    if not output or output.startswith("ERREUR"):
        return {"source": "ssh", "lignes": []}
    lignes_log = [l for l in output.strip().split("\n") if l.strip()]
    return {"source": "ssh", "lignes": lignes_log[:lignes]}

def get_stats_trafic_politique():
    """Récupère les stats de trafic par politique via API."""
    data = get("monitor/firewall/policy/select")
    if "error" in data:
        return {"error": data["error"]}

    resultats = data.get("results", [])
    return sorted([{
        "policy_id" : p.get("policyid", 0),
        "sessions"  : p.get("active_sessions", 0),
        "bytes"     : p.get("bytes", 0),
        "bytes_mb"  : round(p.get("bytes", 0) / (1024**2), 2),
        "packets"   : p.get("packets", 0),
    } for p in resultats], key=lambda x: x["bytes"], reverse=True)