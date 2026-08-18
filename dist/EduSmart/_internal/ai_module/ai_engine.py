"""
Module d'Intelligence Artificielle
- Prédiction du risque d'échec scolaire
- Identification des étudiants en difficulté
- Génération de commentaires pédagogiques automatiques
- Recommandations personnalisées
"""

import numpy as np
from config import AI_RISK_THRESHOLD


def _score_risque(moyenne: float, nb_absences: float, nb_notes: int) -> float:
    """
    Calcule un score de risque d'échec entre 0 et 1.
    Formule multi-critères pondérée.
    """
    # Score basé sur la moyenne (seuil de passage = 10)
    if moyenne >= 14:
        score_moy = 0.0
    elif moyenne >= 10:
        score_moy = (14 - moyenne) / 14 * 0.4
    elif moyenne >= 7:
        score_moy = 0.4 + (10 - moyenne) / 10 * 0.35
    else:
        score_moy = 0.75 + min((7 - moyenne) / 7 * 0.25, 0.25)

    # Score basé sur les absences (>30h = risque élevé)
    score_abs = min(nb_absences / 50.0, 1.0) * 0.4

    # Pénalité si peu de notes (données insuffisantes = légère incertitude)
    score_notes = max(0, (5 - min(nb_notes, 5)) / 5) * 0.1

    return round(min(score_moy + score_abs + score_notes, 1.0), 3)


def analyser_etudiant(etudiant_id: int, moyenne: float, nb_absences: float, nb_notes: int) -> dict:
    """
    Analyse complète d'un étudiant et retourne le profil IA.
    """
    score = _score_risque(moyenne, nb_absences, nb_notes)
    
    if score < 0.25:
        niveau = "Excellent"
        couleur = "#4CAF50"
        recommandations = [
            "Continuer sur cette lancée, les résultats sont excellents.",
            "Participer aux activités parascolaires pour enrichir le parcours.",
            "Préparer les concours ou examens de haut niveau.",
        ]
    elif score < 0.45:
        niveau = "Bon"
        couleur = "#8BC34A"
        recommandations = [
            "Consolider les acquis dans les matières les plus faibles.",
            "Maintenir la régularité de présence en cours.",
            "Réviser méthodiquement avant chaque évaluation.",
        ]
    elif score < AI_RISK_THRESHOLD:
        niveau = "À surveiller"
        couleur = "#FF9800"
        recommandations = [
            "Intensifier les révisions et solliciter des exercices supplémentaires.",
            "Consulter les enseignants pour un accompagnement personnalisé.",
            "Réduire les absences au maximum.",
            "Mettre en place un planning de révisions structuré.",
        ]
    else:
        niveau = "En danger"
        couleur = "#F44336"
        recommandations = [
            "Convoquer l'étudiant et ses parents pour un entretien urgent.",
            "Mettre en place un tutorat individualisé immédiat.",
            "Revoir les fondamentaux des matières défaillantes.",
            "Établir un contrat de réussite avec objectifs mesurables.",
            "Vérifier les causes extrascolaires potentielles (problèmes sociaux, familiaux).",
        ]

    return {
        "etudiant_id": etudiant_id,
        "score_risque": score,
        "pourcentage_risque": int(score * 100),
        "niveau_risque": niveau,
        "couleur_risque": couleur,
        "en_danger": score >= AI_RISK_THRESHOLD,
        "recommandations": recommandations,
        "commentaire_bulletin": _generer_commentaire_bulletin(moyenne, score, nb_absences),
    }


def analyser_classe(etudiants_data: list) -> dict:
    """
    Analyse collective d'une classe.
    etudiants_data = [{"id": ..., "nom": ..., "moyenne": ..., "absences": ..., "nb_notes": ...}, ...]
    """
    if not etudiants_data:
        return {"erreur": "Aucune donnée disponible"}

    analyses = []
    for e in etudiants_data:
        a = analyser_etudiant(e["id"], e.get("moyenne", 0), e.get("absences", 0), e.get("nb_notes", 0))
        a["nom"] = e.get("nom", "")
        analyses.append(a)

    moyennes = [e.get("moyenne", 0) for e in etudiants_data]
    en_danger = [a for a in analyses if a["en_danger"]]
    a_surveiller = [a for a in analyses if 0.45 <= a["score_risque"] < AI_RISK_THRESHOLD]

    return {
        "nb_etudiants": len(analyses),
        "moyenne_classe": round(np.mean(moyennes), 2) if moyennes else 0,
        "min_classe": round(min(moyennes), 2) if moyennes else 0,
        "max_classe": round(max(moyennes), 2) if moyennes else 0,
        "nb_en_danger": len(en_danger),
        "nb_a_surveiller": len(a_surveiller),
        "etudiants_en_danger": en_danger,
        "etudiants_a_surveiller": a_surveiller,
        "analyses": analyses,
        "taux_reussite": round(len([m for m in moyennes if m >= 10]) / len(moyennes) * 100, 1) if moyennes else 0,
    }


def _generer_commentaire_bulletin(moyenne: float, score_risque: float, nb_absences: float) -> str:
    """Génère un commentaire automatique pour le bulletin scolaire."""
    
    # Commentaires par niveau de performance
    if moyenne >= 16:
        commentaires_perf = [
            "Résultats excellents. Élève brillant(e) qui maîtrise parfaitement les notions abordées.",
            "Très bons résultats. L'élève fait preuve d'une grande rigueur et d'une excellente compréhension.",
            "Performance remarquable. Continuez à vous investir avec autant d'ardeur.",
        ]
    elif moyenne >= 13:
        commentaires_perf = [
            "Bons résultats dans l'ensemble. L'élève progresse régulièrement et montre une belle dynamique.",
            "Résultats satisfaisants. Quelques efforts supplémentaires permettront d'atteindre l'excellence.",
            "Bon travail. L'élève montre de la motivation et des capacités certaines.",
        ]
    elif moyenne >= 10:
        commentaires_perf = [
            "Résultats moyens. L'élève doit consolider ses acquis et renforcer son travail personnel.",
            "Des lacunes subsistent. Un travail plus régulier est nécessaire pour progresser.",
            "Résultats passables. L'élève dispose des capacités pour mieux réussir, mais doit s'investir davantage.",
        ]
    elif moyenne >= 7:
        commentaires_perf = [
            "Résultats insuffisants. Des difficultés importantes sont constatées. Un soutien renforcé est recommandé.",
            "Niveau inquiétant. L'élève doit impérativement combler ses lacunes avant la fin de l'année.",
            "Des efforts significatifs sont indispensables pour rattraper le niveau de la classe.",
        ]
    else:
        commentaires_perf = [
            "Résultats très insuffisants. Une remise à niveau urgente s'impose. Les parents sont invités à se rapprocher de l'administration.",
            "Situation alarmante. L'élève est en grande difficulté et nécessite un accompagnement immédiat.",
            "Résultats préoccupants. Un plan de soutien individualisé doit être mis en place sans délai.",
        ]

    import random
    commentaire = random.choice(commentaires_perf)

    # Ajout commentaire sur les absences
    if nb_absences > 30:
        commentaire += " Les absences fréquentes et injustifiées nuisent considérablement à la progression de l'élève."
    elif nb_absences > 15:
        commentaire += " L'assiduité doit être améliorée pour permettre une meilleure progression."
    elif nb_absences == 0:
        commentaire += " Excellente assiduité à souligner."

    return commentaire


def predire_moyenne_finale(notes_actuelles: list, periode_actuelle: str) -> float:
    """
    Prédit la moyenne finale basée sur les notes actuelles.
    Utilise une extrapolation simple avec légère correction à la régression vers la moyenne.
    """
    if not notes_actuelles:
        return 0.0
    
    valeurs = [n for n in notes_actuelles if n is not None]
    if not valeurs:
        return 0.0
    
    moyenne_actuelle = np.mean(valeurs)
    # Légère correction vers la moyenne globale (10)
    correction = (10 - moyenne_actuelle) * 0.1
    prediction = moyenne_actuelle + correction
    
    return round(max(0, min(20, prediction)), 2)


def identifier_matieres_faibles(notes_par_matiere: dict, seuil: float = 10.0) -> list:
    """
    Identifie les matières où l'étudiant est en difficulté.
    notes_par_matiere = {"Mathématiques": [12, 8, 10], "Français": [15, 14], ...}
    """
    matieres_faibles = []
    for matiere, notes in notes_par_matiere.items():
        if notes:
            moy = np.mean(notes)
            if moy < seuil:
                matieres_faibles.append({
                    "matiere": matiere,
                    "moyenne": round(moy, 2),
                    "deficit": round(seuil - moy, 2)
                })
    
    # Trier par déficit décroissant
    matieres_faibles.sort(key=lambda x: x["deficit"], reverse=True)
    return matieres_faibles
