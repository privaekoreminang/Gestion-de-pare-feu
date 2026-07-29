import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.fortigate.logs import get_logs_trafic, get_logs_evenements, get_stats_trafic_politique
from app.fortigate.connexion import verifier_connexion
from app.fortigate.systeme import get_performance, get_ressources
from app.fortigate.interfaces import get_interfaces
from app.fortigate.firewall import get_politiques, get_adresses

from app.fortigate.sessions import (
    get_resume_sessions,
    get_stats_par_politique,
    get_compteur_sessions
)

def test():
    print("Test de connexion au FortiGate...")
    succes, data = verifier_connexion()

    if succes:
        resultats = data.get("results", {})
        print("✅ Connexion réussie !")
        print(f"   Modèle    : {resultats.get('model_name', 'N/A')}")
        print(f"   Numéro    : {resultats.get('model_number', 'N/A')}")
        print(f"   Modèle ID : {resultats.get('model', 'N/A')}")
        print(f"   Hostname  : {resultats.get('hostname', 'N/A')}")
        print(f"   Disque    : {resultats.get('log_disk_status', 'N/A')}")
    else:
        print(f"❌ Échec : {data}")

if __name__ == "__main__":
    test()


def test_metriques():
    print("\n--- Test métriques système ---")
    
    perf = get_performance()
    print(f"CPU     : {perf.get('cpu_usage')} %")
    print(f"RAM     : {perf.get('ram_usage')} %")
    print(f"Uptime  : {perf.get('uptime')}")

    res = get_ressources()
    print(f"\nSessions actives : {res.get('sessions')}")
    print(f"CPU              : {res.get('cpu')} %")
    print(f"Mémoire          : {res.get('memoire')} %")


def test_interfaces():
    print("\n--- Test interfaces réseau ---")
    interfaces = get_interfaces()

    if "error" in interfaces:
        print(f"❌ Erreur : {interfaces['error']}")
        return

    for iface in interfaces:
        statut = "🟢" if iface["statut"] == "UP" else "🔴"
        vlan   = f"  [VLAN {iface['vlan_id']}]" if iface.get("vlan_id") else ""
        print(f"{statut} {iface['nom']:<15} IP: {iface['ip']:<18} Type: {iface['type']:<10}{vlan}")



def test_sessions():
    print("\n--- Test sessions actives ---")

    # Résumé global
    resume = get_resume_sessions()
    if "error" in resume:
        print(f"❌ Erreur résumé : {resume['error']}")
    else:
        print(f"Total sessions   : {resume['total']}")
        print(f"Setup rate       : {resume['setup_rate']} sessions/s")

    # Compteur temps réel
    compteur = get_compteur_sessions()
    print(f"Compteur live    : {compteur}")

    # Stats par politique
    print(f"\nPolitiques actives :")
    politiques = get_stats_par_politique()
    if isinstance(politiques, list):
        if politiques:
            for p in politiques:
                print(f"   Policy {p['policy_id']:<5} "
                      f"Sessions: {p['sessions_actives']:<5} "
                      f"Trafic: {p['bytes_mb']} MB")
        else:
            print("   Aucune politique avec trafic actif")
    else:
        print(f"❌ Erreur politiques : {politiques.get('error')}")


def test_firewall():
    print("\n--- Test règles Firewall ---")

    politiques = get_politiques()
    if isinstance(politiques, dict) and "error" in politiques:
        print(f"❌ Erreur : {politiques['error']}")
        return

    print(f"Nombre de politiques : {len(politiques)}")
    for p in politiques:
        action = "✅ ALLOW" if p["action"] == "accept" else "❌ DENY"
        print(f"   [{p['id']}] {p['nom']:<20} "
              f"{p['src_intf']} → {p['dst_intf']} "
              f"{action}")


def test_logs():
    print("\n--- Test logs ---")

    # Logs trafic via SSH
    logs_trafic = get_logs_trafic(10)
    if "error" in logs_trafic:
        print(f"❌ Logs trafic : {logs_trafic['error']}")
    else:
        print(f"✅ Logs trafic ({len(logs_trafic['lignes'])} lignes) :")
        for ligne in logs_trafic["lignes"][:5]:
            print(f"   {ligne[:80]}")

    # Logs événements via SSH
    logs_events = get_logs_evenements(10)
    if "error" in logs_events:
        print(f"❌ Logs événements : {logs_events['error']}")
    else:
        print(f"\n✅ Logs événements ({len(logs_events['lignes'])} lignes) :")
        for ligne in logs_events["lignes"][:5]:
            print(f"   {ligne[:80]}")

    # Stats trafic par politique
    stats = get_stats_trafic_politique()
    print(f"\n✅ Stats trafic par politique :")
    for p in stats[:5]:
        print(f"   Policy {p['policy_id']} | "
              f"Sessions: {p['sessions']} | "
              f"Trafic: {p['bytes_mb']} MB | "
              f"Paquets: {p['packets']}")


if __name__ == "__main__":
    test()
    test_metriques()
    test_interfaces()
    test_sessions()
    test_firewall()
    test_logs()
