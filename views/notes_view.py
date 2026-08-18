"""
EduSmart IA — Gestion des Notes
En-tête bleu dégradé | Modal avec filtre classe dynamique
"""
import customtkinter as ctk
from config import C, F
from models.models import (get_all_classes, get_etudiants_classe,
                            get_all_matieres, get_all_etudiants,
                            saisir_note, get_notes_classe, delete_note)
from views.components import (ELabel, EButton, EOptionMenu, EDivider, PageHeader,
                               DataTable, EModal, EBadge, r_text, r_note,
                               show_toast, show_confirm)


class NotesView(ctk.CTkFrame):
    def __init__(self, parent, user):
        super().__init__(parent, fg_color=C["bg"], corner_radius=0)
        self.user = user
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._cls_map = {c["nom"]: c["id"] for c in get_all_classes()}
        self._build()
        self.after(80, self._refresh)

    def _build(self):
        # ── En-tête bleu dégradé ──────────────────────────────
        top = ctk.CTkFrame(self, fg_color=C["gradient_dark"],
                            corner_radius=0, height=76)
        top.grid(row=0, column=0, sticky="ew")
        top.grid_propagate(False)

        strip = ctk.CTkFrame(top, fg_color=C["gradient_light"],
                              corner_radius=0, height=4)
        strip.pack(side="bottom", fill="x")

        inner = ctk.CTkFrame(top, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=28, pady=10)
        PageHeader(inner, "Notes",
                   "Saisir et consulter les notes par classe et par période.",
                   btn_label="Saisir une note",
                   btn_icon="+",
                   btn_cmd=self._open_create,
                   dark=True).pack(fill="x")

        # ── Filtres ───────────────────────────────────────────
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=1, column=0, padx=28, pady=(14, 0), sticky="ew")

        ELabel(bar, "Classe :", style="caption_b",
               color=C["text_sub"]).pack(side="left", padx=(0, 8))
        self._cls_var = ctk.StringVar()
        EOptionMenu(bar, values=list(self._cls_map.keys()) or ["—"],
                    variable=self._cls_var, cmd=self._refresh,
                    width=200).pack(side="left", padx=(0, 24))

        ELabel(bar, "Période :", style="caption_b",
               color=C["text_sub"]).pack(side="left", padx=(0, 8))
        self._per_var = ctk.StringVar(value="S1")
        EOptionMenu(bar, values=["S1", "S2", "Annuel"],
                    variable=self._per_var, cmd=self._refresh,
                    width=110).pack(side="left")

        self._count_lbl = ELabel(bar, "", style="caption", color=C["text_muted"])
        self._count_lbl.pack(side="right")

        # ── Tableau ───────────────────────────────────────────
        cols = [("Matricule", 1), ("Étudiant", 3), ("Matière", 2),
                ("Type", 1), ("Période", 1), ("Note /20", 1), ("Actions", 1)]
        self._table = DataTable(self, cols)
        self._table.grid(row=2, column=0, padx=28, pady=(10, 24), sticky="nsew")

    def _refresh(self, _=None):
        cls_id  = self._cls_map.get(self._cls_var.get())
        periode = self._per_var.get()
        if not cls_id:
            return
        data = get_notes_classe(cls_id, None if periode == "Annuel" else periode)
        self._count_lbl.configure(text=f"{len(data)} note(s)")

        def act(row, cell):
            EButton(cell, "", icon="✕", variant="danger", height=30, width=34,
                    cmd=lambda r=row: show_confirm(
                        self, "Supprimer la note",
                        f"Supprimer la note {r['valeur']}/20 ?",
                        on_yes=lambda: [delete_note(r["id"]),
                                        show_toast(self, "Note supprimée."),
                                        self._refresh()]
                    )).pack(pady=6, anchor="w")

        def note_renderer(row, cell):
            val    = row.get("valeur", 0) or 0
            preset = "success" if val >= 10 else "danger"
            EBadge(cell, f"{val} / 20", preset=preset).pack(pady=8, anchor="w")

        renderers = [
            r_text("matricule",    color=C["text_muted"]),
            r_text("etudiant_nom"),
            r_text("matiere_nom",  color=C["text_sub"]),
            r_text("type_evaluation"),
            r_text("periode"),
            note_renderer,
            act,
        ]
        self._table.render(data, renderers)

    def _open_create(self):
        cls_id = self._cls_map.get(self._cls_var.get())
        NoteModal(self, on_save=self._refresh,
                  default_classe_id=cls_id,
                  cls_map=self._cls_map)


# ══════════════════════════════════════════════════════════════
#  MODAL SAISIR UNE NOTE
# ══════════════════════════════════════════════════════════════
class NoteModal(EModal):
    def __init__(self, parent, on_save=None,
                 default_classe_id=None, cls_map=None):
        super().__init__(parent, "Saisir une note", width=520, height=620)
        self._on_save = on_save

        # ── Classe ────────────────────────────────────────────
        self._cls_map  = cls_map or {c["nom"]: c["id"]
                                     for c in get_all_classes()}
        cls_names      = list(self._cls_map.keys()) or ["—"]
        self._cls_widget = self.field("Classe *", values=cls_names)

        if default_classe_id:
            for name, cid in self._cls_map.items():
                if cid == default_classe_id:
                    self._cls_widget.set(name)
                    break

        # ── Étudiants filtrés ─────────────────────────────────
        init_cls_id   = self._cls_map.get(self._cls_widget.get())
        etudiants     = get_etudiants_classe(init_cls_id) if init_cls_id else get_all_etudiants()
        self._etu_map = self._build_etu_map(etudiants)
        self._etu     = self.field("Étudiant *",
                                    values=list(self._etu_map.keys()) or ["—"])

        # ── Matières filtrées ─────────────────────────────────
        matieres      = get_all_matieres(classe_id=init_cls_id) if init_cls_id else get_all_matieres()
        self._mat_map = {f"{m['code']} — {m['nom']}": m["id"] for m in matieres}
        self._mat     = self.field("Matière *",
                                    values=list(self._mat_map.keys()) or ["—"])

        # ── Autres champs ─────────────────────────────────────
        self._val  = self.field("Note (0 – 20) *")
        self._type = self.field("Type d'évaluation",
                                 values=["devoir", "composition", "examen", "TP", "oral"])
        self._per  = self.field("Période", values=["S1", "S2"])
        self._com  = self.field("Commentaire (optionnel)")

        # Liaison dynamique
        self._cls_widget.configure(command=self._on_classe_change)

        self.actions(self._save, save_label="Enregistrer la note")

    @staticmethod
    def _build_etu_map(etudiants):
        return {
            f"{e['matricule']} — {e['nom']} {e['prenom']}": e["id"]
            for e in etudiants
        }

    def _on_classe_change(self, cls_name):
        cls_id = self._cls_map.get(cls_name)

        etudiants     = get_etudiants_classe(cls_id) if cls_id else []
        self._etu_map = self._build_etu_map(etudiants)
        new_etu       = list(self._etu_map.keys()) or ["—"]
        self._etu.configure(values=new_etu)
        self._etu.set(new_etu[0])

        matieres      = get_all_matieres(classe_id=cls_id) if cls_id else []
        self._mat_map = {f"{m['code']} — {m['nom']}": m["id"] for m in matieres}
        new_mat       = list(self._mat_map.keys()) or ["—"]
        self._mat.configure(values=new_mat)
        self._mat.set(new_mat[0])

    def _save(self):
        etu_id = self._etu_map.get(self._etu.get())
        mat_id = self._mat_map.get(self._mat.get())
        try:
            val = float(self._val.get().replace(",", "."))
            assert 0 <= val <= 20
        except (ValueError, AssertionError):
            show_toast(self, "La note doit être entre 0 et 20 (ex: 12.5 ou 12,5).", success=False)
            return
        if not etu_id or not mat_id:
            show_toast(self,
                       "Sélectionnez une classe, un étudiant et une matière.",
                       success=False)
            return
        ok, msg = saisir_note(etu_id, mat_id, val,
                              self._type.get(), self._per.get(), self._com.get())
        if ok:
            show_toast(self, "Note enregistrée avec succès.")
            if self._on_save:
                self._on_save()
            self.after(800, self.destroy)
        else:
            show_toast(self, f"Erreur : {msg}", success=False)
