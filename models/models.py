"""
Modèles de données — CRUD complet pour toutes les entités
"""

from database.db import get_connection, hash_password
from datetime import datetime


# ─────────────────────────────────────────────
#  UTILISATEURS
# ─────────────────────────────────────────────

def authenticate(email: str, password: str):
    conn = get_connection()
    user = conn.execute(
        "SELECT * FROM utilisateurs WHERE email=? AND mot_de_passe=? AND actif=1",
        (email, hash_password(password))
    ).fetchone()
    conn.close()
    return dict(user) if user else None


def get_all_users():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM utilisateurs ORDER BY nom").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def create_user(nom, prenom, email, password, role):
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO utilisateurs (nom, prenom, email, mot_de_passe, role) VALUES (?,?,?,?,?)",
            (nom, prenom, email, hash_password(password), role)
        )
        conn.commit()
        return True, "Utilisateur créé avec succès"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def update_user(user_id, nom, prenom, email, role, actif):
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE utilisateurs SET nom=?, prenom=?, email=?, role=?, actif=? WHERE id=?",
            (nom, prenom, email, role, actif, user_id)
        )
        conn.commit()
        return True, "Utilisateur modifié"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def delete_user(user_id):
    conn = get_connection()
    conn.execute("UPDATE utilisateurs SET actif=0 WHERE id=?", (user_id,))
    conn.commit()
    conn.close()


# ─────────────────────────────────────────────
#  ÉTUDIANTS
# ─────────────────────────────────────────────

def get_all_etudiants(search="", classe_id=None):
    conn = get_connection()
    like = f"%{search}%"
    if classe_id:
        rows = conn.execute("""
            SELECT DISTINCT e.* FROM etudiants e
            JOIN inscriptions i ON i.etudiant_id = e.id
            WHERE i.classe_id = ?
              AND (e.nom LIKE ? OR e.prenom LIKE ? OR e.matricule LIKE ?)
            ORDER BY e.nom
        """, (classe_id, like, like, like)).fetchall()
    elif search:
        rows = conn.execute(
            "SELECT * FROM etudiants WHERE nom LIKE ? OR prenom LIKE ? OR matricule LIKE ? ORDER BY nom",
            (like, like, like)
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM etudiants ORDER BY nom").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_etudiants_non_inscrits():
    """Retourne les étudiants qui n'ont aucune inscription (aucune classe)."""
    conn = get_connection()
    rows = conn.execute("""
        SELECT * FROM etudiants
        WHERE id NOT IN (SELECT DISTINCT etudiant_id FROM inscriptions)
        ORDER BY nom
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_etudiant(etudiant_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM etudiants WHERE id=?", (etudiant_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def create_etudiant(matricule, nom, prenom, date_naissance, lieu_naissance, sexe, email, telephone, adresse):
    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO etudiants (matricule, nom, prenom, date_naissance, lieu_naissance, sexe, email, telephone, adresse)
            VALUES (?,?,?,?,?,?,?,?,?)
        """, (matricule, nom, prenom, date_naissance, lieu_naissance, sexe, email, telephone, adresse))
        conn.commit()
        return True, "Étudiant enregistré avec succès"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def update_etudiant(eid, matricule, nom, prenom, date_naissance, lieu_naissance, sexe, email, telephone, adresse):
    conn = get_connection()
    try:
        conn.execute("""
            UPDATE etudiants SET matricule=?, nom=?, prenom=?, date_naissance=?, lieu_naissance=?,
            sexe=?, email=?, telephone=?, adresse=? WHERE id=?
        """, (matricule, nom, prenom, date_naissance, lieu_naissance, sexe, email, telephone, adresse, eid))
        conn.commit()
        return True, "Étudiant modifié"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def delete_etudiant(eid):
    conn = get_connection()
    conn.execute("DELETE FROM etudiants WHERE id=?", (eid,))
    conn.commit()
    conn.close()


def generate_matricule():
    conn = get_connection()
    count = conn.execute("SELECT COUNT(*) FROM etudiants").fetchone()[0]
    conn.close()
    year = datetime.now().year
    return f"ETU{year}{str(count + 1).zfill(4)}"


def generate_code_ue():
    conn = get_connection()
    count = conn.execute("SELECT COUNT(*) FROM matieres").fetchone()[0]
    conn.close()
    year = datetime.now().year
    return f"UE{year}{str(count + 1).zfill(4)}"


# ─────────────────────────────────────────────
#  CLASSES
# ─────────────────────────────────────────────

def get_all_classes():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM classes ORDER BY nom").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def create_classe(nom, niveau, annee_scolaire, description=""):
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO classes (nom, niveau, annee_scolaire, description) VALUES (?,?,?,?)",
            (nom, niveau, annee_scolaire, description)
        )
        conn.commit()
        return True, "Classe créée"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def delete_classe(cid):
    conn = get_connection()
    conn.execute("DELETE FROM classes WHERE id=?", (cid,))
    conn.commit()
    conn.close()


# ─────────────────────────────────────────────
#  ENSEIGNANTS
# ─────────────────────────────────────────────

def get_all_enseignants():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM enseignants ORDER BY nom").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def create_enseignant(nom, prenom, email, telephone, specialite, date_embauche):
    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO enseignants (nom, prenom, email, telephone, specialite, date_embauche)
            VALUES (?,?,?,?,?,?)
        """, (nom, prenom, email, telephone, specialite, date_embauche))
        conn.commit()
        return True, "Enseignant ajouté"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def delete_enseignant(eid):
    conn = get_connection()
    conn.execute("DELETE FROM enseignants WHERE id=?", (eid,))
    conn.commit()
    conn.close()


# ─────────────────────────────────────────────
#  MATIÈRES
# ─────────────────────────────────────────────

def get_all_matieres(search="", classe_id=None):
    conn = get_connection()
    base = """
        SELECT m.*,
               COALESCE(e.nom || ' ' || e.prenom, '') AS enseignant_nom,
               COALESCE(c.nom, '')                    AS classe_nom
        FROM matieres m
        LEFT JOIN enseignants e ON m.enseignant_id = e.id
        LEFT JOIN classes     c ON m.classe_id     = c.id
    """
    if classe_id:
        rows = conn.execute(base + " WHERE m.classe_id=? ORDER BY m.nom",
                            (classe_id,)).fetchall()
    elif search:
        like = f"%{search}%"
        rows = conn.execute(
            base + " WHERE m.nom LIKE ? OR m.code LIKE ? OR c.nom LIKE ? ORDER BY m.nom",
            (like, like, like)).fetchall()
    else:
        rows = conn.execute(base + " ORDER BY m.nom").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def create_matiere(nom, code, coefficient, enseignant_id, classe_id, description=""):
    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO matieres (nom, code, coefficient, enseignant_id, classe_id, description)
            VALUES (?,?,?,?,?,?)
        """, (nom, code, coefficient, enseignant_id or None, classe_id or None, description))
        conn.commit()
        return True, "UE ajoutée"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def update_matiere(mid, nom, code, coefficient, enseignant_id, classe_id, description=""):
    conn = get_connection()
    try:
        conn.execute("""
            UPDATE matieres
            SET nom=?, code=?, coefficient=?, enseignant_id=?, classe_id=?, description=?
            WHERE id=?
        """, (nom, code, coefficient, enseignant_id or None, classe_id or None, description, mid))
        conn.commit()
        return True, "UE mise à jour"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def delete_matiere(mid):
    conn = get_connection()
    conn.execute("DELETE FROM matieres WHERE id=?", (mid,))
    conn.commit()
    conn.close()


# ─────────────────────────────────────────────
#  INSCRIPTIONS
# ─────────────────────────────────────────────

def inscrire_etudiant(etudiant_id, classe_id, annee_scolaire):
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO inscriptions (etudiant_id, classe_id, annee_scolaire) VALUES (?,?,?)",
            (etudiant_id, classe_id, annee_scolaire)
        )
        conn.commit()
        return True, "Inscription réussie"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def get_etudiants_classe(classe_id):
    conn = get_connection()
    rows = conn.execute("""
        SELECT e.*, i.annee_scolaire, i.statut FROM etudiants e
        JOIN inscriptions i ON e.id = i.etudiant_id
        WHERE i.classe_id=? ORDER BY e.nom
    """, (classe_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_classes_etudiant(etudiant_id):
    conn = get_connection()
    rows = conn.execute("""
        SELECT c.*, i.annee_scolaire FROM classes c
        JOIN inscriptions i ON c.id = i.classe_id
        WHERE i.etudiant_id=?
    """, (etudiant_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ─────────────────────────────────────────────
#  NOTES
# ─────────────────────────────────────────────

def saisir_note(etudiant_id, matiere_id, valeur, type_evaluation, periode, commentaire, enseignant_id=None):
    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO notes (etudiant_id, matiere_id, valeur, type_evaluation, periode, commentaire, enseignant_id)
            VALUES (?,?,?,?,?,?,?)
        """, (etudiant_id, matiere_id, valeur, type_evaluation, periode, commentaire, enseignant_id))
        conn.commit()
        return True, "Note enregistrée"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def get_notes_etudiant(etudiant_id, periode=None):
    conn = get_connection()
    if periode:
        rows = conn.execute("""
            SELECT n.*, m.nom as matiere_nom, m.coefficient
            FROM notes n JOIN matieres m ON n.matiere_id = m.id
            WHERE n.etudiant_id=? AND n.periode=? ORDER BY m.nom
        """, (etudiant_id, periode)).fetchall()
    else:
        rows = conn.execute("""
            SELECT n.*, m.nom as matiere_nom, m.coefficient
            FROM notes n JOIN matieres m ON n.matiere_id = m.id
            WHERE n.etudiant_id=? ORDER BY n.periode, m.nom
        """, (etudiant_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_notes_classe(classe_id, periode=None):
    conn = get_connection()
    query = """
        SELECT n.*, e.nom || ' ' || e.prenom as etudiant_nom, e.matricule,
               m.nom as matiere_nom, m.coefficient
        FROM notes n
        JOIN etudiants e ON n.etudiant_id = e.id
        JOIN matieres m ON n.matiere_id = m.id
        JOIN inscriptions i ON e.id = i.etudiant_id AND i.classe_id=?
        {}
        ORDER BY e.nom, m.nom
    """
    if periode:
        rows = conn.execute(query.format("WHERE n.periode=?"), (classe_id, periode)).fetchall()
    else:
        rows = conn.execute(query.format(""), (classe_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_note(note_id):
    conn = get_connection()
    conn.execute("DELETE FROM notes WHERE id=?", (note_id,))
    conn.commit()
    conn.close()


def calculer_moyenne_etudiant(etudiant_id, periode=None):
    notes = get_notes_etudiant(etudiant_id, periode)
    if not notes:
        return 0.0
    total = sum(n["valeur"] * n["coefficient"] for n in notes)
    coeff_total = sum(n["coefficient"] for n in notes)
    return round(total / coeff_total, 2) if coeff_total > 0 else 0.0


# ─────────────────────────────────────────────
#  ABSENCES
# ─────────────────────────────────────────────

def enregistrer_absence(etudiant_id, matiere_id, date_absence, heure_debut, heure_fin, nb_heures, justifiee, motif):
    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO absences (etudiant_id, matiere_id, date_absence, heure_debut, heure_fin, nb_heures, justifiee, motif)
            VALUES (?,?,?,?,?,?,?,?)
        """, (etudiant_id, matiere_id or None, date_absence, heure_debut, heure_fin, nb_heures, justifiee, motif))
        conn.commit()
        return True, "Absence enregistrée"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def get_absences_etudiant(etudiant_id):
    conn = get_connection()
    rows = conn.execute("""
        SELECT a.*, m.nom as matiere_nom FROM absences a
        LEFT JOIN matieres m ON a.matiere_id = m.id
        WHERE a.etudiant_id=? ORDER BY a.date_absence DESC
    """, (etudiant_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_absences_classe(classe_id):
    conn = get_connection()
    rows = conn.execute("""
        SELECT a.*, e.nom || ' ' || e.prenom as etudiant_nom, m.nom as matiere_nom
        FROM absences a
        JOIN etudiants e ON a.etudiant_id = e.id
        LEFT JOIN matieres m ON a.matiere_id = m.id
        JOIN inscriptions i ON e.id = i.etudiant_id AND i.classe_id=?
        ORDER BY a.date_absence DESC
    """, (classe_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def justifier_absence(absence_id, motif):
    conn = get_connection()
    conn.execute("UPDATE absences SET justifiee=1, motif=? WHERE id=?", (motif, absence_id))
    conn.commit()
    conn.close()


def get_total_absences(etudiant_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT SUM(nb_heures) as total FROM absences WHERE etudiant_id=?", (etudiant_id,)
    ).fetchone()
    conn.close()
    return row["total"] or 0


# ─────────────────────────────────────────────
#  STATISTIQUES DASHBOARD
# ─────────────────────────────────────────────

def get_stats_dashboard():
    conn = get_connection()
    stats = {
        "nb_etudiants": conn.execute("SELECT COUNT(*) FROM etudiants").fetchone()[0],
        "nb_enseignants": conn.execute("SELECT COUNT(*) FROM enseignants").fetchone()[0],
        "nb_classes": conn.execute("SELECT COUNT(*) FROM classes").fetchone()[0],
        "nb_matieres": conn.execute("SELECT COUNT(*) FROM matieres").fetchone()[0],
        "nb_notes": conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0],
        "nb_absences": conn.execute("SELECT COUNT(*) FROM absences").fetchone()[0],
        "nb_utilisateurs": conn.execute("SELECT COUNT(*) FROM utilisateurs WHERE actif=1").fetchone()[0],
    }
    conn.close()
    return stats


def get_moyennes_par_classe():
    conn = get_connection()
    rows = conn.execute("""
        SELECT c.nom as classe, AVG(n.valeur) as moyenne
        FROM notes n
        JOIN etudiants e ON n.etudiant_id = e.id
        JOIN inscriptions i ON e.id = i.etudiant_id
        JOIN classes c ON i.classe_id = c.id
        GROUP BY c.id ORDER BY c.nom
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]
