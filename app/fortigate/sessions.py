from app.fortigate.connexion import get

def get_resume_sessions():
    """Retourne le résumé global des sessions actives."""
    data = get("monitor/firewall/session?count=100&summary=true")
    if "error" in data:
        return {"error": data["error"]}

    resultats = data.get("results", {})
    summary   = resultats.get("summary", {})

    return {
        "total"          : summary.get("session_count", 0),
        "setup_rate"     : summary.get("setup_rate", 0),
        "matched"        : summary.get("matched_count", 0),
        "npu_sessions"   : summary.get("npu_session_count", 0),
    }

def get_stats_par_politique():
    """Retourne les statistiques de trafic par politique firewall."""
    data = get("monitor/firewall/policy/select")
    if "error" in data:
        return {"error": data["error"]}

    resultats = data.get("results", [])
    politiques = []

    for p in resultats:
        # Ignorer les politiques sans trafic
        if p.get("bytes", 0) == 0 and p.get("active_sessions", 0) == 0:
            continue
        politiques.append({
            "policy_id"       : p.get("policyid", 0),
            "sessions_actives": p.get("active_sessions", 0),
            "bytes"           : p.get("bytes", 0),
            "packets"         : p.get("packets", 0),
            "bytes_mb"        : round(p.get("bytes", 0) / (1024**2), 2),
        })

    return sorted(politiques, key=lambda x: x["bytes"], reverse=True)

def get_compteur_sessions():
    """Retourne le compteur temps réel des sessions."""
    data = get("monitor/system/resource/usage?resource=session")
    if "error" in data:
        return 0

    resultats  = data.get("results", {})
    session    = resultats.get("session", [])
    if isinstance(session, list) and session:
        return session[0].get("current", 0)
    return 0

def get_historique_sessions(periode="1-min"):
    """Retourne l'historique du nombre de sessions."""
    data = get("monitor/system/resource/usage?resource=session")
    if "error" in data:
        return []

    resultats = data.get("results", {})
    session   = resultats.get("session", [])
    if isinstance(session, list) and session:
        valeurs = session[0].get("historical", {}).get(periode, {}).get("values", [])
        return sorted(valeurs, key=lambda x: x[0])
    return []