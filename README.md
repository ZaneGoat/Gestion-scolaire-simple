# ScolarX - Système de Gestion d'École (Public)

ScolarX est une application web moderne développée avec Flask pour la gestion complète d'un établissement scolaire. Elle propose deux interfaces distinctes pour les Administrateurs et les Enseignants, permettant une gestion fluide des étudiants, des présences, des notes et des rapports.

## 🚀 Fonctionnalités

### 🔐 Authentification & Rôles
- Système de connexion sécurisé avec distinction des rôles (Admin vs Enseignant).
- Redirection automatique vers l'espace dédié après connexion.

### 🛠️ Espace Administrateur
- **Tableau de Bord :** Statistiques en temps réel (Effectifs, Profs, Classes).
- **Gestion des Étudiants :**
    - Ajout avec génération automatique du numéro d'étudiant (ex: S001).
    - Modification, consultation de profil détaillé et suppression.
    - Recherche filtrable par nom ou numéro.
- **Gestion des Enseignants :** Création et gestion des comptes enseignants.
- **Gestion des Classes :** Création de classes avec capacité et attribution d'un prof principal.
- **Gestion des Matières :** Organisation du programme scolaire.

### 👨‍🏫 Espace Enseignant
- **Dashboard Personnel :** Accès rapide aux classes et matières assignées.
- **Gestion des Présences :**
    - Appel numérique par classe et par date.
    - Statuts : Présent, Absent, En retard.
- **Gestion des Notes :**
    - Saisie des notes par examen (Contrôle 1, 2, Examen Final).
    - Calcul automatique des moyennes.
- **Rapports & Bulletins :**
    - **Bulletin Étudiant :** Récapitulatif individuel des notes et de l'assiduité.
    - **Rapport de Classe :** Statistiques de performance globale.
    - **Export PDF :** Pages optimisées pour l'impression ou l'export PDF.

## 🛠️ Pile Technique
- **Backend :** Python / Flask
- **Base de données :** SQLite (via Flask-SQLAlchemy)
- **Frontend :** HTML5 (Jinja2), CSS3 (Vanilla CSS moderne), FontAwesome
- **Authentification :** Flask-Login

## 📥 Installation

1. **Cloner le projet :**
   ```bash
   git clone <url-du-repo>
   cd imane
   ```

2. **Installer les dépendances :**
   ```bash
   pip install flask flask-sqlalchemy flask-login
   ```

3. **Initialiser la base de données & les données de test :**
   ```bash
   python seed.py
   ```

4. **Lancer l'application :**
   ```bash
   python app.py
   ```
   L'application sera disponible sur `http://127.0.0.1:5000`.

## 🔑 Identifiants par défaut (Test)

| Rôle | Utilisateur | Mot de passe |
| :--- | :--- | :--- |
| **Administrateur** | `admin` | `admin` |
| **Enseignant** | `teacher1` | `password123` |

## 📂 Structure du Projet
- `app.py` : Logique principale et routes.
- `models.py` : Schéma de la base de données.
- `seed.py` : Script pour alimenter la base de données.
- `templates/` : Fichiers HTML organisés par module.
- `static/` : Fichiers CSS et assets.

---
Développé avec ❤️ pour une gestion scolaire simplifiée.
