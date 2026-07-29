# 🔥 FortiGate Manager

**Application web de gestion et de supervision des performances d'un pare-feu FortiGate**, développée en Python/Flask. Projet de soutenance (DTS) réalisé dans le cadre de la Licence Professionnelle Réseaux et Systèmes Numériques à l'INPTIC (Libreville, Gabon).

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-000000?style=flat&logo=flask&logoColor=white)
![FortiOS](https://img.shields.io/badge/FortiOS-7.0.9-EE3124?style=flat&logo=fortinet&logoColor=white)
![Chart.js](https://img.shields.io/badge/Chart.js-FF6384?style=flat&logo=chartdotjs&logoColor=white)
![GNS3](https://img.shields.io/badge/GNS3-Simulation-1E9DE3?style=flat&logo=gns3&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-lightgrey?style=flat)

---

## 📌 Contexte

La supervision native d'un FortiGate (interface web + CLI) impose de naviguer entre plusieurs menus pour obtenir une vision globale de l'état du système (CPU, mémoire, interfaces, sessions, règles). Ce projet centralise l'ensemble de ces indicateurs dans une interface web unique, actualisée en temps réel, tout en ajoutant des capacités d'administration active (création de règles firewall, gestion des sous-interfaces VLAN, détection automatique de pannes).

Développé et validé dans un environnement virtualisé **GNS3 + VMware**, sur un **FortiGate-VM64-KVM (FortiOS 7.0.9)**.

## 🖥️ Aperçu

| Dashboard temps réel | Détection de panne d'interface |
|---|---|
| ![Dashboard](screenshots/dashboard.png) | ![Alerte critique](screenshots/alerte-critique.png) |

| Règles Firewall | Interfaces & VLAN |
|---|---|
| ![Firewall](screenshots/firewall.png) | ![Interfaces](screenshots/interfaces.png) |

| Sessions actives | Journaux (SSH) |
|---|---|
| ![Sessions](screenshots/sessions.png) | ![Logs](screenshots/logs.png) |

## ✨ Fonctionnalités

- **Dashboard temps réel** — CPU, RAM, sessions actives, interfaces up/down, graphiques dynamiques (Chart.js), rafraîchissement toutes les 5 secondes
- **Interfaces & VLAN** — état, IP, trafic RX/TX par interface physique et sous-interface VLAN ; création de sous-interfaces depuis l'UI
- **Firewall** — consultation, création, activation/désactivation et suppression de règles de sécurité
- **Sessions** — suivi du nombre de sessions actives et répartition du trafic par politique
- **Logs** — récupération des journaux de trafic et d'événements via SSH (endpoints non exposés par l'API REST sur FortiOS 7.0.9)
- **Alertes** — détection automatique de panne sur les interfaces critiques (port trunk, VLANs), historique horodaté, badge visuel sur toute l'application

## 🏗️ Architecture

Architecture modulaire inspirée du modèle MVC :

```
Firewall-manager/
├── app/
│   ├── fortigate/         # Couche de communication FortiGate (API REST + SSH)
│   │   ├── connexion.py   # Client HTTP générique vers l'API REST FortiOS
│   │   ├── systeme.py     # CPU, RAM, uptime, ressources
│   │   ├── interfaces.py  # Interfaces physiques + VLAN (lecture/écriture)
│   │   ├── firewall.py    # Politiques de sécurité (CRUD)
│   │   ├── sessions.py    # Sessions actives, stats par politique
│   │   └── logs.py        # Logs trafic/événements via SSH
│   ├── alertes/
│   │   └── detecteur.py   # Détection de panne d'interface + historique
│   ├── routes/
│   │   ├── dashboard.py   # Routes des vues HTML
│   │   └── api.py         # API interne JSON consommée par le frontend
│   ├── templates/         # Vues Jinja2 (dashboard, interfaces, firewall, sessions, logs, alertes)
│   ├── static/             # CSS + JS (dashboard.js : appels API + Chart.js)
│   └── config.py          # Configuration centralisée (variables d'environnement)
├── tests/                 # Tests unitaires (connexion, API)
├── run.py                 # Point d'entrée de l'application
└── requirements.txt
```

Deux canaux de communication avec le FortiGate :
- **API REST FortiOS** (authentification par clé API) — lecture (monitoring) et écriture (règles, VLAN)
- **SSH** — récupération des logs, non complètement exposés par l'API sur FortiOS 7.0.9

## 🌐 Topologie de test (GNS3)

![Topologie GNS3](screenshots/topologie-gns3.png)

| Interface | Rôle | Réseau |
|---|---|---|
| port1 | WAN — Internet | Réseau externe simulé |
| port2 | Trunk vers switch (LAN) | VLAN 10, 20, 30 |
| port3 | Gestion (machine Python) | 172.16.31.0/24 |
| Vlan10 | Poste Windows | 192.168.10.0/24 |
| Vlan20 | Poste Ubuntu | 192.168.20.0/24 |
| Vlan30 | Serveur FTP | 192.168.30.0/24 |

## 🛠️ Stack technique

| Composant | Technologie |
|---|---|
| Backend | Python 3.13 + Flask |
| Communication API | `requests` (REST/HTTP) |
| Communication CLI | SSH (`sshpass`) |
| Frontend | HTML5 / CSS3 / JavaScript |
| Graphiques | Chart.js |
| Environnement de test | GNS3 + VMware, FortiGate-VM64-KVM (FortiOS 7.0.9) |

## 📡 API interne

| Endpoint | Méthode | Fonction |
|---|---|---|
| `/api/systeme` | GET | CPU, RAM, indicateurs système |
| `/api/interfaces` | GET | État interfaces physiques + VLAN |
| `/api/interfaces/creer` | POST | Création d'une sous-interface VLAN |
| `/api/sessions` | GET | Résumé des sessions actives |
| `/api/firewall/politiques` | GET / POST | Consultation / création de règles |
| `/api/firewall/politiques/<id>/toggle` | PUT | Activation / désactivation d'une règle |
| `/api/firewall/politiques/<id>` | DELETE | Suppression d'une règle |
| `/api/logs/trafic` | GET | Journaux de trafic (SSH) |
| `/api/logs/evenements` | GET | Journaux d'événements (SSH) |
| `/api/alertes` | GET | Alertes actives |

## 🚀 Installation

```bash
git clone https://github.com/privaekoreminang/Firewall-manager.git
cd Firewall-manager
python -m venv env
source env/bin/activate      # Windows : env\Scripts\activate
pip install -r requirements.txt
```

Créer un fichier `.env` à la racine du projet (voir `.env.example`) :

```env
FORTIGATE_IP=172.16.31.1
FORTIGATE_PORT=80
FORTIGATE_PROTOCOL=http
FORTIGATE_TOKEN=votre_cle_api_fortigate
FORTIGATE_USER=admin
FORTIGATE_PASSWORD=votre_mot_de_passe
APP_HOST=0.0.0.0
APP_PORT=5000
APP_DEBUG=False
```

Lancer l'application :

```bash
python run.py
```

L'interface est accessible sur `http://localhost:5000`.

## ⚠️ Limites connues

- Communication API en **HTTP non chiffré** (limitation du certificat TLS auto-signé en environnement de labo) — à corriger avant tout déploiement en production
- Le mot de passe SSH transite en argument de commande (`sshpass`), potentiellement visible dans la liste des processus système le temps de l'exécution
- Alertes limitées à la détection de panne d'interface (pas encore de seuils CPU/RAM/sessions)
- Pas d'authentification pour les utilisateurs de l'application elle-même
- Testé uniquement sur FortiGate-VM64-KVM (FortiOS 7.0.9), pas de validation sur matériel physique

## 🔭 Perspectives

- Sécurisation des échanges via HTTPS
- Seuils d'alerte paramétrables (CPU, RAM, sessions)
- Authentification et gestion des droits d'accès
- Export de rapports périodiques au format PDF
- Supervision simultanée de plusieurs équipements FortiGate

## 👤 Auteur

**Priva EKORE MINANG**
Étudiant en Licence Professionnelle Réseaux et Systèmes Numériques — INPTIC, Libreville
Candidat SOC Analyst / Administrateur Réseaux (Cybastion — CCNA/CCST/CyberOps)

[LinkedIn](https://linkedin.com/in/priva-ekore-minang) · [GitHub](https://github.com/privaekoreminang)
