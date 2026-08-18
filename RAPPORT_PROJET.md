# Rapport de Projet — EduSmart Université

**Système de Gestion Universitaire Intelligent**

| | |
|---|---|
| **Version** | 3.0.0 |
| **Éditeur** | Darcy Massengo.inc |
| **Type** | Application de bureau (desktop), Windows |
| **Date du rapport** | 02 juillet 2026 |

---

## Sommaire

1. [Présentation du projet](#1-présentation-du-projet)
2. [Architecture générale](#2-architecture-générale)
3. [Diagramme de classes](#3-diagramme-de-classes)
4. [Diagrammes de séquence](#4-diagrammes-de-séquence)
5. [Diagramme d'activité](#5-diagramme-dactivité)
6. [Diagramme d'état-transition](#6-diagramme-détat-transition)
7. [Diagramme de déploiement](#7-diagramme-de-déploiement)
8. [Conclusion et perspectives](#8-conclusion-et-perspectives)

---

## 1. Présentation du projet

**EduSmart Université** est une application de bureau destinée à la gestion académique d'un
établissement universitaire (licence/master). Elle centralise la gestion des étudiants,
enseignants, promotions, unités d'enseignement, notes, absences et bulletins, et intègre un
**module d'intelligence artificielle** qui évalue en continu le risque d'échec scolaire de
chaque étudiant à partir de ses résultats et de son assiduité.

### 1.1 Objectifs

- Digitaliser la gestion administrative et pédagogique d'un établissement.
- Automatiser la génération des relevés de notes (bulletins PDF).
- Détecter précocement les étudiants en difficulté grâce à un scoring IA multi-critères.
- Fournir une interface unique adaptée à quatre profils utilisateurs : **Administrateur**,
  **Secrétariat académique (scolarité)**, **Enseignant**, **Étudiant**.

### 1.2 Périmètre fonctionnel

| Module | Description |
|---|---|
| Authentification | Connexion par email / mot de passe, contrôle d'accès par rôle |
| Étudiants | Fiche étudiant, matricule auto-généré, photo |
| Promotions (Classes) | Regroupement des étudiants par niveau et année académique |
| Enseignants | Fiche enseignant, spécialité |
| Unités d'enseignement (Matières) | Rattachées à une classe et un enseignant, coefficient |
| Inscriptions | Rattachement étudiant ↔ classe pour une année donnée |
| Notes | Saisie des notes par évaluation et par période |
| Absences | Enregistrement, justification, cumul d'heures |
| Bulletins | Génération PDF avec moyenne, appréciation et analyse IA |
| Intelligence artificielle | Score de risque, recommandations, prédiction de moyenne finale |

### 1.3 Environnement technique

| Composant | Technologie |
|---|---|
| Langage | Python 3.13 |
| Interface graphique | CustomTkinter (Tkinter) |
| Base de données | SQLite 3 (fichier local, sans serveur) |
| Génération PDF | ReportLab |
| Calcul du score IA | NumPy |
| Packaging | PyInstaller (exécutable autonome) |
| Installateur | Inno Setup 6 |

---

## 2. Architecture générale

L'application suit une **architecture en couches** (présentation / métier / données), sans
serveur ni base de données distante — toutes les données résident sur le poste de
l'utilisateur.

```
EduSmart_v3/
├── main.py                    Point d'entrée (initialise la BD, lance la fenêtre principale)
├── config.py                  Constantes globales (design, navigation, chemins de données)
├── database/db.py             Connexion SQLite + schéma des tables
├── models/models.py           Couche données : fonctions CRUD pour toutes les entités
├── ai_module/ai_engine.py     Moteur d'intelligence artificielle (scoring de risque)
├── utils/bulletin_generator.py Génération des bulletins PDF (ReportLab)
└── views/                     Couche présentation (CustomTkinter), une vue par module
```

**Couche présentation (`views/`)** — fenêtres et composants graphiques ; ne contient aucune
logique métier, délègue systématiquement à `models/` et `ai_module/`.

**Couche métier (`models/`, `ai_module/`, `utils/`)** — règles de gestion, calculs de
moyennes, scoring IA, mise en forme des bulletins.

**Couche données (`database/db.py`)** — accès SQLite, schéma relationnel, hachage des mots
de passe (SHA-256).

Depuis la correction du bug d'installation (accès en lecture seule sous `Program Files`),
la base `edusmart.db` et les bulletins PDF générés sont stockés dans un dossier utilisateur
inscriptible : `%LOCALAPPDATA%\EduSmart Université\` — voir §7.

---

## 3. Diagramme de classes

Le diagramme ci-dessous présente le **modèle de domaine** (entités persistées, tirées du
schéma SQLite de `database/db.py`) ainsi que les **services applicatifs** qui les manipulent.
Le code étant organisé de façon procédurale (fonctions dans `models.py`), les services sont
représentés comme des façades logiques regroupant les fonctions par domaine.

```mermaid
classDiagram
    class Utilisateur {
        +int id
        +string nom
        +string prenom
        +string email
        +string mot_de_passe
        +string role
        +bool actif
        +datetime date_creation
    }

    class Etudiant {
        +int id
        +int user_id
        +string matricule
        +string nom
        +string prenom
        +date date_naissance
        +string lieu_naissance
        +string sexe
        +string email
        +string telephone
        +string adresse
        +string photo
        +datetime date_inscription
    }

    class Enseignant {
        +int id
        +int user_id
        +string nom
        +string prenom
        +string email
        +string telephone
        +string specialite
        +date date_embauche
    }

    class Classe {
        +int id
        +string nom
        +string niveau
        +string annee_scolaire
        +string description
    }

    class Matiere {
        +int id
        +string nom
        +string code
        +float coefficient
        +string description
    }

    class Inscription {
        +int id
        +string annee_scolaire
        +datetime date_inscription
        +string statut
    }

    class Note {
        +int id
        +float valeur
        +string type_evaluation
        +string periode
        +string commentaire
        +datetime date_saisie
    }

    class Absence {
        +int id
        +date date_absence
        +string heure_debut
        +string heure_fin
        +float nb_heures
        +bool justifiee
        +string motif
    }

    class Bulletin {
        +int id
        +string periode
        +string annee_scolaire
        +float moyenne_generale
        +int rang
        +string appreciation
        +string commentaire_ia
        +datetime date_generation
    }

    class GestionnaireBD {
        <<service>>
        +get_connection() Connection
        +init_database() void
        +hash_password(pwd) string
    }

    class ServiceUtilisateurs {
        <<service>>
        +authenticate(email, pwd) Utilisateur
        +create_user(...) void
        +update_user(...) void
        +delete_user(id) void
    }

    class ServiceScolarite {
        <<service>>
        +create_etudiant(...) void
        +inscrire_etudiant(eid, cid, annee) void
        +saisir_note(...) void
        +enregistrer_absence(...) void
        +calculer_moyenne_etudiant(eid, periode) float
    }

    class MoteurIA {
        <<service>>
        +analyser_etudiant(eid, moyenne, absences, notes) dict
        +analyser_classe(donnees) dict
        +predire_moyenne_finale(notes, periode) float
        +identifier_matieres_faibles(notes, seuil) list
    }

    class GenerateurBulletin {
        <<service>>
        +generer_bulletin(eid, cid, periode, annee) tuple
    }

    Utilisateur "1" --> "0..1" Etudiant : compte de
    Utilisateur "1" --> "0..1" Enseignant : compte de
    Etudiant "1" --> "*" Inscription
    Classe "1" --> "*" Inscription
    Classe "1" --> "*" Matiere
    Enseignant "1" --> "*" Matiere : enseigne
    Etudiant "1" --> "*" Note
    Matiere "1" --> "*" Note
    Enseignant "0..1" --> "*" Note : saisit
    Etudiant "1" --> "*" Absence
    Matiere "0..1" --> "*" Absence
    Etudiant "1" --> "*" Bulletin
    Classe "1" --> "*" Bulletin

    ServiceUtilisateurs ..> Utilisateur : gère
    ServiceUtilisateurs ..> GestionnaireBD : utilise
    ServiceScolarite ..> Etudiant : gère
    ServiceScolarite ..> Inscription : gère
    ServiceScolarite ..> Note : gère
    ServiceScolarite ..> Absence : gère
    ServiceScolarite ..> GestionnaireBD : utilise
    GenerateurBulletin ..> ServiceScolarite : lit les données
    GenerateurBulletin ..> MoteurIA : demande l'analyse
    GenerateurBulletin ..> Bulletin : produit
```

**Lecture du diagramme** : un `Utilisateur` peut avoir un compte lié à une fiche `Etudiant`
ou `Enseignant` (relation optionnelle 0..1, selon le rôle). Une `Classe` regroupe des
`Etudiant` via `Inscription` et des `Matiere` qu'elle propose ; chaque `Matiere` est portée
par un `Enseignant`. Les `Note` et `Absence` relient un `Etudiant` à une `Matiere`. Le
`GenerateurBulletin` orchestre la lecture des données scolaires et sollicite le `MoteurIA`
pour produire un `Bulletin` (PDF + enregistrement en base).

---

## 4. Diagrammes de séquence

### 4.1 Authentification

```mermaid
sequenceDiagram
    actor U as Utilisateur
    participant LP as LoginPage (view)
    participant M as models.authenticate()
    participant DB as SQLite (edusmart.db)
    participant HW as HomeView / MainWindow

    U->>LP: Saisit email + mot de passe
    U->>LP: Clique "Se connecter"
    LP->>LP: Valide les champs (non vides)
    LP->>M: authenticate(email, mot_de_passe)
    M->>M: hash_password(mot_de_passe)
    M->>DB: SELECT * FROM utilisateurs WHERE email=? AND mot_de_passe=? AND actif=1
    DB-->>M: ligne utilisateur ou aucune ligne
    M-->>LP: dict utilisateur | None

    alt Identifiants valides
        LP->>HW: on_success(utilisateur)
        HW->>HW: Construit la sidebar / navigation selon le rôle
        HW-->>U: Affiche le tableau de bord
    else Identifiants invalides
        LP-->>U: Affiche un message d'erreur ("Email ou mot de passe incorrect")
    end
```

### 4.2 Génération d'un bulletin PDF

```mermaid
sequenceDiagram
    actor U as Utilisateur (admin/scolarité)
    participant BV as BulletinsView
    participant BG as bulletin_generator.generer_bulletin()
    participant MD as models (données scolaires)
    participant AI as ai_engine.analyser_etudiant()
    participant PDF as ReportLab (SimpleDocTemplate)
    participant FS as Système de fichiers (%LOCALAPPDATA%)

    U->>BV: Sélectionne classe + période, clique "Générer tous les bulletins"
    loop Pour chaque étudiant de la classe
        BV->>BG: generer_bulletin(etudiant_id, classe_id, periode, annee)
        BG->>MD: get_etudiant / get_notes_etudiant / get_absences_etudiant
        MD-->>BG: notes, absences, infos étudiant
        BG->>MD: calculer_moyenne_etudiant(etudiant_id, periode)
        MD-->>BG: moyenne_generale
        BG->>AI: analyser_etudiant(id, moyenne, absences, nb_notes)
        AI-->>BG: {niveau_risque, score, recommandations, commentaire_ia}
        BG->>PDF: construit le document (en-tête, notes, synthèse, analyse IA)
        PDF->>FS: écrit bulletin_<matricule>_<periode>.pdf
        BG-->>BV: (True, chemin_pdf)
    end
    BV-->>U: Affiche "N bulletin(s) généré(s)" + ouvre le dossier bulletins
```

---

## 5. Diagramme d'activité

Processus **"Génération des bulletins d'une classe"**, vu comme un enchaînement d'activités
et de décisions (complète la vue dynamique du §4.2 par une vue orientée flux de contrôle).

```mermaid
flowchart TD
    Start([Début]) --> Select[Sélectionner classe, période, année scolaire]
    Select --> List[Charger la liste des étudiants inscrits]
    List --> Loop{Étudiant suivant ?}

    Loop -- oui --> HasNotes{Notes saisies\npour la période ?}
    HasNotes -- non --> Skip[Ignorer / signaler "aucune note"]
    Skip --> Loop

    HasNotes -- oui --> Calc[Calculer la moyenne générale]
    Calc --> Absences[Cumuler les absences justifiées / injustifiées]
    Absences --> IA[Calculer le score de risque IA\net générer les recommandations]
    IA --> Build[Construire le document PDF]
    Build --> Write{Écriture du fichier\nréussie ?}

    Write -- non --> LogErr[Enregistrer l'échec pour cet étudiant]
    LogErr --> Loop
    Write -- oui --> Count[Incrémenter le compteur de succès]
    Count --> Loop

    Loop -- non, tous traités --> Summary[Afficher le résumé\n« N bulletins générés »]
    Summary --> Open[Ouvrir le dossier des bulletins]
    Open --> End([Fin])
```

---

## 6. Diagramme d'état-transition

L'entité la plus dynamique du système est le **profil de risque IA d'un étudiant**, recalculé
à chaque nouvel événement scolaire (saisie de note, enregistrement d'une absence, ouverture du
module d'analyse). Le score (0 à 1) combiné aux seuils définis dans `ai_engine.py` détermine
l'état courant.

```mermaid
stateDiagram-v2
    [*] --> Excellent : Première évaluation IA (score < 0.25)

    Excellent --> Bon : Score ∈ [0.25, 0.45)
    Bon --> Excellent : Score < 0.25

    Bon --> ASurveiller : Score ∈ [0.45, 0.65)
    ASurveiller --> Bon : Score < 0.45

    ASurveiller --> EnDanger : Score ≥ 0.65 (AI_RISK_THRESHOLD)
    EnDanger --> ASurveiller : Score < 0.65

    EnDanger --> EnDanger : Nouvelle dégradation\n(déclenche alerte "convocation")

    state Excellent {
        [*] --> ExcellentActif
        ExcellentActif : Recommandations : consolidation, concours
    }
    state Bon {
        [*] --> BonActif
        BonActif : Recommandations : révisions ciblées
    }
    state ASurveiller {
        [*] --> SurveillerActif
        SurveillerActif : Recommandations : accompagnement personnalisé
    }
    state EnDanger {
        [*] --> DangerActif
        DangerActif : Recommandations : tutorat, entretien parents/étudiant
    }

    note right of EnDanger
        en_danger = true dès que
        score ≥ AI_RISK_THRESHOLD (0.65)
        → mis en avant dans le
        module "Analyse & Prédictions"
    end note
```

**Événements déclencheurs de recalcul** : saisie/suppression d'une note (`saisir_note`,
`delete_note`), enregistrement ou justification d'une absence (`enregistrer_absence`,
`justifier_absence`), génération d'un bulletin, ou consultation manuelle du module IA
(`ia_view.py`). Le score n'est pas stocké de façon permanente : il est **recalculé à la
demande** à partir des données courantes (moyenne, cumul d'absences, nombre de notes).

---

## 7. Diagramme de déploiement

EduSmart Université est une **application de bureau autonome** : aucun serveur applicatif ni
base de données distante. La chaîne va du poste de développement (compilation) au poste de
l'utilisateur final (exécution).

```mermaid
flowchart TB
    subgraph DEV["Nœud : Poste de développement / build"]
        direction TB
        SRC["Code source Python\n(views, models, ai_module, database)"]
        PYI["PyInstaller\n(edusmart.spec)"]
        ISS["Inno Setup 6\n(setup_edusmart.iss)"]
        SRC --> PYI
        PYI --> ISS
        ISS --> SETUP["EduSmart_Setup_v3.0.exe"]
    end

    subgraph CLIENT["Nœud : Poste utilisateur (Windows 10/11 64-bit)"]
        direction TB

        subgraph PF["C:\\Program Files\\EduSmart Université  (lecture seule)"]
            EXE["EduSmart.exe\n(bootloader PyInstaller)"]
            LIBS["_internal/\nCustomTkinter, ReportLab,\nNumPy, Tcl/Tk, SQLite3"]
        end

        subgraph LAD["%LOCALAPPDATA%\\EduSmart Université  (écriture utilisateur)"]
            DBFILE[("edusmart.db\n(SQLite, fichier unique)")]
            BULL["bulletins/\n*.pdf générés"]
        end

        EXE --> LIBS
        EXE -->|"lit / écrit via sqlite3"| DBFILE
        EXE -->|"génère (ReportLab)"| BULL
    end

    SETUP -->|"installation\n(privilèges admin)"| PF
    CLIENT -.->|"aucune connexion réseau requise\n(fonctionnement 100% hors-ligne)"| CLIENT
```

**Points clés** :

- **Aucun réseau** : l'application fonctionne entièrement hors-ligne, la base SQLite étant un
  simple fichier local — pas de serveur de base de données à administrer.
- **Séparation code / données** : les binaires (`EduSmart.exe`, bibliothèques) résident dans
  `Program Files`, en lecture seule pour un utilisateur standard ; les données modifiables
  (base SQLite, bulletins PDF générés) résident dans le profil utilisateur
  (`%LOCALAPPDATA%`), ce qui évite les erreurs d'écriture (*cf.* correctif appliqué en
  juillet 2026 suite à l'erreur `attempt to write a readonly database`).
- **Poste unique** : chaque installation est indépendante ; il n'y a pas de synchronisation
  multi-poste dans la version actuelle (piste d'évolution, voir §8).

---

## 8. Conclusion et perspectives

EduSmart Université propose une solution de gestion académique complète et autonome,
structurée en couches claires (présentation / métier / données), avec un module
d'intelligence artificielle simple mais efficace pour la détection précoce des étudiants à
risque. L'architecture 100% locale (SQLite + exécutable autonome) simplifie le déploiement
sur un poste isolé mais limite le travail collaboratif multi-utilisateurs simultané.

### Pistes d'évolution

- **Base de données partagée** : migrer vers un serveur (PostgreSQL/MySQL) accessible en
  réseau local pour permettre plusieurs postes (scolarité, enseignants) simultanément.
- **Historisation du score IA** : conserver l'évolution du score de risque dans le temps
  (table dédiée) plutôt que le recalculer à la demande, pour tracer les tendances.
- **Authentification renforcée** : hachage SHA-256 actuel à faire évoluer vers un algorithme
  à salage (ex. bcrypt/argon2) pour une meilleure résistance aux attaques hors-ligne.
- **Portail étudiant en ligne** : exposer une API pour consultation à distance des notes et
  bulletins par les étudiants (rôle `etudiant` déjà présent dans le modèle de rôles).

---

*Rapport généré à partir de l'analyse du code source du projet EduSmart Université v3.0.0 —
diagrammes UML au format Mermaid (compatibles GitHub, VS Code, GitLab, et export PDF).*
