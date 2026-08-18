"""
Génération des bulletins scolaires en PDF avec ReportLab
"""

import os
from datetime import datetime

from config import BULLETINS_DIR

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import (SimpleDocTemplate, Table, TableStyle,
                                     Paragraph, Spacer, HRFlowable)
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
    REPORTLAB_OK = True
except ImportError:
    REPORTLAB_OK = False

from models.models import (get_etudiant, get_notes_etudiant, get_absences_etudiant,
                            calculer_moyenne_etudiant, get_classes_etudiant)
from ai_module.ai_engine import analyser_etudiant, _generer_commentaire_bulletin


def generer_bulletin(etudiant_id: int, classe_id: int, periode: str, annee_scolaire: str,
                     output_dir: str = BULLETINS_DIR) -> tuple:
    """
    Génère le bulletin PDF d'un étudiant.
    Retourne (True, chemin_pdf) ou (False, message_erreur)
    """
    if not REPORTLAB_OK:
        return False, "ReportLab n'est pas installé. Installez-le avec : pip install reportlab"

    etudiant = get_etudiant(etudiant_id)
    if not etudiant:
        return False, "Étudiant introuvable"

    os.makedirs(output_dir, exist_ok=True)
    filename = f"bulletin_{etudiant['matricule']}_{periode}_{annee_scolaire.replace('/', '-')}.pdf"
    filepath = os.path.join(output_dir, filename)

    # Données
    notes = get_notes_etudiant(etudiant_id, periode)
    absences = get_absences_etudiant(etudiant_id)
    total_absences = sum(a["nb_heures"] for a in absences)
    absences_justifiees = sum(a["nb_heures"] for a in absences if a["justifiee"])
    absences_injustifiees = total_absences - absences_justifiees
    moyenne_generale = calculer_moyenne_etudiant(etudiant_id, periode)
    analyse_ia = analyser_etudiant(etudiant_id, moyenne_generale, total_absences, len(notes))

    # Regrouper notes par matière
    notes_par_matiere = {}
    for n in notes:
        mn = n["matiere_nom"]
        if mn not in notes_par_matiere:
            notes_par_matiere[mn] = {"notes": [], "coefficient": n["coefficient"]}
        notes_par_matiere[mn]["notes"].append(n["valeur"])

    # Calcul moyennes par matière
    details_matieres = []
    for mat, data in notes_par_matiere.items():
        moy = round(sum(data["notes"]) / len(data["notes"]), 2) if data["notes"] else 0
        details_matieres.append({
            "matiere": mat,
            "notes": ", ".join(str(n) for n in data["notes"]),
            "moyenne": moy,
            "coefficient": data["coefficient"],
            "appreciation": _appreciation(moy)
        })
    details_matieres.sort(key=lambda x: x["matiere"])

    try:
        _build_pdf(filepath, etudiant, details_matieres, moyenne_generale,
                   total_absences, absences_justifiees, absences_injustifiees,
                   periode, annee_scolaire, analyse_ia)
        return True, filepath
    except Exception as e:
        return False, str(e)


def _appreciation(moyenne: float) -> str:
    if moyenne >= 16: return "Très Bien"
    if moyenne >= 14: return "Bien"
    if moyenne >= 12: return "Assez Bien"
    if moyenne >= 10: return "Passable"
    if moyenne >= 7: return "Insuffisant"
    return "Très Insuffisant"


def _build_pdf(filepath, etudiant, details_matieres, moyenne_generale,
               total_absences, abs_justif, abs_injustif,
               periode, annee_scolaire, analyse_ia):

    doc = SimpleDocTemplate(filepath, pagesize=A4,
                             topMargin=1.5*cm, bottomMargin=1.5*cm,
                             leftMargin=1.5*cm, rightMargin=1.5*cm)

    # Couleurs
    bleu_marine = colors.HexColor("#1E3A5F")
    bleu_clair = colors.HexColor("#2E5090")
    gris_clair = colors.HexColor("#F0F4F8")
    vert = colors.HexColor("#4CAF50")
    rouge = colors.HexColor("#F44336")
    orange = colors.HexColor("#FF9800")
    blanc = colors.white

    styles = getSampleStyleSheet()
    story = []

    # ── EN-TÊTE ──────────────────────────────────────────────
    header_data = [
        [Paragraph(f"<b>REPUBLIQUE</b><br/>École Générale", ParagraphStyle("hdr", fontSize=8, alignment=TA_LEFT)),
         Paragraph(f"<b>EDUSMART IA</b><br/>Système de Gestion Académique", ParagraphStyle("hdr2", fontSize=10, alignment=TA_CENTER, textColor=bleu_marine)),
         Paragraph(f"Année : <b>{annee_scolaire}</b><br/>Période : <b>{periode}</b>", ParagraphStyle("hdr3", fontSize=8, alignment=TA_RIGHT))],
    ]
    header_table = Table(header_data, colWidths=[5*cm, 9*cm, 4*cm])
    header_table.setStyle(TableStyle([
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ]))
    story.append(header_table)
    story.append(HRFlowable(width="100%", thickness=2, color=bleu_marine))
    story.append(Spacer(1, 0.3*cm))

    # Titre bulletin
    title_style = ParagraphStyle("title", fontSize=16, fontName="Helvetica-Bold",
                                  textColor=blanc, alignment=TA_CENTER, backColor=bleu_marine,
                                  spaceAfter=4, spaceBefore=4, borderPadding=8)
    story.append(Paragraph("BULLETIN DE NOTES", title_style))
    story.append(Spacer(1, 0.4*cm))

    # ── IDENTITÉ ÉTUDIANT ────────────────────────────────────
    identite_data = [
        ["Matricule :", etudiant["matricule"], "Nom & Prénom :", f"{etudiant['nom']} {etudiant['prenom']}"],
        ["Date de naissance :", etudiant.get("date_naissance", "-"), "Classe :", "—"],
        ["Sexe :", "Masculin" if etudiant.get("sexe") == "M" else "Féminin", "Email :", etudiant.get("email", "-")],
    ]
    id_table = Table(identite_data, colWidths=[3.5*cm, 5*cm, 3.5*cm, 6*cm])
    id_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (0,-1), gris_clair),
        ("BACKGROUND", (2,0), (2,-1), gris_clair),
        ("FONTNAME", (0,0), (0,-1), "Helvetica-Bold"),
        ("FONTNAME", (2,0), (2,-1), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#CCCCCC")),
        ("ROWBACKGROUNDS", (0,0), (-1,-1), [blanc, gris_clair]),
        ("TOPPADDING", (0,0), (-1,-1), 4),
        ("BOTTOMPADDING", (0,0), (-1,-1), 4),
    ]))
    story.append(id_table)
    story.append(Spacer(1, 0.4*cm))

    # ── TABLEAU DES NOTES ────────────────────────────────────
    notes_header = [["Matière", "Notes obtenues", "Coefficient", "Moyenne", "Appréciation"]]
    notes_rows = []
    for d in details_matieres:
        moy = d["moyenne"]
        couleur_moy = vert if moy >= 10 else rouge
        notes_rows.append([
            d["matiere"], d["notes"],
            str(d["coefficient"]), str(moy), d["appreciation"]
        ])

    full_table_data = notes_header + notes_rows
    notes_table = Table(full_table_data, colWidths=[5.5*cm, 5*cm, 2.5*cm, 2.5*cm, 3*cm])
    
    ts = TableStyle([
        ("BACKGROUND", (0,0), (-1,0), bleu_marine),
        ("TEXTCOLOR", (0,0), (-1,0), blanc),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("ALIGN", (2,0), (-1,-1), "CENTER"),
        ("ALIGN", (0,0), (0,-1), "LEFT"),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#CCCCCC")),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ])
    for i, row in enumerate(notes_rows, 1):
        bg = gris_clair if i % 2 == 0 else blanc
        ts.add("BACKGROUND", (0, i), (-1, i), bg)
        moy = details_matieres[i-1]["moyenne"]
        moy_color = vert if moy >= 10 else rouge
        ts.add("TEXTCOLOR", (3, i), (3, i), moy_color)
        ts.add("FONTNAME", (3, i), (3, i), "Helvetica-Bold")

    notes_table.setStyle(ts)
    story.append(notes_table)
    story.append(Spacer(1, 0.4*cm))

    # ── SYNTHÈSE ────────────────────────────────────────────
    moy_color = vert if moyenne_generale >= 10 else rouge
    synthese_data = [
        ["MOYENNE GÉNÉRALE", f"{moyenne_generale}/20", "ABSENCES TOTALES", f"{total_absences}h"],
        ["Appréciation générale", _appreciation(moyenne_generale), "Dont justifiées", f"{abs_justif}h"],
        ["", "", "Dont injustifiées", f"{abs_injustif}h"],
    ]
    syn_table = Table(synthese_data, colWidths=[4.5*cm, 4*cm, 4.5*cm, 5*cm])
    syn_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (0,0), bleu_clair),
        ("BACKGROUND", (2,0), (2,0), bleu_clair),
        ("TEXTCOLOR", (0,0), (0,0), blanc),
        ("TEXTCOLOR", (2,0), (2,0), blanc),
        ("FONTNAME", (0,0), (-1,-1), "Helvetica"),
        ("FONTNAME", (0,0), (0,0), "Helvetica-Bold"),
        ("FONTNAME", (2,0), (2,0), "Helvetica-Bold"),
        ("FONTNAME", (1,0), (1,0), "Helvetica-Bold"),
        ("TEXTCOLOR", (1,0), (1,0), moy_color),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("FONTSIZE", (1,0), (1,0), 12),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#CCCCCC")),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("ALIGN", (1,0), (1,-1), "CENTER"),
        ("ALIGN", (3,0), (3,-1), "CENTER"),
    ]))
    story.append(syn_table)
    story.append(Spacer(1, 0.4*cm))

    # ── COMMENTAIRE IA ───────────────────────────────────────
    commentaire = analyse_ia.get("commentaire_bulletin", "")
    if commentaire:
        story.append(Paragraph("Commentaire général :", ParagraphStyle("label", fontSize=9, fontName="Helvetica-Bold", textColor=bleu_marine)))
        story.append(Paragraph(commentaire, ParagraphStyle("comment", fontSize=9, leading=13,
                                                            borderPad=6, borderColor=bleu_clair,
                                                            borderWidth=1, borderRadius=4)))
    story.append(Spacer(1, 0.4*cm))

    # ── ANALYSE IA ───────────────────────────────────────────
    risque_color = colors.HexColor(analyse_ia["couleur_risque"])
    ia_data = [
        [Paragraph(f"<b>ANALYSE IA — PROFIL DE L'ÉLÈVE</b>", ParagraphStyle("ia_hdr", fontSize=10, textColor=blanc, alignment=TA_CENTER))],
        [f"Niveau de risque : {analyse_ia['niveau_risque']}  |  Score : {analyse_ia['pourcentage_risque']}%"],
    ]
    recs = "\n• ".join(analyse_ia.get("recommandations", []))
    ia_data.append([f"Recommandations :\n• {recs}"])
    
    ia_table = Table(ia_data, colWidths=[18*cm])
    ia_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), bleu_marine),
        ("BACKGROUND", (0,1), (-1,1), colors.HexColor("#EEF4FF")),
        ("BACKGROUND", (0,2), (-1,2), colors.HexColor("#F8F8F8")),
        ("FONTSIZE", (0,0), (-1,-1), 8.5),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING", (0,0), (-1,-1), 8),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#CCCCCC")),
        ("TEXTCOLOR", (0,1), (-1,1), risque_color),
        ("FONTNAME", (0,1), (-1,1), "Helvetica-Bold"),
    ]))
    story.append(ia_table)
    story.append(Spacer(1, 0.8*cm))

    # ── SIGNATURES ───────────────────────────────────────────
    sig_data = [["Signature Enseignant(e)", "Signature Directeur/trice", "Signature Parent/Tuteur"]]
    sig_data.append(["", "", ""])
    sig_table = Table(sig_data, colWidths=[6*cm, 6*cm, 6*cm])
    sig_table.setStyle(TableStyle([
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 8),
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
        ("BOX", (0,1), (0,1), 0.5, colors.grey),
        ("BOX", (1,1), (1,1), 0.5, colors.grey),
        ("BOX", (2,1), (2,1), 0.5, colors.grey),
        ("MINROWHEIGHT", (0,1), (-1,1), 50),
        ("TOPPADDING", (0,0), (-1,0), 4),
    ]))
    story.append(sig_table)

    # Footer
    story.append(Spacer(1, 0.3*cm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.grey))
    footer_style = ParagraphStyle("footer", fontSize=7, textColor=colors.grey, alignment=TA_CENTER)
    story.append(Paragraph(
        f"Document généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')} par EduSmart IA — Système de Gestion Académique Intelligente",
        footer_style
    ))

    doc.build(story)
