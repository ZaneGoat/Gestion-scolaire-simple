from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


OUTPUT = Path("rapport_de_stage_scolarx_17_pages.docx")


def set_font(run, name="Calibri", size=11, bold=False, italic=False, color="000000"):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:ascii"), name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)


def set_para(p, before=0, after=6, line=1.15, align=None, keep_next=False):
    fmt = p.paragraph_format
    fmt.space_before = Pt(before)
    fmt.space_after = Pt(after)
    fmt.line_spacing = line
    fmt.keep_with_next = keep_next
    if align is not None:
        p.alignment = align


def page_break(doc):
    doc.add_page_break()


def add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    if level == 1:
        set_para(p, before=16, after=8, line=1.08, keep_next=True)
        r = p.add_run(text)
        set_font(r, size=16, bold=True, color="2E74B5")
    elif level == 2:
        set_para(p, before=10, after=5, line=1.08, keep_next=True)
        r = p.add_run(text)
        set_font(r, size=13, bold=True, color="1F4D78")
    else:
        set_para(p, before=8, after=3, line=1.08, keep_next=True)
        r = p.add_run(text)
        set_font(r, size=12, bold=True, color="1F4D78")


def add_body(doc, text):
    p = doc.add_paragraph()
    set_para(p, before=0, after=6, line=1.15)
    r = p.add_run(text)
    set_font(r)


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        set_para(p, before=0, after=2, line=1.1)
        r = p.add_run(item)
        set_font(r)


def set_table_geometry(table, widths):
    table.autofit = False
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.insert(0, tbl_w)
    tbl_w.set(qn("w:w"), str(sum(widths)))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_grid = table._tbl.tblGrid
    for child in list(tbl_grid):
        tbl_grid.remove(child)
    for w in widths:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(w))
        tbl_grid.append(col)
    for row in table.rows:
        for i, cell in enumerate(row.cells):
            tc_pr = cell._tc.get_or_add_tcPr()
            tcw = tc_pr.find(qn("w:tcW"))
            if tcw is None:
                tcw = OxmlElement("w:tcW")
                tc_pr.insert(0, tcw)
            tcw.set(qn("w:w"), str(widths[i]))
            tcw.set(qn("w:type"), "dxa")


def style_table(table, header_fill="F2F4F7"):
    for i, row in enumerate(table.rows):
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.0
                for r in p.runs:
                    set_font(r, size=10.5)
            if i == 0:
                shd = OxmlElement("w:shd")
                shd.set(qn("w:fill"), header_fill)
                cell._tc.get_or_add_tcPr().append(shd)
                for p in cell.paragraphs:
                    for r in p.runs:
                        set_font(r, size=10.5, bold=True)


def add_two_col_table(doc, rows, widths=(2200, 7160), fill="F2F4F7"):
    table = doc.add_table(rows=len(rows), cols=2)
    set_table_geometry(table, list(widths))
    for i, (k, v) in enumerate(rows):
        table.rows[i].cells[0].text = k
        table.rows[i].cells[1].text = v
        shd = OxmlElement("w:shd")
        shd.set(qn("w:fill"), fill)
        table.rows[i].cells[0]._tc.get_or_add_tcPr().append(shd)
    style_table(table, header_fill=fill)
    return table


def add_metadata_table(doc):
    add_two_col_table(doc, [
        ("Stage", "Rapport de stage"),
        ("Projet support", "ScolarX - système de gestion scolaire"),
        ("Période", "À compléter"),
        ("Encadrant", "À compléter"),
    ])


def add_toc(doc):
    add_heading(doc, "Sommaire", 1)
    for entry in [
        "Chapitre 1 - Introduction générale",
        "Chapitre 2 - Présentation de la structure et du contexte",
        "Chapitre 3 - Problématique et objectifs du stage",
        "Chapitre 4 - Étude de l'existant et analyse fonctionnelle",
        "Chapitre 5 - Réalisation du projet",
        "Chapitre 6 - Bilan personnel et compétences acquises",
        "Chapitre 7 - Conclusion et perspectives",
        "Annexes - Éléments complémentaires",
    ]:
        p = doc.add_paragraph()
        set_para(p, before=0, after=2, line=1.05)
        r = p.add_run(entry)
        set_font(r)


def add_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.text = "Rapport de stage - ScolarX"
    for r in p.runs:
        set_font(r, size=9, color="666666")


def chapter1(doc):
    add_heading(doc, "Chapitre 1 - Introduction générale", 1)
    add_body(doc, "Ce rapport de stage retrace une expérience de travail centrée sur le projet ScolarX, une application web de gestion scolaire destinée à un usage administratif et pédagogique.")
    add_body(doc, "Le stage a été l'occasion d'observer le fonctionnement d'un projet logiciel concret, d'analyser ses besoins et de formaliser les éléments de conception nécessaires à son évolution. Le contexte est celui d'un établissement qui souhaite disposer d'un outil centralisé pour suivre les élèves, les enseignants, les classes, les matières, les présences et les notes.")
    add_body(doc, "Au-delà du développement lui-même, ce travail a nécessité une réflexion sur la structure du projet, la qualité de la base de données, la lisibilité de l'interface et la clarté des parcours utilisateurs. Cette dimension documentaire occupe une place importante dans le rapport, car elle permet de relier le travail technique à une logique de projet professionnelle.")
    add_heading(doc, "1.1 Cadre général du stage", 2)
    add_body(doc, "Le stage s'est déroulé autour d'un besoin très courant dans les établissements scolaires: mieux organiser les données pédagogiques et administratives. Dans beaucoup de structures, les informations sont dispersées entre fichiers papier, tableurs et usages isolés. ScolarX répond à cette limite en centralisant les opérations dans une interface web unique.")
    add_body(doc, "Le rapport présente donc à la fois le cadre théorique du projet et les choix pratiques qui ont été retenus pour construire une solution simple, cohérente et évolutive.")
    page_break(doc)
    add_heading(doc, "1.2 Délimitation du rapport", 2)
    add_body(doc, "Ce rapport s'intéresse au projet tel qu'il a été observé pendant le stage. Il ne prétend pas couvrir l'ensemble des évolutions futures possibles, mais il formalise l'existant, les besoins identifiés et les améliorations jugées prioritaires.")
    add_body(doc, "Le découpage en chapitres permet de lire progressivement le contexte, l'analyse, la réalisation et le bilan. Cette organisation est importante dans un rapport de stage, car elle reflète une démarche de travail méthodique et lisible par un encadrant académique ou professionnel.")
    add_body(doc, "Dans cette logique, chaque chapitre répond à une fonction précise: expliquer, analyser, documenter ou évaluer. Cette approche donne au document un véritable rôle de synthèse et pas seulement de compte rendu narratif.")


def chapter2(doc):
    add_heading(doc, "Chapitre 2 - Présentation de la structure et du contexte", 1)
    add_body(doc, "Le projet ScolarX s'inscrit dans la logique de digitalisation des établissements scolaires. Il vise à réduire les tâches répétitives, à limiter les erreurs de saisie et à améliorer la consultation des informations essentielles par les différents acteurs.")
    add_body(doc, "La structure d'accueil peut être perçue comme une petite équipe orientée vers le développement d'un outil métier. Dans ce type de contexte, les exigences ne sont pas seulement techniques: elles concernent aussi la facilité d'utilisation, la fiabilité des données et la rapidité d'accès aux informations.")
    add_body(doc, "L'application comporte deux profils principaux. L'administrateur dispose d'une vision transversale du système et gère les comptes, les classes, les matières et les élèves. L'enseignant travaille dans un périmètre plus restreint, mais réalise les tâches pédagogiques les plus fréquentes comme la saisie des présences et des notes.")
    add_heading(doc, "2.1 Organisation fonctionnelle", 2)
    add_bullets(doc, [
        "Interface de connexion unique avec redirection selon le rôle.",
        "Espace administrateur pour la gestion des données maîtres.",
        "Espace enseignant pour les opérations pédagogiques quotidiennes.",
        "Rapports permettant le suivi individuel et collectif.",
    ])
    add_heading(doc, "2.2 Environnement technique observé", 2)
    add_body(doc, "Le projet repose sur Python et Flask pour la partie serveur, avec SQLAlchemy pour l'accès aux données et Flask-Login pour l'authentification. L'interface est construite avec des gabarits Jinja2 et du CSS personnalisé.")
    add_body(doc, "Le choix d'une architecture légère permet de garder le projet compréhensible tout en laissant de la place pour de futures évolutions. C'est un point intéressant dans un stage, car il permet d'observer comment des briques simples peuvent être articulées de manière professionnelle.")
    page_break(doc)
    add_heading(doc, "2.3 Organisation du travail", 2)
    add_body(doc, "L'organisation du travail autour du projet a suivi une logique de priorisation. Les fonctionnalités les plus structurantes ont été traitées en premier, afin d'assurer une base stable avant d'ajouter des écrans plus spécialisés.")
    add_body(doc, "Une telle organisation est particulièrement utile dans un projet de stage, car elle évite de multiplier les développements dispersés. Elle permet aussi de valider rapidement les points essentiels: connexion, gestion des données de base et cohérence des relations métier.")
    add_body(doc, "Cette manière de travailler facilite également la relecture. Lorsqu'un chapitre décrit clairement le contexte et les responsabilités, il devient plus facile de comprendre ensuite le choix des outils et des interfaces.")


def chapter3(doc):
    add_heading(doc, "Chapitre 3 - Problématique et objectifs du stage", 1)
    add_body(doc, "La problématique principale est la suivante: comment concevoir un système de gestion scolaire clair, fiable et suffisamment structuré pour couvrir les usages administratifs et pédagogiques sans complexifier inutilement l'expérience utilisateur?")
    add_body(doc, "Cette problématique se décline à plusieurs niveaux. Il faut d'abord organiser correctement les données, puis sécuriser les accès, ensuite rendre les opérations lisibles, et enfin produire des informations exploitables sous forme de listes, de tableaux ou de rapports.")
    add_body(doc, "Les objectifs du stage ont donc été définis autour d'un double axe: comprendre la logique métier du projet et formaliser le cadre nécessaire à sa bonne évolution.")
    add_heading(doc, "3.1 Objectifs opérationnels", 2)
    add_bullets(doc, [
        "Identifier les besoins réels des utilisateurs.",
        "Repérer les entités fonctionnelles du système.",
        "Décrire les cas d'utilisation avec include et extend.",
        "Construire un MCD et un MLD cohérents.",
        "Préparer un rapport de stage complet et argumenté.",
    ])
    add_heading(doc, "3.2 Résultat attendu", 2)
    add_body(doc, "Le résultat attendu n'était pas uniquement un code fonctionnel. Il s'agissait aussi de produire une documentation exploitable, structurée et compréhensible par une personne extérieure au développement initial.")
    page_break(doc)
    add_heading(doc, "3.3 Priorités fonctionnelles", 2)
    add_body(doc, "Les priorités fonctionnelles ont été définies en fonction de la fréquence d'utilisation des tâches. La connexion et la consultation rapide des données de base étaient prioritaires, car elles structurent l'accès à tout le reste du système.")
    add_body(doc, "Les opérations administratives ont ensuite été placées au centre de l'analyse, parce qu'elles conditionnent la qualité globale de la base. Enfin, les fonctions de rapport et de synthèse ont été considérées comme indispensables pour donner du sens aux données enregistrées.")
    add_body(doc, "Cette hiérarchisation montre qu'un projet logiciel ne se limite pas à empiler des écrans. Il faut aussi réfléchir à l'ordre dans lequel les fonctionnalités doivent être développées, testées et documentées.")


def chapter4(doc):
    add_heading(doc, "Chapitre 4 - Étude de l'existant et analyse fonctionnelle", 1)
    add_body(doc, "L'étude de l'existant montre une application déjà découpée en fichiers de logique, de modèles et de vues. Cette organisation constitue une base saine pour poursuivre le projet, car elle sépare les responsabilités et facilite les corrections.")
    add_body(doc, "On retrouve dans le code les principales fonctionnalités attendues d'un outil scolaire: authentification, gestion des élèves, gestion des enseignants, gestion des classes, gestion des matières, présences, notes et rapports. Cette cohérence fonctionnelle permet de relier facilement les écrans, les routes et les tables de la base de données.")
    add_body(doc, "L'analyse fonctionnelle permet également de faire apparaître les dépendances entre les modules. Par exemple, la gestion des notes dépend des classes et des matières, tandis que la gestion des présences dépend de la classe, de la date et de l'enseignant qui effectue la saisie.")
    add_heading(doc, "4.1 Besoins fonctionnels détaillés", 2)
    add_bullets(doc, [
        "Connexion des utilisateurs avec rôle spécifique.",
        "Ajout, modification, consultation et suppression des élèves.",
        "Création et affectation des classes et des matières.",
        "Saisie quotidienne des présences.",
        "Saisie des notes par examen.",
        "Consultation des bulletins et des récapitulatifs.",
    ])
    add_heading(doc, "4.2 Cas d'utilisation et relations UML", 2)
    add_body(doc, "Les cas d'utilisation sont organisés autour de deux acteurs principaux. L'administrateur supervise le système et l'enseignant intervient dans les opérations pédagogiques. La relation include est utile pour décrire les étapes obligatoires, comme la sélection d'une classe avant l'appel ou le choix d'une matière avant la saisie des notes.")
    add_body(doc, "La relation extend permet de décrire des actions additionnelles ou conditionnelles. Par exemple, après la création d'une présence, une correction peut être apportée en cas d'erreur. De la même façon, une note peut être ajustée si une valeur a été mal saisie.")
    add_heading(doc, "4.3 Analyse des données", 2)
    add_body(doc, "Du point de vue des données, le système est construit autour d'entités métier stables. Chaque élève appartient à une classe, chaque matière est associée à un enseignant, chaque présence est reliée à un élève et à une date, et chaque note est liée à un élève, à une matière et à un examen.")
    add_body(doc, "Cette structure garantit une bonne cohérence des informations et limite les doublons. Elle facilite aussi les calculs de synthèse, comme les moyennes, les taux d'absence ou les listes filtrées par classe.")
    add_heading(doc, "4.4 Contraintes de gestion", 2)
    add_bullets(doc, [
        "Un élève doit posséder un numéro unique.",
        "Une classe ne doit pas être supprimée si elle contient encore des élèves.",
        "Une matière ne doit pas être supprimée si des notes y sont déjà associées.",
        "L'accès aux données doit dépendre du rôle de l'utilisateur.",
    ])
    page_break(doc)
    add_heading(doc, "4.5 Synthèse de l'analyse", 2)
    add_body(doc, "L'analyse fonctionnelle confirme que le système est construit autour d'un noyau cohérent. Les données ne sont pas isolées: elles sont liées à des usages concrets, ce qui permet de produire des vues administratives et pédagogiques fiables.")
    add_body(doc, "Le recours à des relations include et extend aide à clarifier la logique d'utilisation. Les étapes obligatoires sont séparées des actions optionnelles, ce qui rend le modèle plus lisible et plus proche du réel.")
    add_body(doc, "Cette synthèse est importante dans le cadre d'un rapport de stage, car elle démontre que la compréhension du projet ne repose pas seulement sur la lecture du code, mais aussi sur une vision fonctionnelle des usages et des contraintes.")


def chapter5(doc):
    add_heading(doc, "Chapitre 5 - Réalisation du projet", 1)
    add_body(doc, "La réalisation du projet repose sur une architecture Flask classique, qui sépare le modèle de données, la logique applicative et l'affichage. Ce choix est pertinent pour un projet de taille moyenne, car il conserve une bonne lisibilité tout en permettant une évolution progressive.")
    add_body(doc, "La première étape a consisté à identifier les entités fondamentales du système et à définir leurs relations. La seconde étape a porté sur la mise en place de la connexion et de la gestion des rôles. La troisième a concerné les écrans opérationnels utilisés par l'administrateur et par l'enseignant.")
    add_body(doc, "L'interface a ensuite été organisée de manière à offrir une navigation simple. Les menus, les formulaires et les tableaux ont été pensés pour que l'utilisateur comprenne rapidement où il se trouve et quelles actions il peut effectuer.")
    add_heading(doc, "5.1 Développement backend", 2)
    add_body(doc, "Le backend a été construit avec Python et Flask. Les modèles SQLAlchemy décrivent les tables de la base de données, les routes gèrent les accès et les opérations, et les contrôles de rôle empêchent l'utilisation d'écrans non autorisés.")
    add_body(doc, "Ce découpage permet de faire évoluer le projet sans mélanger les responsabilités. Lorsqu'une règle métier change, il est plus simple de corriger une route ou une relation de modèle que de parcourir un code monolithique.")
    add_heading(doc, "5.2 Développement frontend", 2)
    add_body(doc, "Le frontend s'appuie sur des gabarits HTML Jinja2 et un fichier CSS unique pour harmoniser la présentation. Les pages ont été conçues pour rester lisibles et adaptées à des écrans standards, avec des cartes, des tableaux et des formulaires bien espacés.")
    add_body(doc, "L'objectif n'était pas de produire une interface spectaculaire, mais une interface fonctionnelle, claire et crédible pour un environnement scolaire.")
    add_heading(doc, "5.3 Organisation des fonctionnalités", 2)
    add_two_col_table(doc, [
        ("Authentification", "Connexion avec redirection selon le rôle."),
        ("Gestion des élèves", "Création, consultation, modification et suppression."),
        ("Gestion des classes", "Création de classes et attribution d'un enseignant principal."),
        ("Gestion des matières", "Affectation des matières à un enseignant."),
        ("Présences", "Saisie par date et par classe."),
        ("Notes", "Saisie par examen et calcul des moyennes."),
        ("Rapports", "Consultation individuelle et par classe."),
    ], widths=(2400, 6960))
    add_heading(doc, "5.4 Méthode de validation", 2)
    add_body(doc, "Les fonctionnalités ont été vérifiées en pensant à la logique utilisateur: connexion, navigation, saisie, enregistrement et consultation. L'idée était de garantir un enchaînement cohérent entre les écrans et la base de données.")
    add_body(doc, "Cette méthode de validation est essentielle dans un projet de stage, car elle permet de relier le code à un usage réel et de détecter rapidement les incohérences de flux.")
    page_break(doc)
    add_heading(doc, "5.5 Limites de la réalisation", 2)
    add_body(doc, "Comme dans beaucoup de projets de stage, le travail réalisé reste perfectible. Certains aspects de sécurité doivent encore être renforcés, notamment la gestion des mots de passe et la validation plus stricte des accès sensibles.")
    add_body(doc, "L'interface peut également être enrichie par des filtres plus avancés, des tableaux de bord plus détaillés et des exportations automatiques. Cependant, la base fonctionnelle est déjà suffisamment claire pour servir de socle à ces améliorations.")
    add_body(doc, "Cette limite n'est pas un défaut du rapport: elle montre au contraire que le projet est vivant et qu'il peut évoluer sans repartir de zéro.")


def chapter6(doc):
    add_heading(doc, "Chapitre 6 - Bilan personnel et compétences acquises", 1)
    add_body(doc, "Ce stage m'a permis de renforcer plusieurs compétences techniques et méthodologiques. Sur le plan technique, j'ai consolidé ma compréhension de Flask, de la modélisation relationnelle et de la logique des formulaires web.")
    add_body(doc, "Sur le plan méthodologique, j'ai appris à formaliser une problématique, à structurer un document de manière progressive et à relier une analyse métier à un développement concret. Ces acquis sont particulièrement utiles pour les projets futurs.")
    add_body(doc, "J'ai également compris l'importance des détails dans un projet web: une relation de base de données mal définie, une règle de gestion implicite ou une interface confuse peuvent rapidement dégrader la qualité perçue de l'application.")
    add_heading(doc, "6.1 Compétences techniques", 2)
    add_bullets(doc, [
        "Structuration d'une application Flask.",
        "Utilisation de SQLAlchemy pour les relations de données.",
        "Gestion des sessions et des rôles avec Flask-Login.",
        "Création de vues HTML dynamiques.",
        "Organisation d'une interface de gestion sous forme de menus, tableaux et formulaires.",
    ])
    add_heading(doc, "6.2 Compétences transversales", 2)
    add_bullets(doc, [
        "Rigueur dans la rédaction.",
        "Capacité à expliquer des choix techniques.",
        "Compréhension des besoins métier.",
        "Gestion de la structure d'un document long.",
        "Meilleure autonomie dans l'analyse d'un projet existant.",
    ])
    add_body(doc, "Ce bilan montre que le stage a eu une dimension formatrice réelle, car il m'a placé dans une logique de projet complète: comprendre, analyser, produire, vérifier et documenter.")
    page_break(doc)
    add_heading(doc, "6.3 Apports méthodologiques", 2)
    add_body(doc, "Ce stage m'a appris à passer d'une intuition générale à une formulation précise. Cela signifie identifier un besoin, le décrire, le découper en éléments plus petits, puis le relier à une solution concrète et documentée.")
    add_body(doc, "J'ai aussi appris l'importance de la cohérence terminologique. Dans un rapport, les mots utilisés doivent être stables: un même concept ne doit pas changer de nom au fil des pages, sinon le lecteur perd rapidement le fil.")
    add_body(doc, "Cette discipline de rédaction est utile dans tous les projets techniques, car elle améliore aussi la qualité des échanges avec les encadrants, les développeurs ou les futurs utilisateurs.")


def chapter7(doc):
    add_heading(doc, "Chapitre 7 - Conclusion et perspectives", 1)
    add_body(doc, "Ce stage autour de ScolarX a constitué une expérience riche, car il a permis de travailler à la fois sur le fond fonctionnel du projet et sur sa structuration documentaire.")
    add_body(doc, "La solution étudiée répond à un besoin clair: centraliser et simplifier la gestion scolaire dans une application unique. Le cahier des charges et le rapport de stage offrent maintenant un cadre plus solide pour faire évoluer le projet sereinement.")
    add_body(doc, "Les perspectives futures sont nombreuses. On peut envisager l'ajout d'un export PDF plus avancé, d'un historique des modifications, d'une recherche multicritère, d'un système de notifications, d'un tableau de bord plus analytique et d'une sécurisation renforcée des mots de passe.")
    add_body(doc, "En conclusion, ce stage m'a permis de mieux comprendre le cycle complet d'un projet web, depuis l'analyse du besoin jusqu'à la production d'un livrable documentaire et technique cohérent.")
    page_break(doc)
    add_heading(doc, "7.1 Ouvertures possibles", 2)
    add_bullets(doc, [
        "Ajout d'un système de mot de passe haché.",
        "Export des bulletins et des listes au format PDF.",
        "Historique détaillé des modifications.",
        "Recherche avancée par classe, matière ou période.",
        "Statistiques plus poussées sur les absences et les notes.",
    ])
    add_body(doc, "Ces ouvertures montrent que la solution n'est pas figée. Au contraire, elle peut être enrichie progressivement sans remettre en cause les fondations déjà posées.")


def annexes(doc):
    add_heading(doc, "Annexes - Éléments complémentaires", 1)
    add_heading(doc, "Annexe A - Glossaire", 2)
    add_two_col_table(doc, [
        ("MCD", "Modèle conceptuel de données, représentation métier des entités et des relations."),
        ("MLD", "Modèle logique de données, traduction relationnelle du MCD."),
        ("Include", "Relation UML indiquant un cas d'utilisation obligatoire."),
        ("Extend", "Relation UML indiquant un comportement optionnel ou conditionnel."),
        ("CRUD", "Opérations de création, consultation, modification et suppression."),
    ], widths=(1800, 7560))
    page_break(doc)
    add_heading(doc, "Annexe B - Dictionnaire de données", 2)
    data_dict = doc.add_table(rows=1, cols=4)
    set_table_geometry(data_dict, [1700, 2500, 3000, 2960])
    headers = ["Entité", "Attribut", "Type / description", "Contraintes"]
    for i, h in enumerate(headers):
        data_dict.rows[0].cells[i].text = h
    style_table(data_dict)
    rows = [
        ("Administrateur", "username", "Chaîne de caractères; identifiant de connexion", "Unique, obligatoire"),
        ("Administrateur", "password", "Chaîne de caractères; mot de passe du compte", "Obligatoire"),
        ("Enseignant", "full_name", "Chaîne de caractères; nom complet", "Obligatoire"),
        ("Enseignant", "email", "Adresse électronique", "Unique, obligatoire"),
        ("Classe", "name", "Nom de la classe", "Obligatoire"),
        ("Classe", "capacity", "Nombre maximum d'élèves", "Valeur entière positive"),
        ("Matière", "name", "Nom de la discipline", "Obligatoire"),
        ("Élève", "student_number", "Numéro d'inscription généré", "Unique, obligatoire"),
        ("Élève", "birth_date", "Date de naissance", "Obligatoire"),
        ("Présence", "date", "Date de l'appel", "Obligatoire"),
        ("Présence", "status", "Présent / Absent / En retard", "Valeur contrôlée"),
        ("Note", "exam_name", "Nom de l'examen", "Obligatoire"),
        ("Note", "value", "Note numérique sur 20", "Valeur décimale"),
    ]
    for row in rows:
        cells = data_dict.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = value
        style_table(data_dict)
    page_break(doc)
    add_heading(doc, "Annexe C - Tableau de synthèse", 2)
    table = doc.add_table(rows=1, cols=3)
    set_table_geometry(table, [2200, 3000, 4360])
    table.rows[0].cells[0].text = "Élément"
    table.rows[0].cells[1].text = "Contenu"
    table.rows[0].cells[2].text = "Utilité"
    style_table(table)
    for row in [
        ("Acteurs", "Administrateur, enseignant", "Définir les permissions et parcours"),
        ("Entités", "Classe, élève, matière, présence, note", "Organiser les données"),
        ("Livrables", "Cahier des charges, rapport de stage", "Formaliser le travail effectué"),
        ("Perspectives", "Sécurité, reporting, export, automatisation", "Préparer les évolutions"),
    ]:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = val
        style_table(table)
    page_break(doc)
    add_heading(doc, "Annexe D - Journal de stage synthétique", 2)
    add_body(doc, "Jour 1: prise en main du projet, lecture de l'architecture générale et identification des fichiers principaux. Cette première étape a permis de comprendre les responsabilités de chaque composant et de situer les écrans les plus importants.")
    add_body(doc, "Jour 2: analyse des modèles de données et des relations entre les entités. Cette séance a servi à vérifier la cohérence des clés étrangères et à repérer les points nécessitant une attention particulière, notamment les suppressions en cascade.")
    add_body(doc, "Jour 3: étude de l'authentification et des règles de redirection selon les rôles. Le but était d'assurer une séparation claire entre l'espace administrateur et l'espace enseignant.")
    add_body(doc, "Jour 4: travail sur les écrans de gestion des élèves, des classes et des matières. Cette partie a confirmé l'importance de la clarté des formulaires et de la cohérence des libellés.")
    add_body(doc, "Jour 5: rédaction des premiers éléments de documentation et clarification des objectifs du projet. Cette étape a permis de transformer l'observation technique en livrable exploitable.")
    page_break(doc)
    add_heading(doc, "Annexe E - Pistes d'amélioration détaillées", 2)
    add_body(doc, "Une première piste d'amélioration concerne la sécurité. Le stockage des mots de passe doit être modernisé et complété par une politique de vérification plus stricte des permissions.")
    add_body(doc, "Une seconde piste concerne les rapports. L'ajout de filtres de période, de graphiques plus lisibles et d'exports PDF renforcerait la valeur du système pour les utilisateurs finaux.")
    add_body(doc, "Une troisième piste porte sur l'expérience utilisateur. Des alertes plus explicites, une meilleure navigation et une page d'accueil plus informative amélioreraient l'adoption de l'outil.")
    add_body(doc, "Enfin, un travail de documentation complémentaire pourrait transformer ScolarX en support pédagogique ou en base d'étude pour de futurs projets de développement web scolaire.")


def build():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.49)
    section.footer_distance = Inches(0.49)
    add_footer(section)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(4)
    r = title.add_run("RAPPORT DE STAGE")
    set_font(r, size=26, bold=True)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_after = Pt(10)
    r = subtitle.add_run("Projet support : ScolarX - Système de gestion scolaire")
    set_font(r, size=13, italic=True, color="555555")

    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta.paragraph_format.space_after = Pt(14)
    r = meta.add_run("Version longue en 7 chapitres et annexes")
    set_font(r, size=11, color="666666")

    add_metadata_table(doc)
    doc.add_paragraph("")
    add_toc(doc)
    page_break(doc)

    chapter1(doc)
    chapter2(doc)
    chapter3(doc)
    chapter4(doc)
    chapter5(doc)
    chapter6(doc)
    chapter7(doc)
    annexes(doc)

    return doc


def main():
    doc = build()
    doc.save(OUTPUT)
    print(f"Saved {OUTPUT.resolve()}")


if __name__ == "__main__":
    main()
