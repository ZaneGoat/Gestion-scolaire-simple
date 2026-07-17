from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.text.paragraph import Paragraph
from docx.table import Table

import build_cahier_des_charges as cdc
import build_rapport_stage as rs


OUTPUT = Path("pfe_scolarx_complet.docx")
TMP_ASSET_DIR = Path("pfe_assets")
TMP_ASSET_DIR.mkdir(exist_ok=True)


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


def add_heading(doc, text, level=1, align=None):
    p = doc.add_paragraph()
    if level == 1:
        set_para(p, before=16, after=8, line=1.08, keep_next=True, align=align)
        r = p.add_run(text)
        set_font(r, size=18, bold=True, color="2E74B5")
    elif level == 2:
        set_para(p, before=10, after=5, line=1.08, keep_next=True, align=align)
        r = p.add_run(text)
        set_font(r, size=14, bold=True, color="1F4D78")
    else:
        set_para(p, before=8, after=3, line=1.08, keep_next=True, align=align)
        r = p.add_run(text)
        set_font(r, size=12, bold=True, color="1F4D78")


def add_body(doc, text, after=6):
    p = doc.add_paragraph()
    set_para(p, before=0, after=after, line=1.15)
    r = p.add_run(text)
    set_font(r)


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        set_para(p, before=0, after=2, line=1.1)
        r = p.add_run(item)
        set_font(r)


def add_two_col_table(doc, rows, widths=(2200, 7160), fill="F2F4F7"):
    table = doc.add_table(rows=len(rows), cols=2)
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
    for width in widths:
        grid = OxmlElement("w:gridCol")
        grid.set(qn("w:w"), str(width))
        tbl_grid.append(grid)
    for row in table.rows:
        for i, cell in enumerate(row.cells):
            tc_pr = cell._tc.get_or_add_tcPr()
            tcw = tc_pr.find(qn("w:tcW"))
            if tcw is None:
                tcw = OxmlElement("w:tcW")
                tc_pr.insert(0, tcw)
            tcw.set(qn("w:w"), str(widths[i]))
            tcw.set(qn("w:type"), "dxa")
    for i, (k, v) in enumerate(rows):
        table.rows[i].cells[0].text = k
        table.rows[i].cells[1].text = v
        shd = OxmlElement("w:shd")
        shd.set(qn("w:fill"), fill)
        table.rows[i].cells[0]._tc.get_or_add_tcPr().append(shd)
    for i, row in enumerate(table.rows):
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.0
                for r in p.runs:
                    set_font(r, size=10.5, bold=(i == 0))
    return table


def add_cover(doc):
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(6)
    r = title.add_run("PROJET DE FIN D'ÉTUDES")
    set_font(r, size=26, bold=True)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_after = Pt(10)
    r = subtitle.add_run("ScolarX - Système de gestion scolaire")
    set_font(r, size=14, italic=True, color="555555")

    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta.paragraph_format.space_after = Pt(14)
    r = meta.add_run("Fusion du cahier des charges et du rapport de stage")
    set_font(r, size=11, color="666666")

    rows = [
        ("Document", "Version PFE unique"),
        ("Structure", "Cahier des charges, analyse et rapport de stage"),
        ("Projet support", "ScolarX"),
        ("État", "Document de synthèse"),
    ]
    add_two_col_table(doc, rows)


def add_master_toc(doc):
    add_heading(doc, "Sommaire général", 1)
    add_body(doc, "Partie I - Cahier des charges", after=3)
    add_bullets(doc, [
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
    ])
    add_body(doc, "Partie II - Rapport de stage", after=3)
    add_bullets(doc, [
        "Chapitre 1 - Introduction générale",
        "Chapitre 2 - Présentation de la structure et du contexte",
        "Chapitre 3 - Problématique et objectifs du stage",
        "Chapitre 4 - Étude de l'existant et analyse fonctionnelle",
        "Chapitre 5 - Réalisation du projet",
        "Chapitre 6 - Bilan personnel et compétences acquises",
        "Chapitre 7 - Conclusion et perspectives",
        "Annexes - Dictionnaire de données et compléments",
    ])


def add_detailed_project_section(doc):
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

    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.text = "PFE ScolarX"
    for r in p.runs:
        set_font(r, size=9, color="666666")


def copy_paragraph(dst_doc, src_para):
    new_p = dst_doc.add_paragraph()
    new_p.style = src_para.style
    new_p.alignment = src_para.alignment
    fmt = new_p.paragraph_format
    fmt.space_before = src_para.paragraph_format.space_before
    fmt.space_after = src_para.paragraph_format.space_after
    fmt.line_spacing = src_para.paragraph_format.line_spacing
    fmt.keep_with_next = src_para.paragraph_format.keep_with_next
    for run in src_para.runs:
        if run._element.xpath(".//w:drawing"):
            continue
        new_run = new_p.add_run(run.text)
        new_run.bold = run.bold
        new_run.italic = run.italic
        if run.font.size:
            new_run.font.size = run.font.size
        if run.font.name:
            new_run.font.name = run.font.name
            new_run._element.rPr.rFonts.set(qn("w:ascii"), run.font.name)
            new_run._element.rPr.rFonts.set(qn("w:hAnsi"), run.font.name)
        if run.font.color and run.font.color.rgb:
            new_run.font.color.rgb = run.font.color.rgb
    return new_p


def copy_table(dst_doc, src_table):
    rows = []
    for row in src_table.rows:
        rows.append([cell.text for cell in row.cells])
    new_table = dst_doc.add_table(rows=len(rows), cols=len(rows[0]))
    # Keep existing style if possible.
    try:
        new_table.style = src_table.style
    except Exception:
        pass
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            new_table.rows[i].cells[j].text = value
    return new_table


def append_source_doc(dst_doc, src_doc, start_text, skip_picture_paragraphs=False, insert_assets=False):
    started = False
    skip_figures = False
    for child in src_doc.element.body:
        if child.tag == qn("w:sectPr"):
            continue
        if child.tag == qn("w:p"):
            para = Paragraph(child, src_doc)
            text = para.text.strip()
            if not started:
                if text == start_text:
                    started = True
                else:
                    continue
            if insert_assets and text == "5.4 Schémas visuels":
                copy_paragraph(dst_doc, para)
                use_case_png = TMP_ASSET_DIR / "diagramme_cas_utilisation.png"
                mcd_png = TMP_ASSET_DIR / "mcd_scolarx.png"
                cdc.create_use_case_diagram(use_case_png)
                cdc.create_er_diagram(mcd_png)
                p = dst_doc.add_paragraph()
                set_para(p, before=6, after=6, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER)
                p.add_run().add_picture(str(use_case_png), width=Inches(6.5))
                cap = dst_doc.add_paragraph("Figure 1 - Diagramme simplifié de cas d'utilisation")
                set_para(cap, before=2, after=8, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER)
                for run in cap.runs:
                    set_font(run, size=9, italic=True, color="555555")
                p2 = dst_doc.add_paragraph()
                set_para(p2, before=6, after=6, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER)
                p2.add_run().add_picture(str(mcd_png), width=Inches(6.5))
                cap2 = dst_doc.add_paragraph("Figure 2 - Modèle conceptuel de données simplifié")
                set_para(cap2, before=2, after=8, line=1.0, align=WD_ALIGN_PARAGRAPH.CENTER)
                for run in cap2.runs:
                    set_font(run, size=9, italic=True, color="555555")
                skip_figures = True
                continue
            if skip_figures and (not text or text.startswith("Figure ")):
                continue
            if skip_figures and text.startswith("6. Règles de gestion"):
                skip_figures = False
            copy_paragraph(dst_doc, para)
        elif child.tag == qn("w:tbl"):
            if not started:
                continue
            tbl = Table(child, src_doc)
            copy_table(dst_doc, tbl)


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

    add_cover(doc)
    doc.add_paragraph()
    add_master_toc(doc)
    doc.add_page_break()

    add_heading(doc, "Partie I - Cahier des charges", 1)
    add_body(doc, "Ce premier volet rassemble l'analyse fonctionnelle et la modélisation du projet ScolarX.", after=8)
    append_source_doc(doc, cdc.build_doc(), "1. Contexte et objectif", insert_assets=True)

    doc.add_page_break()
    add_detailed_project_section(doc)

    doc.add_page_break()
    add_heading(doc, "Partie II - Rapport de stage", 1)
    add_body(doc, "Ce second volet présente le rapport de stage complet en sept chapitres et annexes.", after=8)
    append_source_doc(doc, rs.build(), "Chapitre 1 - Introduction générale")

    return doc


def main():
    doc = build()
    doc.save(OUTPUT)
    print(f"Saved {OUTPUT.resolve()}")


if __name__ == "__main__":
    main()
