# EduSmart Université — Guide d'utilisation

## Présentation

**EduSmart Université** est un système de gestion scolaire intelligent (SGS) développé en Python pour les établissements universitaires. Il intègre une intelligence artificielle pour détecter les étudiants en difficulté et produire des relevés de notes automatiques.

---

## Démarrage rapide

### Prérequis
- **Python 3.10+** installé
- Les dépendances listées dans `requirements.txt`

### Installation
```bash
# Installer les dépendances
pip install -r requirements.txt

# Lancer l'application
python main.py
# OU double-cliquer sur lancer.bat (Windows)
```

### Connexion par défaut
| Rôle | Email | Mot de passe |
|------|-------|--------------|
| Administrateur | admin@edusmart.cd | admin123 |

---

## Fonctionnalités principales

### 1. Tableau de bord
- Vue d'ensemble des statistiques : nombre d'étudiants, classes, enseignants, UE
- Graphique des moyennes par classe

### 2. Gestion des Étudiants
- Créer, modifier et supprimer les dossiers des étudiants
- Le **matricule est généré automatiquement** par le système (format : `ETU20260001`)
- Recherche par nom, prénom ou matricule

### 3. Promotions (Classes)
- Créer les classes (L1, L2, L3, M1, M2…)
- Associer des niveaux et années scolaires

### 4. Enseignants
- Gérer les profils des professeurs
- Associer des spécialités

### 5. Unités d'Enseignement (UE)
- Le **code UE est généré automatiquement** par le système (format : `UE20260001`)
- Le gestionnaire n'a pas à saisir manuellement le code
- Associer un enseignant responsable et une promotion
- Définir les coefficients

### 6. Inscriptions
- Inscrire les étudiants dans des classes
- Suivre le statut des inscriptions

### 7. Notes
- Saisir les notes par classe et par période (S1, S2)
- **Sélectionner une classe** pour n'afficher que ses étudiants et matières
- Types d'évaluation : devoir, composition, examen, TP, oral
- Calcul automatique des moyennes pondérées

### 8. Absences
- Enregistrer les absences par classe
- **Sélectionner une classe** pour ne voir que ses étudiants et matières
- Justifier les absences avec un motif
- Comptage automatique des heures d'absence

### 9. Relevés de notes (Bulletins)
- Génération automatique de bulletins en PDF
- Commentaires IA inclus
- Signatures enseignant, directeur, parent

### 10. Analyse IA
- Score de risque par étudiant (0 à 100%)
- Niveaux : Excellent / Bon / À surveiller / En danger
- Recommandations personnalisées
- Prédiction de la moyenne finale

### 11. Gestion des Utilisateurs
- Créer des comptes pour : Administrateur, Professeur, Secrétariat, Étudiant
- Activer/désactiver les comptes

---

## Rôles et accès

| Rôle | Accès |
|------|-------|
| **Administrateur** | Tout |
| **Enseignant** | UE, Notes, Absences, IA |
| **Secrétariat** | Étudiants, Classes, Notes, Absences, Bulletins |
| **Étudiant** | Tableau de bord uniquement |

---

## Codes générés automatiquement

| Entité | Format | Exemple |
|--------|--------|---------|
| Matricule étudiant | `ETU{année}{séquence}` | `ETU20260001` |
| Code UE | `UE{année}{séquence}` | `UE20260002` |

Ces codes sont **attribués automatiquement** par le système. Le gestionnaire n'a pas à les saisir manuellement.

---

## Thème visuel

L'interface utilise un thème **Jaune pâle × Bleu dégradé** :
- Fond général : jaune pâle crème (#FEFDF4)
- En-têtes de page : dégradé bleu (#1E3A8A → #3B82F6)
- Boutons d'action : bleu primaire (#2563EB) ou jaune (#F59E0B)
- Sidebar : bleu marine profond (#1A2B4A)
- En-tête du tableau : bleu pâle (#EFF6FF)

---

## Fichiers importants

| Fichier | Rôle |
|---------|------|
| `main.py` | Point d'entrée de l'application |
| `config.py` | Couleurs, polices, navigation |
| `database/db.py` | Schéma SQLite et initialisation |
| `models/models.py` | Toutes les opérations CRUD |
| `edusmart.db` | Base de données SQLite |
| `lancer.bat` | Lanceur Windows |

---

## Contact & Support

Pour toute question ou signalement de bug, contacter l'équipe EduSmart Solutions.

> **Version** 3.0.0 — Année 2025–2026
