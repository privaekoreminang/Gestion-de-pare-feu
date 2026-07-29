from app.fortigate.connexion import get

def get_statut_systeme():
    """Retourne les infos générales du FortiGate."""
    data = get("monitor/system/status")
    if "error" in data:
        return {"error": data["error"]}
    resultats = data.get("results", {})
    return {
        "modele"   : resultats.get("model_name", "N/A"),
        "numero"   : resultats.get("model_number", "N/A"),
        "hostname" : resultats.get("hostname", "N/A"),
        "disque"   : resultats.get("log_disk_status", "N/A"),
    }

def get_performance():
    """Retourne CPU et RAM du FortiGate."""
    data = get("monitor/system/performance/status")
    if "error" in data:
        return {"error": data["error"]}

    resultats = data.get("results", {})

    # CPU : user + system au niveau global (pas cores)
    cpu_data  = resultats.get("cpu", {})
    cpu_usage = cpu_data.get("user", 0) + cpu_data.get("system", 0)

    # RAM : used / total * 100
    mem_data  = resultats.get("mem", {})
    mem_total = mem_data.get("total", 1)
    mem_used  = mem_data.get("used", 0)
    ram_usage = round((mem_used / mem_total) * 100, 1) if mem_total > 0 else 0

    return {
        "cpu_usage" : cpu_usage,
        "ram_usage" : ram_usage,
        "mem_total" : round(mem_total / (1024**3), 2),  # en GB
        "mem_used"  : round(mem_used  / (1024**3), 2),  # en GB
        "uptime"    : resultats.get("uptime", "N/A"),
    }

def get_ressources():
    """Retourne l'utilisation des ressources réseau."""
    data = get("monitor/system/resource/usage")
    if "error" in data:
        return {"error": data["error"]}

    resultats = data.get("results", {})

    def extraire_current(valeur):
        """Extrait la valeur current — gère liste de dicts ou dict simple."""
        if isinstance(valeur, list) and valeur:
            item = valeur[0]
            return item.get("current", 0) if isinstance(item, dict) else item
        elif isinstance(valeur, dict):
            return valeur.get("current", 0)
        return valeur if isinstance(valeur, (int, float)) else 0

    return {
        "sessions" : extraire_current(resultats.get("session", 0)),
        "cpu"      : extraire_current(resultats.get("cpu", 0)),
        "memoire"  : extraire_current(resultats.get("mem", 0)),
    }

def get_historique(metrique="session", periode="1-min"):
    """Retourne l'historique d'une métrique sur une période donnée."""
    data = get("monitor/system/resource/usage")
    if "error" in data:
        return []

    resultats = data.get("results", {})
    metrique_data = resultats.get(metrique, {})

    if isinstance(metrique_data, list) and metrique_data:
        metrique_data = metrique_data[0]

    if isinstance(metrique_data, dict):
        valeurs = metrique_data.get("historical", {}).get(periode, {}).get("values", [])
        return sorted(valeurs, key=lambda x: x[0])
    return []