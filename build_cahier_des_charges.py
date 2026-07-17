from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from PIL import Image, ImageDraw, ImageFont


OUTPUT = Path("cahier_des_charges_scolarx_complet.docx")
ASSET_DIR = Path("doc_assets")
ASSET_DIR.mkdir(exist_ok=True)


def set_run_font(run, name="Calibri", size=11, bold=False, italic=False, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:ascii"), name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = RGBColor.from_string(color)


def set_paragraph_format(paragraph, before=0, after=6, line=1.1, align=None, keep_with_next=False):
    fmt = paragraph.paragraph_format
    fmt.space_before = Pt(before)
    fmt.space_after = Pt(after)
    fmt.line_spacing = line
    fmt.keep_with_next = keep_with_next
    if align is not None:
        paragraph.alignment = align


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for edge, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_geometry(table, widths):
    table.autofit = False
    table.allow_autofit = False
    table.alignment = WD_ALIGN_PARAGRAPH.LEFT

    total = sum(widths)
    tbl_pr = table._tbl.tblPr

    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.insert(0, tbl_w)
    tbl_w.set(qn("w:w"), str(total))
    tbl_w.set(qn("w:type"), "dxa")

    tbl_ind = OxmlElement("w:tblInd")
    tbl_ind.set(qn("w:w"), "120")
    tbl_ind.set(qn("w:type"), "dxa")
    existing_ind = tbl_pr.find(qn("w:tblInd"))
    if existing_ind is not None:
        tbl_pr.remove(existing_ind)
    tbl_pr.append(tbl_ind)

    tbl_grid = table._tbl.tblGrid
    for child in list(tbl_grid):
        tbl_grid.remove(child)
    for width in widths:
        grid_col = OxmlElement("w:gridCol")
        grid_col.set(qn("w:w"), str(width))
        tbl_grid.append(grid_col)

    for row in table.rows:
        for i, cell in enumerate(row.cells):
            cell.width = Inches(widths[i] / 1440)
            tc_pr = cell._tc.get_or_add_tcPr()
            tcw = tc_pr.find(qn("w:tcW"))
            if tcw is None:
                tcw = OxmlElement("w:tcW")
                tc_pr.insert(0, tcw)
            tcw.set(qn("w:w"), str(widths[i]))
            tcw.set(qn("w:type"), "dxa")
            set_cell_margins(cell)


def style_table(table, header_fill=None):
    for i, row in enumerate(table.rows):
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.0
                for r in p.runs:
                    set_run_font(r, size=10.5, color="000000")
            cell.vertical_alignment = 1
            if i == 0 and header_fill:
                set_cell_shading(cell, header_fill)
                for p in cell.paragraphs:
                    for r in p.runs:
                        set_run_font(r, size=10.5, bold=True, color="000000")


def add_heading(doc, text, level=1):
    p = doc.add_paragraph(style=f"Heading {level}")
    run = p.add_run(text)
    if level == 1:
        set_run_font(run, size=16, bold=True, color="2E74B5")
        set_paragraph_format(p, before=16, after=8, line=1.1, keep_with_next=True)
    elif level == 2:
        set_run_font(run, size=13, bold=True, color="2E74B5")
        set_paragraph_format(p, before=12, after=6, line=1.1, keep_with_next=True)
    else:
        set_run_font(run, size=12, bold=True, color="1F4D78")
        set_paragraph_format(p, before=8, after=4, line=1.1, keep_with_next=True)


def add_body(doc, text):
    p = doc.add_paragraph()
    set_paragraph_format(p, before=0, after=6, line=1.1)
    run = p.add_run(text)
    set_run_font(run)


def add_metadata_table(doc):
    table = doc.add_table(rows=5, cols=2)
    set_table_geometry(table, [1800, 7560])
    labels = ["Projet", "Document", "Version", "Date", "Référence"]
    values = [
        "ScolarX - système de gestion scolaire",
        "Cahier des charges fonctionnel et technique",
        "1.0",
        date.today().strftime("%d/%m/%Y"),
        "Analyse du dépôt Flask fourni",
    ]

    for row, label, value in zip(table.rows, labels, values):
        row.cells[0].text = label
        row.cells[1].text = value
        set_cell_shading(row.cells[0], "F2F4F7")
        for idx, cell in enumerate(row.cells):
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.0
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                for r in p.runs:
                    set_run_font(r, size=10.5, bold=(idx == 0))


def add_requirements_table(doc):
    table = doc.add_table(rows=1, cols=4)
    set_table_geometry(table, [1800, 3120, 1680, 2760])
    for cell, text in zip(table.rows[0].cells, ["Module", "Exigence principale", "Priorité", "Critère d'acceptation"]):
        cell.text = text
    style_table(table, header_fill="F2F4F7")

    items = [
        ("Authentification", "Connexion distincte pour administrateur et enseignant avec redirection selon le rôle.", "Haute", "Un compte valide ouvre le bon espace sans erreur."),
        ("Étudiants", "Créer, consulter, modifier, rechercher et supprimer les fiches élèves.", "Haute", "La gestion des fiches élèves fonctionne depuis l'interface administrateur."),
        ("Classes", "Gérer les classes, les capacités et l'enseignant principal.", "Haute", "Une classe peut être créée et modifiée sans casser les liens avec les élèves."),
        ("Enseignants", "Créer et maintenir les comptes enseignants et leurs affectations.", "Haute", "Un enseignant peut être lié à des classes et à des matières."),
        ("Matières", "Assigner les matières aux enseignants responsables.", "Moyenne", "La liste des matières reflète les affectations en base."),
        ("Présences", "Saisie quotidienne des statuts Présent, Absent et En retard par classe.", "Haute", "Les présences sont enregistrées par date et consultables ensuite."),
        ("Notes", "Saisie des notes par examen avec calcul des moyennes et historique.", "Haute", "Les notes sont persistées et réutilisées dans les rapports."),
        ("Rapports", "Bulletin élève, résumé de classe et vue administrative des absences.", "Moyenne", "Les rapports affichent correctement les données agrégées."),
    ]

    for item in items:
        cells = table.add_row().cells
        for i, value in enumerate(item):
            cells[i].text = value
        style_table(table, header_fill="F2F4F7")


def add_nonfunctional_table(doc):
    table = doc.add_table(rows=1, cols=3)
    set_table_geometry(table, [2400, 3120, 3840])
    for cell, text in zip(table.rows[0].cells, ["Domaine", "Exigence", "Niveau cible"]):
        cell.text = text
    style_table(table, header_fill="E8EEF5")

    rows = [
        ("Sécurité", "Les mots de passe ne doivent pas rester en clair en production et les accès doivent être contrôlés par rôle.", "Obligatoire"),
        ("Fiabilité", "Les suppressions doivent protéger les données dépendantes et éviter les contraintes de clé étrangère.", "Obligatoire"),
        ("Ergonomie", "L'interface doit rester claire sur ordinateur et sur mobile, avec une navigation simple pour administrateur et enseignants.", "Important"),
        ("Maintenabilité", "Le code doit rester modulaire avec modèles, routes et vues séparés.", "Important"),
        ("Traçabilité", "Les dates de présence, de saisie des notes et de création des élèves doivent être conservées.", "Important"),
    ]

    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = value
        style_table(table, header_fill="E8EEF5")


def add_actor_usecase_table(doc):
    table = doc.add_table(rows=1, cols=4)
    set_table_geometry(table, [1500, 2400, 3000, 2460])
    for cell, text in zip(
        table.rows[0].cells,
        ["Acteur", "Objectif principal", "Cas d'utilisation", "Relations"],
    ):
        cell.text = text
    style_table(table, header_fill="F2F4F7")

    rows = [
        ("Administrateur", "Superviser l'ensemble du système", "Gérer les élèves, enseignants, classes, matières et absences", "Inclut la consultation des tableaux de bord; peut s'étendre vers la modification des fiches"),
        ("Enseignant", "Piloter sa classe et ses évaluations", "Faire l'appel, saisir les notes, consulter les rapports", "Inclut la sélection de classe et de matière; peut s'étendre vers l'édition d'une présence ou d'une note"),
    ]

    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = value
        style_table(table, header_fill="F2F4F7")


def add_usecase_details(doc):
    add_heading(doc, "4.1 Cas d'utilisation détaillés", 2)
    add_body(doc, "UC1 - Se connecter: l'utilisateur saisit ses identifiants et accède à son espace selon son rôle.")
    add_body(doc, "UC2 - Gérer les élèves: l'administrateur ajoute, consulte, modifie et supprime les fiches élèves.")
    add_body(doc, "UC3 - Faire l'appel: l'enseignant choisit une classe et une date, puis enregistre les statuts de présence.")
    add_body(doc, "UC4 - Saisir les notes: l'enseignant choisit une classe, une matière et un examen, puis enregistre les notes.")
    add_body(doc, "UC5 - Produire un rapport: l'administrateur ou l'enseignant consulte un bulletin individuel ou un résumé de classe.")

    add_heading(doc, "4.2 Relations include et extend", 2)
    add_body(doc, "Relation include: \"Se connecter\" inclut systématiquement la vérification d'identité et la redirection vers l'espace adéquat.")
    add_body(doc, "Relation include: \"Faire l'appel\" inclut la sélection de la classe et de la date avant la saisie des présences.")
    add_body(doc, "Relation include: \"Saisir les notes\" inclut la sélection de la classe, de la matière et de l'examen.")
    add_body(doc, "Relation extend: \"Modifier une présence\" étend \"Faire l'appel\" lorsqu'une correction est nécessaire après enregistrement.")
    add_body(doc, "Relation extend: \"Modifier une note\" étend \"Saisir les notes\" lorsqu'un correctif doit être appliqué à une valeur déjà enregistrée.")


def add_mcd_table(doc):
    table = doc.add_table(rows=1, cols=4)
    set_table_geometry(table, [1680, 2520, 2520, 2640])
    for cell, text in zip(
        table.rows[0].cells,
        ["Entité", "Attributs clés", "Rôle", "Relations principales"],
    ):
        cell.text = text
    style_table(table, header_fill="E8EEF5")

    rows = [
        ("Administrateur", "id, username, password, role", "Gestion globale du système", "Se connecte au tableau de bord"),
        ("Enseignant", "id, full_name, email, phone, username, password, role", "Gestion pédagogique", "Assigne classes et matières; crée présences et notes"),
        ("Classe", "id, name, capacity, teacher_id", "Regroupe les élèves", "Contient plusieurs élèves; liée à un enseignant principal"),
        ("Matière", "id, name, teacher_id", "Discipline enseignée", "Attribuée à un enseignant; utilisée par les notes"),
        ("Élève", "id, student_number, first_name, last_name, birth_date, gender, parent_phone, address, class_id", "Dossier élève", "Appartient à une classe; possède présences et notes"),
        ("Présence", "id, student_id, class_id, teacher_id, date, status", "Suivi d'assiduité", "Relie un élève, une classe et un enseignant"),
        ("Note", "id, student_id, subject_id, exam_name, value, date_recorded", "Évaluation", "Relie un élève et une matière"),
    ]

    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = value
        style_table(table, header_fill="E8EEF5")


def add_mld_table(doc):
    table = doc.add_table(rows=1, cols=2)
    set_table_geometry(table, [2880, 6480])
    for cell, text in zip(table.rows[0].cells, ["Table relationnelle", "Clés et contraintes principales"]):
        cell.text = text
    style_table(table, header_fill="F2F4F7")

    rows = [
        ("admin", "id PK, username unique, password, role"),
        ("teacher", "id PK, full_name, email unique, phone, username unique, password, role"),
        ("class", "id PK, name, capacity, teacher_id FK -> teacher.id"),
        ("subject", "id PK, name, teacher_id FK -> teacher.id"),
        ("student", "id PK, student_number unique, first_name, last_name, birth_date, gender, parent_phone, address, class_id FK -> class.id, created_at"),
        ("attendance", "id PK, student_id FK -> student.id, class_id FK -> class.id, teacher_id FK -> teacher.id, date, status"),
        ("grade", "id PK, student_id FK -> student.id, subject_id FK -> subject.id, exam_name, value, date_recorded"),
    ]

    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = value
        style_table(table, header_fill="F2F4F7")


def get_font(size=18, bold=False):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibri.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def draw_centered_text(draw, box, text, font, fill, line_gap=8):
    x0, y0, x1, y1 = box
    lines = text.split("\n")
    bbox_list = [draw.textbbox((0, 0), line, font=font) for line in lines]
    heights = [b[3] - b[1] for b in bbox_list]
    widths = [b[2] - b[0] for b in bbox_list]
    total_h = sum(heights) + line_gap * (len(lines) - 1)
    y = y0 + (y1 - y0 - total_h) // 2
    for line, w, h in zip(lines, widths, heights):
        x = x0 + (x1 - x0 - w) // 2
        draw.text((x, y), line, font=font, fill=fill)
        y += h + line_gap


def draw_box(draw, box, fill, outline, radius=16, width=3):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def create_use_case_diagram(path):
    img = Image.new("RGB", (1600, 1000), "white")
    draw = ImageDraw.Draw(img)

    # Title
    draw_centered_text(draw, (120, 30, 1480, 120), "Diagramme de cas d'utilisation", get_font(34, True), "#1f4d78")

    actor_font = get_font(24, True)
    case_font = get_font(20, True)
    small_font = get_font(16, False)

    # Actors
    draw_box(draw, (90, 220, 360, 380), "#f2f4f7", "#2e74b5")
    draw_centered_text(draw, (90, 220, 360, 380), "Administrateur", actor_font, "#000000")
    draw_box(draw, (90, 560, 360, 720), "#f2f4f7", "#2e74b5")
    draw_centered_text(draw, (90, 560, 360, 720), "Enseignant", actor_font, "#000000")

    # Use cases
    cases = [
        ((520, 180, 1080, 300), "Se connecter"),
        ((520, 340, 1080, 460), "Gérer les élèves"),
        ((520, 500, 1080, 620), "Faire l'appel"),
        ((520, 660, 1080, 780), "Saisir les notes"),
        ((1140, 340, 1490, 460), "Produire un rapport"),
    ]
    for box, label in cases:
        draw_box(draw, box, "#e8eef5", "#1f4d78", radius=28, width=3)
        draw_centered_text(draw, box, label, case_font, "#000000")

    # Relations
    def line(p1, p2):
        draw.line([p1, p2], fill="#666666", width=3)

    # Admin links
    line((360, 300), (520, 240))
    line((360, 300), (520, 400))
    line((360, 300), (520, 720))
    line((360, 300), (1140, 400))

    # Teacher links
    line((360, 640), (520, 240))
    line((360, 640), (520, 560))
    line((360, 640), (520, 720))
    line((360, 640), (1140, 400))

    # Include/extend callouts
    draw_box(draw, (1140, 560, 1490, 680), "#f8fafc", "#7a5a00", radius=22, width=2)
    draw_centered_text(draw, (1140, 560, 1490, 680), "include\nSélection de classe", small_font, "#000000", line_gap=4)
    draw_box(draw, (1140, 710, 1490, 830), "#f8fafc", "#9b1c1c", radius=22, width=2)
    draw_centered_text(draw, (1140, 710, 1490, 830), "extend\nCorrection", small_font, "#000000", line_gap=4)

    img.save(path)


def create_er_diagram(path):
    img = Image.new("RGB", (1800, 1100), "white")
    draw = ImageDraw.Draw(img)
    draw_centered_text(draw, (120, 20, 1680, 110), "Modèle conceptuel de données", get_font(34, True), "#1f4d78")

    entity_font = get_font(18, True)
    attr_font = get_font(15, False)

    boxes = {
        "Classe": ((80, 220, 350, 360), ["id", "name", "capacity", "teacher_id"]),
        "Enseignant": ((760, 160, 1060, 320), ["id", "full_name", "email", "username"]),
        "Matière": ((1420, 220, 1710, 360), ["id", "name", "teacher_id"]),
        "Élève": ((90, 620, 390, 800), ["id", "student_number", "first_name", "last_name", "class_id"]),
        "Présence": ((760, 620, 1080, 800), ["id", "student_id", "class_id", "teacher_id", "date", "status"]),
        "Note": ((1400, 620, 1710, 800), ["id", "student_id", "subject_id", "exam_name", "value"]),
    }

    for title, (box, attrs) in boxes.items():
        draw_box(draw, box, "#f2f4f7", "#2e74b5", radius=18, width=3)
        x0, y0, x1, y1 = box
        draw.line((x0, y0 + 40, x1, y0 + 40), fill="#2e74b5", width=2)
        draw.text((x0 + 16, y0 + 8), title, font=entity_font, fill="#000000")
        y = y0 + 52
        for attr in attrs:
            draw.text((x0 + 16, y), f"- {attr}", font=attr_font, fill="#222222")
            y += 24

    def connect(a, b, label):
        ax, ay, ax1, ay1 = boxes[a][0]
        bx, by, bx1, by1 = boxes[b][0]
        p1 = ((ax + ax1) // 2, ay1)
        p2 = ((bx + bx1) // 2, by)
        draw.line([p1, p2], fill="#555555", width=3)
        mx = (p1[0] + p2[0]) // 2
        my = (p1[1] + p2[1]) // 2
        draw.rounded_rectangle((mx - 42, my - 16, mx + 42, my + 16), radius=10, fill="white", outline="#999999")
        draw_centered_text(draw, (mx - 42, my - 16, mx + 42, my + 16), label, get_font(14, True), "#1f4d78", line_gap=2)

    connect("Classe", "Élève", "1,N")
    connect("Classe", "Enseignant", "1,1")
    connect("Enseignant", "Matière", "1,N")
    connect("Élève", "Présence", "1,N")
    connect("Élève", "Note", "1,N")
    connect("Matière", "Note", "1,N")

    img.save(path)


def add_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.text = "ScolarX - Cahier des charges"
    for r in p.runs:
        set_run_font(r, size=9, color="666666")


def add_table_of_contents(doc):
    add_heading(doc, "Sommaire", 1)
    entries = [
        "1. Contexte et objectif",
        "2. Périmètre du projet",
        "3. Parties prenantes et rôles",
        "4. Exigences fonctionnelles",
        "5. Analyse fonctionnelle et modélisation",
        "6. Règles de gestion",
        "7. Exigences non fonctionnelles",
        "8. Données et modèle fonctionnel",
        "9. Exigences techniques",
        "10. Sécurité et conformité",
        "11. Livrables attendus",
        "12. Critères d'acceptation",
        "13. Hypothèses et limites",
    ]
    for entry in entries:
        p = doc.add_paragraph()
        set_paragraph_format(p, before=0, after=2, line=1.05)
        run = p.add_run(entry)
        set_run_font(run, size=11)


def build_doc():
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

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.line_spacing = 1.1

    for name, size, color in [("Heading 1", 16, "2E74B5"), ("Heading 2", 13, "2E74B5"), ("Heading 3", 12, "1F4D78")]:
        style = styles[name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)

    add_footer(section)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    title.paragraph_format.space_before = Pt(0)
    title.paragraph_format.space_after = Pt(3)
    run = title.add_run("Cahier des charges - ScolarX")
    set_run_font(run, size=24, bold=True, color="000000")

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.LEFT
    set_paragraph_format(subtitle, before=0, after=10, line=1.0)
    sub_run = subtitle.add_run("Système de gestion scolaire pour administrateurs et enseignants")
    set_run_font(sub_run, size=11.5, italic=True, color="555555")

    add_metadata_table(doc)
    doc.add_paragraph("")
    add_table_of_contents(doc)
    doc.add_page_break()

    add_heading(doc, "1. Contexte et objectif", 1)
    add_body(doc, "ScolarX est une application web Flask dédiée à la gestion d'un établissement scolaire. Le projet couvre deux profils d'utilisation principaux: l'administrateur et l'enseignant.")
    add_body(doc, "L'objectif du présent cahier des charges est de cadrer les besoins fonctionnels, techniques et organisationnels du système afin de sécuriser les développements futurs, la maintenance et les évolutions.")

    add_heading(doc, "2. Périmètre du projet", 1)
    add_body(doc, "Le périmètre comprend la gestion des élèves, des enseignants, des classes, des matières, des présences, des notes et des rapports de suivi.")
    add_body(doc, "Le projet ne couvre pas encore les paiements, la messagerie interne, l'envoi automatique de notifications, ni la gestion multi-établissements.")

    add_heading(doc, "3. Parties prenantes et rôles", 1)
    add_body(doc, "Administrateur: crée les comptes, organise les classes et les matières, consulte les tableaux de bord et contrôle les absences.")
    add_body(doc, "Enseignant: saisit les présences, renseigne les notes, consulte ses classes, produit des rapports individuels et de groupe.")

    add_heading(doc, "4. Exigences fonctionnelles", 1)
    add_requirements_table(doc)

    add_heading(doc, "5. Analyse fonctionnelle et modélisation", 1)
    add_heading(doc, "5.1 Acteurs et cas d'utilisation", 2)
    add_actor_usecase_table(doc)
    add_usecase_details(doc)

    add_heading(doc, "5.2 Modèle conceptuel de données", 2)
    add_body(doc, "Le MCD présente les entités métier du système et les liens fonctionnels entre les acteurs, les classes, les élèves, les matières, les présences et les notes.")
    add_mcd_table(doc)

    add_heading(doc, "5.3 Modèle logique de données", 2)
    add_body(doc, "Le MLD traduit le MCD en tables relationnelles avec leurs clés primaires, clés étrangères et contraintes d'unicité.")
    add_mld_table(doc)
    add_body(doc, "Synthèse des cardinalités: une classe regroupe plusieurs élèves, un enseignant peut gérer plusieurs classes et plusieurs matières, un élève peut posséder plusieurs présences et plusieurs notes.")
    add_heading(doc, "5.4 Schémas visuels", 2)
    use_case_png = ASSET_DIR / "diagramme_cas_utilisation.png"
    mcd_png = ASSET_DIR / "mcd_scolarx.png"
    create_use_case_diagram(use_case_png)
    create_er_diagram(mcd_png)
    p = doc.add_paragraph()
    set_paragraph_format(p, before=6, after=6, line=1.0)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(use_case_png), width=Inches(6.5))
    cap = doc.add_paragraph("Figure 1 - Diagramme simplifié de cas d'utilisation")
    set_paragraph_format(cap, before=2, after=8, line=1.0)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in cap.runs:
        set_run_font(run, size=9, italic=True, color="555555")
    p2 = doc.add_paragraph()
    set_paragraph_format(p2, before=6, after=6, line=1.0)
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.add_run().add_picture(str(mcd_png), width=Inches(6.5))
    cap2 = doc.add_paragraph("Figure 2 - Modèle conceptuel de données simplifié")
    set_paragraph_format(cap2, before=2, after=8, line=1.0)
    cap2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in cap2.runs:
        set_run_font(run, size=9, italic=True, color="555555")

    add_heading(doc, "6. Règles de gestion", 1)
    add_body(doc, "Chaque élève possède un numéro unique généré automatiquement au format S001, S002, etc.")
    add_body(doc, "Une classe peut être associée à un enseignant principal. La suppression d'une classe contenant des élèves doit être bloquée.")
    add_body(doc, "Une matière est rattachée à un enseignant responsable. La suppression d'une matière utilisée par des notes doit être bloquée.")
    add_body(doc, "Les présences sont enregistrées par classe et par date, avec les statuts Présent, Absent et En retard.")
    add_body(doc, "Les notes sont enregistrées par élève, matière et examen, puis exploitées pour les rapports.")

    add_heading(doc, "7. Exigences non fonctionnelles", 1)
    add_nonfunctional_table(doc)

    add_heading(doc, "8. Données et modèle fonctionnel", 1)
    add_body(doc, "Les entités principales du système sont: administrateur, enseignant, classe, matière, élève, présence et note.")
    add_body(doc, "Les relations clés sont les suivantes: une classe contient plusieurs élèves, un enseignant peut être lié à plusieurs matières et à plusieurs classes, un élève possède plusieurs présences et plusieurs notes.")

    add_heading(doc, "9. Exigences techniques", 1)
    add_body(doc, "Partie serveur: Python, Flask, Flask-SQLAlchemy et Flask-Login.")
    add_body(doc, "Base de données: SQLite dans l'état actuel du projet.")
    add_body(doc, "Partie interface: HTML Jinja2, CSS natif et Font Awesome.")
    add_body(doc, "Le code doit rester organisé autour de trois couches lisibles: modèles, routes et gabarits.")

    add_heading(doc, "10. Sécurité et conformité", 1)
    add_body(doc, "Les mots de passe sont actuellement stockés en clair dans le dépôt analysé. Cette approche doit être remplacée par un hachage robuste avant toute mise en production.")
    add_body(doc, "Chaque route sensible doit vérifier le rôle de l'utilisateur avant d'autoriser l'accès ou la modification.")
    add_body(doc, "Les pages de consultation des présences et des notes doivent empêcher un enseignant d'accéder aux données hors de son périmètre.")

    add_heading(doc, "11. Livrables attendus", 1)
    add_body(doc, "Une application web fonctionnelle avec authentification, tableau de bord administrateur, espace enseignant, gestion des données et rapports.")
    add_body(doc, "Une base SQLite initialisable via un script d'initialisation.")
    add_body(doc, "Une documentation d'installation et d'utilisation à jour.")

    add_heading(doc, "12. Critères d'acceptation", 1)
    add_body(doc, "Le système est accepté si la connexion fonctionne pour chaque rôle, si les opérations principales de création, consultation, modification et suppression sont disponibles, si les présences et les notes sont persistées correctement, et si les rapports affichent les bons agrégats.")
    add_body(doc, "La suppression d'éléments liés à des données dépendantes doit être bloquée ou gérée de manière sûre.")
    add_body(doc, "Les pages principales doivent rester lisibles et cohérentes dans le rendu Word.")

    add_heading(doc, "13. Hypothèses et limites", 1)
    add_body(doc, "Le cahier des charges se base sur le code source actuellement présent dans le dépôt et peut évoluer si de nouvelles fonctionnalités sont ajoutées.")
    add_body(doc, "Les besoins liés aux exports PDF, à l'impression et aux futurs modules doivent être précisés dans une version ultérieure si le périmètre s'élargit.")

    return doc


def main():
    doc = build_doc()
    doc.save(OUTPUT)
    print(f"Saved {OUTPUT.resolve()}")


if __name__ == "__main__":
    main()
