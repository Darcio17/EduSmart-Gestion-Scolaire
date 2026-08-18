# EduSmart — Documentation Technique du Code

## Architecture générale

```
EduSmart_v3/
├── main.py                    # Point d'entrée
├── config.py                  # Constantes globales (couleurs, polices, navigation)
├── database/
│   └── db.py                  # Connexion SQLite + schéma des tables
├── models/
│   └── models.py              # Couche données : toutes les fonctions CRUD
├── ai_module/
│   └── ai_engine.py           # Module intelligence artificielle
├── utils/
│   └── bulletin_generator.py  # Génération PDF avec ReportLab
├── views/
│   ├── components.py          # Composants UI réutilisables
│   ├── home_view.py           # Page d'accueil (avant connexion)
│   ├── login_view.py          # Formulaire de connexion
│   ├── splash_view.py         # Écrans de chargement animés
│   ├── main_window.py         # Fenêtre principale + sidebar
│   ├── dashboard_view.py      # Tableau de bord
│   ├── etudiants_view.py      # Gestion étudiants
│   ├── classes_view.py        # Gestion promotions
│   ├── enseignants_view.py    # Gestion enseignants
│   ├── matieres_view.py       # Gestion UE (Unités d'Enseignement)
│   ├── inscriptions_view.py   # Inscriptions
│   ├── notes_view.py          # Saisie des notes
│   ├── absences_view.py       # Gestion des absences
│   ├── bulletins_view.py      # Relevés de notes PDF
│   ├── ia_view.py             # Analyse IA & Prédictions
│   └── utilisateurs_view.py   # Gestion des comptes utilisateurs
└── edusmart.db                # Base de données SQLite
```

---

## 1. `config.py` — Système de design

Contient toutes les **constantes visuelles** de l'application.

### Palette de couleurs `C`
```python
C["bg"]             # Fond global : jaune pâle #FEFDF4
C["gradient_dark"]  # Début dégradé en-tête : bleu foncé #1E3A8A
C["gradient_light"] # Fin dégradé en-tête : bleu clair #3B82F6
C["primary"]        # Bleu principal : #2563EB
C["yellow"]         # Jaune accent : #F59E0B
C["yellow_pale"]    # Fond jaune très pâle : #FFFBEB
C["sidebar_bg"]     # Sidebar bleu marine : #1A2B4A
```

### Typographie `F`
```python
F["h1"]      # Segoe UI 22pt Bold — titres principaux
F["h2"]      # Segoe UI 16pt Bold — titres de section
F["body"]    # Segoe UI 11pt — texte courant
F["caption"] # Segoe UI 9pt — sous-titres, labels
```

### Navigation `NAV`
Liste de sections et items avec les rôles autorisés :
```python
NAV = [
    ("SECTION", [
        ("Label", "icone", "clé_vue", ["admin", "enseignant"]),
    ]),
]
```

---

## 2. `database/db.py` — Base de données

### Tables SQLite

| Table | Description | Clés étrangères |
|-------|-------------|-----------------|
| `utilisateurs` | Comptes utilisateurs avec rôle | — |
| `classes` | Promotions (L1, M2…) | — |
| `enseignants` | Profils professeurs | — |
| `matieres` | UE avec code auto-généré | enseignants, classes |
| `etudiants` | Dossiers étudiants avec matricule | — |
| `inscriptions` | Liaison étudiant ↔ classe | etudiants, classes |
| `notes` | Notes 0-20 par matière | etudiants, matieres |
| `absences` | Absences avec justification | etudiants, matieres |
| `bulletins` | Cache des bulletins générés | etudiants, classes |

### Fonctions clés
```python
get_connection()   # Retourne une connexion SQLite avec row_factory
hash_password(pwd) # Hachage SHA-256 des mots de passe
init_db()          # Crée les tables + données initiales
```

---

## 3. `models/models.py` — Couche données (CRUD)

### Fonctions par entité

#### Étudiants
```python
get_all_etudiants(search="", classe_id=None)  # Liste avec filtre optionnel
get_etudiant(etudiant_id)                      # Un seul étudiant
create_etudiant(matricule, nom, ...)           # Créer
update_etudiant(eid, matricule, nom, ...)      # Modifier
delete_etudiant(eid)                           # Supprimer
generate_matricule()                           # Génère ETU{année}{séquence}
```

#### UE (Matières)
```python
get_all_matieres(search="", classe_id=None)    # Liste avec filtre
create_matiere(nom, code, coefficient, ...)    # Créer
update_matiere(mid, nom, code, ...)            # Modifier
delete_matiere(mid)                            # Supprimer
generate_code_ue()                             # Génère UE{année}{séquence}
```

#### Notes
```python
saisir_note(etudiant_id, matiere_id, valeur, type, periode, commentaire)
get_notes_classe(classe_id, periode=None)      # Notes d'une classe
get_notes_etudiant(etudiant_id, periode=None)  # Notes d'un étudiant
calculer_moyenne_etudiant(etudiant_id, periode)# Moyenne pondérée
delete_note(note_id)
```

#### Absences
```python
enregistrer_absence(etudiant_id, matiere_id, date, h_debut, h_fin, nb_h, justifiee, motif)
get_absences_classe(classe_id)                 # Absences d'une classe
get_absences_etudiant(etudiant_id)             # Absences d'un étudiant
justifier_absence(absence_id, motif)           # Marquer justifiée
get_total_absences(etudiant_id)                # Total heures d'absence
```

#### Inscriptions
```python
inscrire_etudiant(etudiant_id, classe_id, annee_scolaire)
get_etudiants_classe(classe_id)                # Étudiants d'une classe
get_classes_etudiant(etudiant_id)              # Classes d'un étudiant
```

---

## 4. `views/components.py` — Composants UI

### Widgets de base

| Composant | Description | Paramètres clés |
|-----------|-------------|-----------------|
| `ELabel` | Label stylé | `style`, `color` |
| `EEntry` | Champ de saisie | `placeholder`, `show` |
| `EOptionMenu` | Menu déroulant | `values`, `variable`, `cmd` |
| `EButton` | Bouton multi-variante | `variant`, `icon`, `cmd` |
| `EBadge` | Pastille colorée | `preset` |
| `ECard` | Carte blanche avec accent | `accent` |
| `EDivider` | Séparateur horizontal | `color` |

### Variantes de `EButton`
```python
variant="primary"  # Bleu #2563EB (action principale)
variant="yellow"   # Jaune #F59E0B (action sur fond sombre)
variant="outline"  # Transparent avec bordure bleue
variant="ghost"    # Fond léger (annuler)
variant="danger"   # Rouge (supprimer)
variant="success"  # Vert (valider)
variant="muted"    # Gris clair
```

### Presets de `EBadge`
```python
preset="primary"   # Bleu
preset="success"   # Vert
preset="danger"    # Rouge
preset="warning"   # Orange
preset="yellow"    # Jaune/or
preset="purple"    # Violet
preset="muted"     # Gris
```

### Composants complexes

#### `PageHeader`
```python
PageHeader(
    parent, "Titre", "Sous-titre",
    btn_label="Nouveau",
    btn_icon="+",
    btn_cmd=callback,
    dark=True   # Texte blanc pour fond sombre (en-têtes bleus)
)
```

#### `DataTable`
```python
cols = [("Colonne", weight), ...]
table = DataTable(parent, cols)

# Renderers : fonctions (row_dict, cell_frame) -> None
renderers = [
    r_text("champ"),              # Texte simple
    r_text("champ", color=C["primary"], bold=True),  # Texte stylé
    r_badge("champ", {"val": "preset"}),  # Badge
    r_note("valeur"),             # Badge note (/20)
    ma_fonction_custom,           # Renderer custom
]
table.render(data_list, renderers)
```

#### `EModal`
```python
modal = EModal(parent, "Titre", width=500, height=600)
champ1 = modal.field("Label *")                      # Entrée texte
champ2 = modal.field("Label", values=["A","B"])      # Menu déroulant
champ3 = modal.field("Label", default="valeur")      # Avec valeur initiale
modal.actions(save_callback, save_label="Sauvegarder")
```

---

## 5. `ai_module/ai_engine.py` — Intelligence Artificielle

### Calcul du score de risque
```python
score = score_moyenne (40%) + score_absences (40%) + score_notes (10%)
```

| Score | Niveau | Couleur |
|-------|--------|---------|
| < 0.25 | Excellent | Vert |
| 0.25–0.45 | Bon | Vert clair |
| 0.45–0.65 | À surveiller | Orange |
| ≥ 0.65 | En danger | Rouge |

### Fonctions principales
```python
analyser_etudiant(etudiant_id, classe_id)  # Analyse individuelle
analyser_classe(classe_id)                  # Analyse globale
predire_moyenne_finale(etudiant_id)         # Prédiction
identifier_matieres_faibles(etudiant_id)    # Matières à risque
```

---

## 6. Structure d'une Vue

Chaque vue suit le même pattern :
```python
class MaView(ctk.CTkFrame):
    def __init__(self, parent, user):
        super().__init__(parent, fg_color=C["bg"], corner_radius=0)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)  # Ligne du tableau extensible
        self._build()
        self.after(80, self._refresh)  # Chargement auto initial

    def _build(self):
        # row=0 : En-tête bleu dégradé
        top = ctk.CTkFrame(self, fg_color=C["gradient_dark"], height=76, ...)
        # row=1 : Filtres / toolbar
        # row=2 : DataTable

    def _refresh(self, _=None):
        # Recharger les données depuis la BDD
        data = get_data_from_db()
        self._table.render(data, renderers)
```

---

## 7. Flux de navigation

```
HomeView (accueil)
    └─ [Bouton "Accéder"] → LoginPage
            └─ [Authentification OK] → LoadingScreen (animation)
                    └─ [Fin chargement] → MainWindow
                            ├─ Dashboard
                            ├─ Étudiants
                            ├─ ... (selon rôle)
                            └─ [Déconnexion] → HomeView
```

---

## 8. Ajout d'une nouvelle vue

1. Créer `views/ma_vue.py` en suivant la structure ci-dessus
2. Ajouter dans `config.py` sous `NAV` :
   ```python
   ("Mon Label", "icone", "ma_vue", ["admin"]),
   ```
3. Ajouter dans `views/main_window.py` dans `_load_view()` :
   ```python
   elif key == "ma_vue":
       from views.ma_vue import MaView
       return MaView(self._content, self.user)
   ```
4. Ajouter dans `_PAGE_TITLES` :
   ```python
   "ma_vue": "Mon titre de page",
   ```

---

## 9. Sécurité

- Mots de passe hachés en **SHA-256** avant stockage
- Contrôle d'accès par **rôle** sur chaque élément de navigation
- Validation des entrées côté formulaire avant insertion BDD
- Pas de SQL dynamique exposé : paramètres toujours passés en `?` (SQLite prepared statements)

---

> **Version** 3.0.0 — EduSmart Solutions — 2025–2026
