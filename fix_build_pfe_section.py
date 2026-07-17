from pathlib import Path
import re


path = Path("build_pfe.py")
s = path.read_text(encoding="utf-8")

new_block = '''def add_detailed_project_section(doc):
    add_heading(doc, "Details complementaires du projet", 1)
    add_body(doc, "Cette section apporte une lecture plus fine du projet ScolarX. Elle precise les choix d'organisation, les responsabilites fonctionnelles, les contraintes rencontrees et les axes d'evolution possibles.")
    add_body(doc, "L'objectif est de transformer le document en support de reference plus complet, capable de servir a la fois de synthese de projet et de base de discussion pour les futures ameliorations.")

    add_heading(doc, "1. Analyse synthetique du besoin", 2)
    add_body(doc, "Le besoin central du projet est de disposer d'un espace unique pour gerer l'ensemble des informations scolaires. Cette centralisation permet de reduire les doublons, de simplifier la consultation des donnees et d'ameliorer la coherence globale du suivi.")
    add_body(doc, "Le systeme doit donc repondre a trois attentes prioritaires: enregistrer correctement les donnees, permettre un acces rapide aux informations utiles et presenter les resultats de maniere lisible pour l'administrateur comme pour l'enseignant.")

    add_heading(doc, "2. Architecture fonctionnelle detaillee", 2)
    add_two_col_table(doc, [
        ("Couche presentation", "Gabarits HTML Jinja2, feuilles CSS, tableaux, formulaires, cartes et menus."),
        ("Couche logique", "Routes Flask, controles d'acces, redirections, traitements des formulaires."),
        ("Couche donnees", "Modeles SQLAlchemy, relations entre tables, contraintes d'integrite."),
        ("Couche securite", "Verification des roles, protection des routes, gestion de la session utilisateur."),
    ], widths=(2600, 6760))

    add_heading(doc, "3. Acteurs et responsabilites", 2)
    add_two_col_table(doc, [
        ("Administrateur", "Gere les comptes, les classes, les matieres, les eleves et les rapports globaux."),
        ("Enseignant", "Fait l'appel, saisit les notes et consulte les donnees liees a ses classes."),
        ("Etablissement", "Beneficie d'une vision consolidee des absences, des notes et de l'organisation."),
        ("Encadrant", "Valide la coherence fonctionnelle et documentaire du livrable."),
    ], widths=(2200, 6960))

    add_heading(doc, "4. Risques et mesures de maitrise", 2)
    add_bullets(doc, [
        "Risque de saisie incoherente: limiter les entrees par des listes deroulantes et des contraintes en base.",
        "Risque de suppression accidentelle: bloquer les suppressions lorsqu'elles concernent des donnees liees.",
        "Risque de securite: remplacer les mots de passe en clair par un hachage avant mise en production.",
        "Risque de confusion fonctionnelle: separer clairement les ecrans administrateur et enseignant.",
        "Risque de maintenance: conserver une architecture modulaire et des noms explicites.",
    ])

    add_heading(doc, "5. Planning indicatif", 2)
    add_two_col_table(doc, [
        ("Semaine 1", "Prise en main du projet et analyse de l'existant."),
        ("Semaine 2", "Modelisation des donnees et clarification des cas d'utilisation."),
        ("Semaine 3", "Developpement des routes et des ecrans principaux."),
        ("Semaine 4", "Ajout des rapports, verification et documentation."),
    ], widths=(1800, 7360))

    add_heading(doc, "6. Valeur ajoutee attendue", 2)
    add_body(doc, "La valeur ajoutee du projet reside dans sa capacite a offrir un outil unifie, plus lisible qu'un ensemble de fichiers disperses. Le gain attendu porte autant sur le confort d'utilisation que sur la qualite de l'information produite.")
    add_body(doc, "En pratique, la solution doit permettre une meilleure reactivite des utilisateurs, une reduction des erreurs de saisie et une disponibilite immediate des donnees necessaires a la decision.")


def add_footer(section):
'''

pattern = r'def add_detailed_project_section\(doc\):.*?def add_footer\(section\):'
m = re.search(pattern, s, flags=re.S)
if not m:
    raise SystemExit("target block not found")
s = re.sub(pattern, new_block, s, count=1, flags=re.S)
path.write_text(s, encoding="utf-8")
