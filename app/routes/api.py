from flask import Blueprint, jsonify
from app.fortigate.systeme    import get_performance, get_ressources
from app.fortigate.interfaces import get_interfaces
from app.fortigate.sessions   import get_resume_sessions, get_compteur_sessions
from app.fortigate.firewall   import get_politiques
from app.fortigate.logs       import get_logs_trafic, get_logs_evenements, get_stats_trafic_politique
from app.alertes.detecteur import get_alertes_actives, get_historique_alertes
from flask import request as flask_request
from app.fortigate.firewall import (
    creer_politique, modifier_politique,
    toggle_politique, supprimer_politique
)
from app.fortigate.interfaces import (
    creer_sous_interface, modifier_interface,
    toggle_interface, supprimer_sous_interface
)



api_bp = Blueprint("api", __name__)

@api_bp.route("/systeme")
def api_systeme():
    return jsonify(get_performance())

@api_bp.route("/ressources")
def api_ressources():
    return jsonify(get_ressources())

@api_bp.route("/interfaces")
def api_interfaces():
    return jsonify(get_interfaces())

@api_bp.route("/sessions")
def api_sessions():
    return jsonify(get_resume_sessions())

@api_bp.route("/sessions/compteur")
def api_compteur_sessions():
    return jsonify({"compteur": get_compteur_sessions()})

@api_bp.route("/firewall/politiques")
def api_politiques():
    return jsonify(get_politiques())

@api_bp.route("/logs/trafic")
def api_logs_trafic():
    return jsonify(get_logs_trafic(50))

@api_bp.route("/logs/evenements")
def api_logs_evenements():
    return jsonify(get_logs_evenements(50))

@api_bp.route("/logs/stats")
def api_logs_stats():
    return jsonify(get_stats_trafic_politique())

@api_bp.route("/alertes")
def api_alertes():
    return jsonify(get_alertes_actives())

@api_bp.route("/alertes/historique")
def api_alertes_historique():
    return jsonify(get_historique_alertes())

# ─── Firewall ────────────────────────────────────────────
@api_bp.route("/firewall/politiques", methods=["POST"])
def api_creer_politique():
    data = flask_request.get_json()
    resultat = creer_politique(
        nom        = data.get("nom"),
        src_intf   = data.get("src_intf"),
        dst_intf   = data.get("dst_intf"),
        src_addr   = data.get("src_addr", "all"),
        dst_addr   = data.get("dst_addr", "all"),
        action     = data.get("action", "accept"),
        nat        = data.get("nat", "enable"),
        service    = data.get("service", "ALL"),
    )
    return jsonify(resultat)

@api_bp.route("/firewall/politiques/<int:policy_id>", methods=["PUT"])
def api_modifier_politique(policy_id):
    data = flask_request.get_json()
    return jsonify(modifier_politique(policy_id, data))

@api_bp.route("/firewall/politiques/<int:policy_id>/toggle", methods=["PUT"])
def api_toggle_politique(policy_id):
    data    = flask_request.get_json()
    activer = data.get("activer", True)
    return jsonify(toggle_politique(policy_id, activer))

@api_bp.route("/firewall/politiques/<int:policy_id>", methods=["DELETE"])
def api_supprimer_politique(policy_id):
    return jsonify(supprimer_politique(policy_id))

# ─── Interfaces ──────────────────────────────────────────
@api_bp.route("/interfaces/creer", methods=["POST"])
def api_creer_interface():
    data = flask_request.get_json()
    resultat = creer_sous_interface(
        nom              = data.get("nom"),
        interface_parent = data.get("parent"),
        vlan_id          = data.get("vlan_id"),
        ip               = data.get("ip"),
        masque           = data.get("masque", "255.255.255.0"),
    )
    return jsonify(resultat)

@api_bp.route("/interfaces/<nom>/toggle", methods=["PUT"])
def api_toggle_interface(nom):
    data    = flask_request.get_json()
    activer = data.get("activer", True)
    return jsonify(toggle_interface(nom, activer))

@api_bp.route("/interfaces/<nom>", methods=["DELETE"])
def api_supprimer_interface(nom):
    return jsonify(supprimer_sous_interface(nom))