from app.fortigate.connexion import get
import requests
from app.config import Config

def get_interfaces():
    """Retourne l'état de toutes les interfaces + sous-interfaces VLAN."""
    
    # Endpoint principal
    data = get("monitor/system/interface/select")
    if "error" in data:
        return {"error": data["error"]}

    resultats = data.get("results", {})
    interfaces = []

    for nom, info in resultats.items():
        interfaces.append({
            "nom"      : nom,
            "statut"   : "UP" if info.get("link") else "DOWN",
            "ip"       : info.get("ip", "0.0.0.0"),
            "masque"   : info.get("mask", "N/A"),
            "mac"      : info.get("mac", "N/A"),
            "vitesse"  : info.get("speed", 0),
            "tx_bytes" : info.get("tx_bytes", 0),
            "rx_bytes" : info.get("rx_bytes", 0),
            "type"     : info.get("type", "physical"),
            "vlan_id"  : info.get("vlanid", None),
        })

    # Endpoint sous-interfaces VLAN
    data_vlan = get("cmdb/system/interface")
    if "error" not in data_vlan:
        vlan_list = data_vlan.get("results", [])
        noms_existants = {iface["nom"] for iface in interfaces}

        for vlan in vlan_list:
            nom = vlan.get("name", "")
            # Ajouter uniquement les sous-interfaces absentes
            if nom not in noms_existants and vlan.get("type") == "vlan":
                interfaces.append({
                    "nom"      : nom,
                    "statut"   : "UP" if vlan.get("status") == "up" else "DOWN",
                    "ip"       : vlan.get("ip", "0.0.0.0").split()[0] if vlan.get("ip") else "0.0.0.0",
                    "masque"   : vlan.get("ip", "0.0.0.0 0.0.0.0").split()[-1] if vlan.get("ip") else "N/A",
                    "mac"      : vlan.get("macaddr", "N/A"),
                    "vitesse"  : 1000,
                    "tx_bytes" : 0,
                    "rx_bytes" : 0,
                    "type"     : "vlan",
                    "vlan_id"  : vlan.get("vlanid", None),
                })

    return sorted(interfaces, key=lambda x: x["nom"])

def creer_sous_interface(nom, interface_parent, vlan_id, ip, masque="255.255.255.0"):
    """Crée une sous-interface VLAN."""
    url     = f"{Config.BASE_URL}/api/v2/cmdb/system/interface"
    payload = {
        "name"        : nom,
        "type"        : "vlan",
        "vlanid"      : int(vlan_id),
        "interface"   : interface_parent,
        "ip"          : f"{ip} {masque}",
        "allowaccess" : "ping",
        "status"      : "up",
    }
    try:
        r = requests.post(url, headers=Config.HEADERS, json=payload)
        return r.json()
    except Exception as e:
        return {"error": str(e)}

def modifier_interface(nom, donnees):
    """Modifie une interface existante."""
    url = f"{Config.BASE_URL}/api/v2/cmdb/system/interface/{nom}"
    try:
        r = requests.put(url, headers=Config.HEADERS, json=donnees)
        return r.json()
    except Exception as e:
        return {"error": str(e)}

def toggle_interface(nom, activer=True):
    """Active ou désactive une interface."""
    url     = f"{Config.BASE_URL}/api/v2/cmdb/system/interface/{nom}"
    payload = {"status": "up" if activer else "down"}
    try:
        r = requests.put(url, headers=Config.HEADERS, json=payload)
        return r.json()
    except Exception as e:
        return {"error": str(e)}

def supprimer_sous_interface(nom):
    """Supprime une sous-interface VLAN."""
    url = f"{Config.BASE_URL}/api/v2/cmdb/system/interface/{nom}"
    try:
        r = requests.delete(url, headers=Config.HEADERS)
        return r.json()
    except Exception as e:
        return {"error": str(e)}