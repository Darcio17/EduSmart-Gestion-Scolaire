"""
Initialisation et gestion de la base de données SQLite
"""

import sqlite3
import hashlib
import os
from config import DB_NAME


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def init_database():
    conn = get_connection()
    c = conn.cursor()

    # --- Utilisateurs ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS utilisateurs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            prenom TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            mot_de_passe TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin','enseignant','scolarite','etudiant')),
            actif INTEGER DEFAULT 1,
            date_creation TEXT DEFAULT (datetime('now'))
        )
    """)

    # --- Classes ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS classes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL UNIQUE,
            niveau TEXT NOT NULL,
            annee_scolaire TEXT NOT NULL,
            description TEXT
        )
    """)

    # --- Enseignants ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS enseignants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE,
            nom TEXT NOT NULL,
            prenom TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            telephone TEXT,
            specialite TEXT,
            date_embauche TEXT,
            FOREIGN KEY (user_id) REFERENCES utilisateurs(id)
        )
    """)

    # --- Matières ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS matieres (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            code TEXT UNIQUE NOT NULL,
            coefficient REAL DEFAULT 1.0,
            enseignant_id INTEGER,
            classe_id INTEGER,
            description TEXT,
            FOREIGN KEY (enseignant_id) REFERENCES enseignants(id),
            FOREIGN KEY (classe_id) REFERENCES classes(id)
        )
    """)

    # --- Étudiants ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS etudiants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE,
            matricule TEXT UNIQUE NOT NULL,
            nom TEXT NOT NULL,
            prenom TEXT NOT NULL,
            date_naissance TEXT,
            lieu_naissance TEXT,
            sexe TEXT CHECK(sexe IN ('M','F')),
            email TEXT,
            telephone TEXT,
            adresse TEXT,
            photo TEXT,
            date_inscription TEXT DEFAULT (datetime('now'))
        )
    """)

    # --- Inscriptions ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS inscriptions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            etudiant_id INTEGER NOT NULL,
            classe_id INTEGER NOT NULL,
            annee_scolaire TEXT NOT NULL,
            date_inscription TEXT DEFAULT (datetime('now')),
            statut TEXT DEFAULT 'actif',
            FOREIGN KEY (etudiant_id) REFERENCES etudiants(id),
            FOREIGN KEY (classe_id) REFERENCES classes(id),
            UNIQUE(etudiant_id, classe_id, annee_scolaire)
        )
    """)

    # --- Notes ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            etudiant_id INTEGER NOT NULL,
            matiere_id INTEGER NOT NULL,
            valeur REAL NOT NULL CHECK(valeur >= 0 AND valeur <= 20),
            type_evaluation TEXT DEFAULT 'devoir',
            periode TEXT DEFAULT 'S1',
            commentaire TEXT,
            date_saisie TEXT DEFAULT (datetime('now')),
            enseignant_id INTEGER,
            FOREIGN KEY (etudiant_id) REFERENCES etudiants(id),
            FOREIGN KEY (matiere_id) REFERENCES matieres(id),
            FOREIGN KEY (enseignant_id) REFERENCES enseignants(id)
        )
    """)

    # --- Absences ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS absences (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            etudiant_id INTEGER NOT NULL,
            matiere_id INTEGER,
            date_absence TEXT NOT NULL,
            heure_debut TEXT,
            heure_fin TEXT,
            nb_heures REAL DEFAULT 1.0,
            justifiee INTEGER DEFAULT 0,
            motif TEXT,
            date_enregistrement TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (etudiant_id) REFERENCES etudiants(id),
            FOREIGN KEY (matiere_id) REFERENCES matieres(id)
        )
    """)

    # --- Bulletins (cache) ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS bulletins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            etudiant_id INTEGER NOT NULL,
            classe_id INTEGER NOT NULL,
            periode TEXT NOT NULL,
            annee_scolaire TEXT NOT NULL,
            moyenne_generale REAL,
            rang INTEGER,
            appreciation TEXT,
            commentaire_ia TEXT,
            date_generation TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (etudiant_id) REFERENCES etudiants(id),
            FOREIGN KEY (classe_id) REFERENCES classes(id)
        )
    """)

    conn.commit()

    # --- Données initiales ---
    _insert_default_data(c, conn)

    conn.close()
    print("Base de donnees initialisee.")


def _insert_default_data(c, conn):
    # Admin par défaut
    c.execute("SELECT COUNT(*) FROM utilisateurs WHERE role='admin'")
    if c.fetchone()[0] == 0:
        c.execute("""
            INSERT INTO utilisateurs (nom, prenom, email, mot_de_passe, role)
            VALUES (?, ?, ?, ?, ?)
        """, ("Admin", "Système", "admin@edusmart.cd", hash_password("admin123"), "admin"))

    # Promotions universitaires demo
    classes_demo = [
        ("L1 Informatique",   "Licence 1", "2024-2025", "Licence 1 — Sciences Informatiques"),
        ("L2 Informatique",   "Licence 2", "2024-2025", "Licence 2 — Sciences Informatiques"),
        ("L3 Informatique",   "Licence 3", "2024-2025", "Licence 3 — Sciences Informatiques"),
        ("M1 Génie Logiciel", "Master 1",  "2024-2025", "Master 1 — Génie Logiciel"),
        ("M2 Génie Logiciel", "Master 2",  "2024-2025", "Master 2 — Génie Logiciel"),
        ("L1 Droit",          "Licence 1", "2024-2025", "Licence 1 — Sciences Juridiques"),
        ("L1 Économie",       "Licence 1", "2024-2025", "Licence 1 — Sciences Économiques"),
        ("L2 Économie",       "Licence 2", "2024-2025", "Licence 2 — Sciences Économiques"),
    ]
    for cls in classes_demo:
        c.execute("INSERT OR IGNORE INTO classes (nom, niveau, annee_scolaire, description) VALUES (?,?,?,?)", cls)

    conn.commit()
