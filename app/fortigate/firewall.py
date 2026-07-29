from app.fortigate.connexion import get
import requests
from app.config import Config

def get_politiques():
    """Retourne toutes les politiques firewall configurées."""
    data = get("cmdb/firewall/policy")
    if "error" in data:
        return {"error": data["error"]}

    resultats = data.get("results", [])
    politiques = []

    for p in resultats:
        politiques.append({
            "id"          : p.get("policyid", 0),
            "nom"         : p.get("name", "N/A"),
            "src_intf"    : [i.get("name") for i in p.get("srcintf", [])],
            "dst_intf"    : [i.get("name") for i in p.get("dstintf", [])],
            "src_addr"    : [a.get("name") for a in p.get("srcaddr", [])],
            "dst_addr"    : [a.get("name") for a in p.get("dstaddr", [])],
            "action"      : p.get("action", "N/A"),
            "statut"      : p.get("status", "N/A"),
            "service"     : [s.get("name") for s in p.get("service", [])],
            "nat"         : p.get("nat", "disable"),
            "commentaire" : p.get("comments", ""),
        })

    return politiques

def get_adresses():
    """Retourne les objets adresse configurés."""
    data = get("cmdb/firewall/address")
    if "error" in data:
        return {"error": data["error"]}

    resultats = data.get("results", [])
    adresses  = []

    for a in resultats:
        adresses.append({
            "nom"    : a.get("name", "N/A"),
            "type"   : a.get("type", "N/A"),
            "subnet" : a.get("subnet", "N/A"),
            "fqdn"   : a.get("fqdn", ""),
        })

    return adresses

def creer_politique(nom, src_intf, dst_intf, src_addr, dst_addr,
                    action="accept", nat="enable", service="ALL"):
    """Crée une nouvelle règle firewall."""
    url     = f"{Config.BASE_URL}/api/v2/cmdb/firewall/policy"
    payload = {
        "name"    : nom,
        "srcintf" : [{"name": src_intf}],
        "dstintf" : [{"name": dst_intf}],
        "srcaddr" : [{"name": src_addr}],
        "dstaddr" : [{"name": dst_addr}],
        "action"  : action,
        "status"  : "enable",
        "service" : [{"name": service}],
        "nat"     : nat,
    }
    try:
        r = requests.post(url, headers=Config.HEADERS, json=payload)
        return r.json()
    except Exception as e:
        return {"error": str(e)}

def modifier_politique(policy_id, donnees):
    """Modifie une règle firewall existante."""
    url = f"{Config.BASE_URL}/api/v2/cmdb/firewall/policy/{policy_id}"
    try:
        r = requests.put(url, headers=Config.HEADERS, json=donnees)
        return r.json()
    except Exception as e:
        return {"error": str(e)}

def toggle_politique(policy_id, activer=True):
    """Active ou désactive une règle firewall."""
    url     = f"{Config.BASE_URL}/api/v2/cmdb/firewall/policy/{policy_id}"
    payload = {"status": "enable" if activer else "disable"}
    try:
        r = requests.put(url, headers=Config.HEADERS, json=payload)
        return r.json()
    except Exception as e:
        return {"error": str(e)}

def supprimer_politique(policy_id):
    """Supprime une règle firewall."""
    url = f"{Config.BASE_URL}/api/v2/cmdb/firewall/policy/{policy_id}"
    try:
        r = requests.delete(url, headers=Config.HEADERS)
        return r.json()
    except Exception as e:
        return {"error": str(e)}