from flask import Blueprint, render_template
from app.fortigate.systeme import get_statut_systeme

dashboard_bp = Blueprint("dashboard", __name__)

@dashboard_bp.route("/")
def index():
    statut = get_statut_systeme()
    return render_template("dashboard.html", statut=statut)

@dashboard_bp.route("/interfaces")
def interfaces():
    return render_template("interfaces.html")

@dashboard_bp.route("/sessions")
def sessions():
    return render_template("sessions.html")

@dashboard_bp.route("/firewall")
def firewall():
    return render_template("firewall.html")

@dashboard_bp.route("/logs")
def logs():
    return render_template("logs.html")

@dashboard_bp.route("/alertes")
def alertes():
    return render_template("alertes.html")