"""
EduSmart IA — Gestion des Absences
En-tête bleu dégradé | Filtrage par classe | Modal avec filtre classe dynamique
"""
import customtkinter as ctk
from datetime import datetime
from config import C, F
from models.models import (get_all_classes, get_etudiants_classe, get_all_matieres,
                            get_absences_classe, enregistrer_absence, justifier_absence)
from views.components import (ELabel, EButton, EOptionMenu, EDivider, ECard,
                               PageHeader, DataTable, EModal, EBadge,
                               r_text, show_toast)


class AbsencesView(ctk.CTkFrame):
    def __init__(self, parent, user):
        super().__init__(parent, fg_color=C["bg"], corner_radius=0)
        self.user = user
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._cls_map = {c["nom"]: c["id"] for c in get_all_classes()}
        self._build()
        # Chargement automatique de la première classe
        self.after(80, self._refresh)

    def _build(self):
        # ── En-tête bleu dégradé ──────────────────────────────
        top = ctk.CTkFrame(self, fg_color=C["gradient_dark"],
                            corner_radius=0, height=76)
        top.grid(row=0, column=0, sticky="ew")
        top.grid_propagate(False)

        # Bande dégradée en bas (simulation gradient)
        strip = ctk.CTkFrame(top, fg_color=C["gradient_light"],
                              corner_radius=0, height=4)
        strip.pack(side="bottom", fill="x")

        inner = ctk.CTkFrame(top, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=28, pady=10)
        PageHeader(inner, "Absences",
                   "Enregistrez et justifiez les absences des étudiants.",
                   btn_label="Enregistrer une absence",
                   btn_icon="+",
                   btn_cmd=self._open_create,
                   dark=True).pack(fill="x")

        # ── Filtre classe ─────────────────────────────────────
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=1, column=0, padx=28, pady=(14, 0), sticky="ew")

        ELabel(bar, "Classe :", style="caption_b",
               color=C["text_sub"]).pack(side="left", padx=(0, 8))
        self._cls_var = ctk.StringVar()
        EOptionMenu(bar, values=list(self._cls_map.keys()) or ["—"],
                    variable=self._cls_var, cmd=self._refresh,
                    width=220).pack(side="left")

        # Badge compteur
        self._count_lbl = ELabel(bar, "", style="caption", color=C["text_muted"])
        self._count_lbl.pack(side="right")

        # ── Tableau ───────────────────────────────────────────
        cols = [("Étudiant", 3), ("Date", 2), ("Matière", 2),
                ("Heures", 1), ("Justifiée", 1), ("Motif", 2), ("Actions", 1)]
        self._table = DataTable(self, cols)
        self._table.grid(row=2, column=0, padx=28, pady=(10, 24), sticky="nsew")

    def _refresh(self, _=None):
        cls_id = self._cls_map.get(self._cls_var.get())
        if not cls_id:
            return
        data = get_absences_classe(cls_id)
        self._count_lbl.configure(
            text=f"{len(data)} absence(s)")

        def justif_renderer(row, cell):
            ok     = row.get("justifiee", 0)
            preset = "success" if ok else "danger"
            EBadge(cell, "Oui" if ok else "Non",
                   preset=preset).pack(pady=8, anchor="w")

        def act(row, cell):
            if not row.get("justifiee"):
                EButton(cell, "Justifier", variant="success",
                        height=30, width=90,
                        cmd=lambda r=row: self._open_justification(r)).pack(
                    pady=6, anchor="w")

        renderers = [
            r_text("etudiant_nom"),
            r_text("date_absence",  color=C["text_sub"]),
            r_text("matiere_nom",   color=C["text_sub"]),
            r_text("nb_heures",     color=C["warning"]),
            justif_renderer,
            r_text("motif",         color=C["text_muted"]),
            act,
        ]
        self._table.render(data, renderers)

    def _open_justification(self, absence):
        dlg   = EModal(self, "Justifier l'absence", width=420, height=280)
        motif = dlg.field("Motif de justification *")
        dlg.actions(
            save_cmd=lambda: [
                justifier_absence(absence["id"], motif.get()),
                show_toast(self, "Absence justifiée avec succès."),
                dlg.destroy(),
                self._refresh()
            ],
            save_label="Justifier",
            save_icon="✓"
        )

    def _open_create(self):
        # Transmet la classe actuellement sélectionnée au modal
        cls_id = self._cls_map.get(self._cls_var.get())
        AbsenceModal(self, on_save=self._refresh,
                     default_classe_id=cls_id,
                     cls_map=self._cls_map)


# ══════════════════════════════════════════════════════════════
#  MODAL ENREGISTRER UNE ABSENCE
# ══════════════════════════════════════════════════════════════
class AbsenceModal(EModal):
    def __init__(self, parent, on_save=None,
                 default_classe_id=None, cls_map=None):
        super().__init__(parent, "Enregistrer une absence",
                         width=520, height=660)
        self._on_save = on_save

        # ── Carte de classe ───────────────────────────────────
        self._cls_map  = cls_map or {c["nom"]: c["id"]
                                     for c in get_all_classes()}
        cls_names = list(self._cls_map.keys()) or ["—"]
        self._cls_widget = self.field("Classe *", values=cls_names)

        # Pré-sélectionner la classe déjà choisie dans la vue
        if default_classe_id:
            for name, cid in self._cls_map.items():
                if cid == default_classe_id:
                    self._cls_widget.set(name)
                    break

        # ── Étudiants filtrés par classe ─────────────────────
        init_cls_id   = self._cls_map.get(self._cls_widget.get())
        etudiants     = get_etudiants_classe(init_cls_id) if init_cls_id else []
        self._etu_map = self._build_etu_map(etudiants)
        self._etu     = self.field("Étudiant *",
                                    values=list(self._etu_map.keys()) or ["—"])

        # ── Matières filtrées par classe ─────────────────────
        matieres      = get_all_matieres(classe_id=init_cls_id) if init_cls_id else get_all_matieres()
        self._mat_map = self._build_mat_map(matieres)
        self._mat     = self.field("Matière",
                                    values=list(self._mat_map.keys()))

        # ── Autres champs ─────────────────────────────────────
        self._date   = self.field("Date (AAAA-MM-JJ) *",
                                   default=datetime.now().strftime("%Y-%m-%d"))
        self._hdeb   = self.field("Heure début",  default="08:00")
        self._hfin   = self.field("Heure fin",    default="10:00")
        self._heures = self.field("Nombre d'heures *", default="2")
        self._motif  = self.field("Motif (laisser vide si non justifiée)")

        # Liaison dynamique : changement de classe → mise à jour listes
        self._cls_widget.configure(command=self._on_classe_change)

        self.actions(self._save)

    # ── Helpers ───────────────────────────────────────────────
    @staticmethod
    def _build_etu_map(etudiants):
        return {
            f"{e['matricule']} — {e['nom']} {e['prenom']}": e["id"]
            for e in etudiants
        }

    @staticmethod
    def _build_mat_map(matieres):
        d = {"— Aucune —": None}
        d.update({f"{m['code']} — {m['nom']}": m["id"] for m in matieres})
        return d

    def _on_classe_change(self, cls_name):
        cls_id = self._cls_map.get(cls_name)

        # Mise à jour étudiants
        etudiants     = get_etudiants_classe(cls_id) if cls_id else []
        self._etu_map = self._build_etu_map(etudiants)
        new_etu       = list(self._etu_map.keys()) or ["—"]
        self._etu.configure(values=new_etu)
        self._etu.set(new_etu[0])

        # Mise à jour matières
        matieres      = get_all_matieres(classe_id=cls_id) if cls_id else []
        self._mat_map = self._build_mat_map(matieres)
        new_mat       = list(self._mat_map.keys())
        self._mat.configure(values=new_mat)
        self._mat.set(new_mat[0])

    def _save(self):
        etu_id = self._etu_map.get(self._etu.get())
        mat_id = self._mat_map.get(self._mat.get())
        date   = self._date.get().strip()

        try:
            heures = float(self._heures.get())
        except ValueError:
            show_toast(self, "Le nombre d'heures doit être un nombre.",
                       success=False)
            return

        if not etu_id or not date:
            show_toast(self,
                       "Veuillez sélectionner un étudiant et indiquer la date.",
                       success=False)
            return

        motif     = self._motif.get().strip()
        justifiee = 1 if motif else 0

        ok, msg = enregistrer_absence(
            etu_id, mat_id, date,
            self._hdeb.get(), self._hfin.get(),
            heures, justifiee, motif
        )
        if ok:
            show_toast(self, "Absence enregistrée avec succès.")
            if self._on_save:
                self._on_save()
            self.after(800, self.destroy)
        else:
            show_toast(self, f"Erreur : {msg}", success=False)
