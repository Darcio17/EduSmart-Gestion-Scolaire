"""
EduSmart IA — Design System v3
Thème blanc professionnel, épuré, universitaire
"""

import os
import shutil
import sys

APP_NAME    = "EduSmart Université"
APP_VERSION = "3.0.0"
APP_AUTHOR  = "EduSmart Solutions"

# ── Emplacement des données utilisateur ─────────────────────────
# Program Files (où l'installateur dépose l'exécutable) est en
# lecture seule pour un utilisateur standard : la base SQLite et les
# bulletins générés doivent donc vivre dans un dossier accessible en
# écriture, propre à l'utilisateur (%LOCALAPPDATA%).
APP_DATA_DIR = os.path.join(
    os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"),
    APP_NAME,
)
os.makedirs(APP_DATA_DIR, exist_ok=True)

DB_NAME = os.path.join(APP_DATA_DIR, "edusmart.db")

# Migration ponctuelle : reprendre une base existante posée à côté du
# script/exécutable (anciennes versions) si l'utilisateur n'a pas
# encore de base dans le nouvel emplacement.
if not os.path.exists(DB_NAME):
    _base_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
    _legacy_db = os.path.join(_base_dir, "edusmart.db")
    if os.path.exists(_legacy_db):
        try:
            shutil.copy2(_legacy_db, DB_NAME)
        except OSError:
            pass

BULLETINS_DIR = os.path.join(APP_DATA_DIR, "bulletins")
os.makedirs(BULLETINS_DIR, exist_ok=True)

# ── Palette Jaune Pâle × Bleu Dégradé — Professionnel ───────
C = {
    # Fonds — Jaune pâle chaleureux
    "white":         "#FFFFFF",
    "bg":            "#FEFDF4",     # fond global jaune très pâle
    "surface":       "#FFFFFF",     # cartes blanches
    "surface_2":     "#FFFEF0",     # fond secondaire crème
    "sidebar_bg":    "#1A2B4A",     # sidebar bleu marine profond
    "sidebar_top":   "#0F1E35",     # header sidebar encore plus sombre

    # Primaire — Bleu dégradé universitaire
    "primary":       "#2563EB",     # bleu vif
    "primary_light": "#DBEAFE",     # bleu très clair (badges, hover)
    "primary_dark":  "#1D4ED8",     # hover boutons
    "primary_muted": "#EFF6FF",     # fond léger bleu
    "gradient_dark": "#1E3A8A",     # début dégradé (bleu foncé)
    "gradient_light":"#3B82F6",     # fin dégradé (bleu clair)

    # Accent Jaune / Or
    "yellow":        "#F59E0B",     # jaune ambré
    "yellow_light":  "#FEF3C7",     # jaune pâle (badges)
    "yellow_pale":   "#FFFBEB",     # fond jaune très pâle
    "yellow_border": "#FDE68A",     # bordure jaune pâle
    "gold":          "#B45309",     # or foncé (hover jaune)

    # Accents secondaires
    "success":       "#16A34A",
    "success_light": "#DCFCE7",
    "warning":       "#D97706",
    "warning_light": "#FEF3C7",
    "danger":        "#DC2626",
    "danger_light":  "#FEE2E2",
    "purple":        "#7C3AED",
    "purple_light":  "#EDE9FE",
    "cyan":          "#0891B2",
    "cyan_light":    "#CFFAFE",

    # Texte
    "text":          "#1E293B",     # quasi-noir bleuté
    "text_2":        "#374151",     # gris foncé
    "text_sub":      "#6B7280",     # gris moyen
    "text_muted":    "#9CA3AF",     # gris clair
    "text_white":    "#FFFFFF",
    "text_sidebar":  "#CBD5E1",
    "text_sidebar_muted": "#64748B",

    # Bordures légèrement dorées
    "border":        "#E5E1CE",     # bordure teintée jaune pâle
    "border_2":      "#D4CFBA",     # bordure secondaire
    "border_focus":  "#2563EB",

    # Input
    "input_bg":      "#FFFFFF",
    "input_hover":   "#FFFEF4",     # fond hover crème

    # Overlay
    "overlay":       "#1A2B4A",
}

# ── Typographie ───────────────────────────────────────────────
F = {
    "display":   ("Segoe UI", 32, "bold"),
    "h1":        ("Segoe UI", 22, "bold"),
    "h2":        ("Segoe UI", 16, "bold"),
    "h3":        ("Segoe UI", 13, "bold"),
    "body_lg":   ("Segoe UI", 13),
    "body":      ("Segoe UI", 11),
    "body_b":    ("Segoe UI", 11, "bold"),
    "caption":   ("Segoe UI", 9),
    "caption_b": ("Segoe UI", 9, "bold"),
    "micro":     ("Segoe UI", 8),
    "mono":      ("Consolas", 10),
}

# ── Rôles ─────────────────────────────────────────────────────
ROLES = {
    "admin":      "Administrateur",
    "enseignant": "Professeur / Chargé de cours",
    "scolarite":  "Secrétariat Académique",
    "etudiant":   "Étudiant",
}

# ── Constantes métier ─────────────────────────────────────────
AI_RISK_THRESHOLD = 0.65
NOTE_PASSAGE      = 10.0

# ── Navigation (label, icône texte, clé, rôles) ───────────────
NAV = [
    ("PRINCIPAL", [
        ("Tableau de bord",  "⊞", "dashboard",    ["admin","enseignant","scolarite","etudiant"]),
    ]),
    ("GESTION UNIVERSITAIRE", [
        ("Étudiants",        "◉", "etudiants",    ["admin","scolarite"]),
        ("Promotions",       "▦", "classes",      ["admin","scolarite"]),
        ("Enseignants",      "◈", "enseignants",  ["admin"]),
        ("Unités d'ens.",    "≡", "matieres",     ["admin","enseignant"]),
        ("Inscriptions",     "✦", "inscriptions", ["admin","scolarite"]),
    ]),
    ("ÉVALUATIONS", [
        ("Notes",            "◧", "notes",        ["admin","enseignant","scolarite"]),
        ("Absences",         "◫", "absences",     ["admin","enseignant","scolarite"]),
        ("Relevés de notes", "◨", "bulletins",    ["admin","scolarite"]),
    ]),
    ("INTELLIGENCE IA", [
        ("Analyse & Prédictions", "⬡", "ia",      ["admin","enseignant","scolarite"]),
    ]),
    ("ADMINISTRATION", [
        ("Utilisateurs",     "⚙", "utilisateurs", ["admin"]),
    ]),
]
