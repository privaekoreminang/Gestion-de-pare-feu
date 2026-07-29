from app.fortigate.interfaces import get_interfaces
from datetime import datetime

alertes_historique = []

# Interfaces importantes à surveiller même sans IP
INTERFACES_SURVEILLEES = ["port1", "port2", "port3", "Vlan10", "Vlan20", "Vlan30"]

def verifier_interfaces():
    """Vérifie si une interface importante est tombée."""
    interfaces = get_interfaces()

    if isinstance(interfaces, dict) and "error" in interfaces:
        return []

    nouvelles_alertes = []

    for iface in interfaces:
        nom = iface["nom"]

        # Surveiller si :
        # 1. L'interface a une IP configurée
        # 2. OU c'est une interface dans la liste de surveillance
        # 3. OU c'est un VLAN
        a_ip        = iface["ip"] != "0.0.0.0"
        surveillee  = nom in INTERFACES_SURVEILLEES
        est_vlan    = iface["type"] == "vlan"

        if not (a_ip or surveillee or est_vlan):
            continue

        if iface["statut"] == "DOWN":
            alerte = {
                "type"      : "INTERFACE_DOWN",
                "niveau"    : "critique",
                "interface" : nom,
                "ip"        : iface["ip"] if a_ip else "trunk/no-ip",
                "message"   : f"⚠️ Interface {nom} est DOWN — trafic LAN interrompu !",
                "heure"     : datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            nouvelles_alertes.append(alerte)

            existe = any(
                a["interface"] == alerte["interface"] and
                a["heure"][:16] == alerte["heure"][:16]
                for a in alertes_historique
            )
            if not existe:
                alertes_historique.append(alerte)

    if len(alertes_historique) > 50:
        alertes_historique.pop(0)

    return nouvelles_alertes

def get_alertes_actives():
    """Retourne les alertes actives (minute en cours)."""
    verifier_interfaces()
    maintenant = datetime.now().strftime("%Y-%m-%d %H:%M")
    return [a for a in alertes_historique if a["heure"][:16] == maintenant]

def get_historique_alertes():
    """Retourne l'historique complet."""
    return list(reversed(alertes_historique))