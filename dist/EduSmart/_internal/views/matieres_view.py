"""
EduSmart Université — Gestion des Unités d'Enseignement
En-tête bleu dégradé | Code UE auto-généré par le système
"""
import customtkinter as ctk
from config import C, F
from models.models import (get_all_matieres, create_matiere, update_matiere,
                            delete_matiere, get_all_enseignants, get_all_classes,
                            generate_code_ue)
from views.components import (ELabel, EButton, EBadge, EDivider, PageHeader,
                               SearchBar, DataTable, EModal, r_text,
                               show_toast, show_confirm)


class MatieresView(ctk.CTkFrame):
    def __init__(self, parent, user):
        super().__init__(parent, fg_color=C["bg"], corner_radius=0)
        self.user = user
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._build()
        self._refresh()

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
        PageHeader(inner,
                   "Unités d'Enseignement",
                   "Gérez les UE — codes, coefficients et enseignants affectés.",
                   btn_label="Nouvelle UE",
                   btn_icon="+",
                   btn_cmd=self._open_create,
                   dark=True).pack(fill="x")

        EDivider(self).grid(row=1, column=0, sticky="ew")

        # ── Toolbar ───────────────────────────────────────────
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.grid(row=1, column=0, sticky="ew", padx=28, pady=12)
        toolbar.grid_columnconfigure(0, weight=1)

        SearchBar(toolbar,
                  "Rechercher par code, intitulé ou promotion…",
                  on_change=self._refresh).grid(row=0, column=0,
                                                sticky="ew", padx=(0, 16))

        self._count_lbl = ELabel(toolbar, "", style="caption",
                                  color=C["text_muted"])
        self._count_lbl.grid(row=0, column=1, sticky="e")

        # ── Tableau ───────────────────────────────────────────
        cols = [
            ("Code UE",    1),
            ("Intitulé",   3),
            ("Coef.",      1),
            ("Enseignant", 2),
            ("Promotion",  2),
            ("Description",2),
            ("Actions",    1),
        ]
        self._table = DataTable(self, cols)
        self._table.grid(row=2, column=0, padx=28, pady=(0, 24), sticky="nsew")

    def _refresh(self, search=""):
        data = get_all_matieres(search=search)
        self._count_lbl.configure(text=f"{len(data)} UE")

        def act(row, cell):
            fr = ctk.CTkFrame(cell, fg_color="transparent")
            fr.pack(anchor="w", pady=6)
            EButton(fr, "Modifier", icon="✏", variant="outline",
                    height=30, width=90,
                    cmd=lambda r=row: self._open_edit(r)).pack(side="left",
                                                               padx=(0, 4))
            EButton(fr, "", icon="✕", variant="danger",
                    height=30, width=34,
                    cmd=lambda r=row: self._confirm_delete(r)).pack(side="left")

        renderers = [
            r_text("code",           color=C["primary"], bold=True),
            r_text("nom"),
            r_text("coefficient"),
            r_text("enseignant_nom", color=C["text_sub"]),
            r_text("classe_nom",     color=C["text_sub"]),
            r_text("description",    color=C["text_muted"]),
            act,
        ]
        self._table.render(data, renderers)

    def _open_create(self):
        UEModal(self, on_save=self._refresh)

    def _open_edit(self, ue):
        UEModal(self, ue=ue, on_save=self._refresh)

    def _confirm_delete(self, ue):
        show_confirm(
            self,
            "Supprimer l'UE",
            f"Supprimer « {ue['nom']} » ({ue['code']}) ?\n"
            "Cette action est irréversible.",
            on_yes=lambda: [
                delete_matiere(ue["id"]),
                show_toast(self, "UE supprimée."),
                self._refresh(),
            ])


# ══════════════════════════════════════════════════════════════
#  MODAL CRÉER / MODIFIER UE
# ══════════════════════════════════════════════════════════════
class UEModal(EModal):
    def __init__(self, parent, ue=None, on_save=None):
        title = "Modifier l'UE" if ue else "Nouvelle Unité d'Enseignement"
        super().__init__(parent, title, width=560, height=600)
        self._ue      = ue
        self._on_save = on_save
        e = ue or {}

        # ── Code UE — géré par le système ────────────────────
        if ue:
            self._auto_code = ue.get("code", "")
            lbl_text = "Code UE (non modifiable)"
            badge_preset, badge_label = "primary", "Système"
            frame_bg = C["primary_muted"]
            frame_border = C["primary_light"]
        else:
            self._auto_code = generate_code_ue()
            lbl_text = "Code UE (généré automatiquement par le système)"
            badge_preset, badge_label = "yellow", "Auto-généré"
            frame_bg = C["yellow_pale"]
            frame_border = C["yellow_border"]

        ELabel(self.body, lbl_text, style="caption_b",
               color=C["text_sub"], anchor="w").grid(
            row=self._row, column=0, sticky="ew", pady=(12, 4))
        self._row += 1

        code_frame = ctk.CTkFrame(self.body,
                                   fg_color=frame_bg,
                                   corner_radius=8,
                                   border_width=1,
                                   border_color=frame_border,
                                   height=44)
        code_frame.grid(row=self._row, column=0, sticky="ew")
        code_frame.grid_propagate(False)
        self._row += 1

        ELabel(code_frame, self._auto_code,
               style="body_b", color=C["primary"]).pack(
            side="left", padx=14, pady=12)
        EBadge(code_frame, badge_label, preset=badge_preset).pack(
            side="right", padx=10)

        # ── Charger les listes de référence ──────────────────
        ens = get_all_enseignants()
        self._ens_map = {"— Aucun —": None}
        self._ens_map.update({
            f"{en['nom']} {en['prenom']}": en["id"] for en in ens
        })

        cls = get_all_classes()
        self._cls_map = {"— Aucune —": None}
        self._cls_map.update({c["nom"]: c["id"] for c in cls})

        # Valeurs par défaut en mode édition
        ens_default = "— Aucun —"
        if ue and ue.get("enseignant_id"):
            for lbl, eid in self._ens_map.items():
                if eid == ue["enseignant_id"]:
                    ens_default = lbl
                    break

        cls_default = "— Aucune —"
        if ue and ue.get("classe_id"):
            for lbl, cid in self._cls_map.items():
                if cid == ue["classe_id"]:
                    cls_default = lbl
                    break

        # ── Champs saisie ─────────────────────────────────────
        self._nom  = self.field("Intitulé de l'UE *",
                                 default=e.get("nom", ""))
        self._coef = self.field("Coefficient *",
                                 default=str(e.get("coefficient", "1.0")))
        self._ens  = self.field("Enseignant responsable",
                                 values=list(self._ens_map.keys()),
                                 default=ens_default)
        self._cls  = self.field("Promotion rattachée",
                                 values=list(self._cls_map.keys()),
                                 default=cls_default)
        self._desc = self.field("Description",
                                 default=e.get("description", ""))

        self.actions(self._save)

    def _save(self):
        code = self._auto_code
        nom  = self._nom.get().strip()

        if not nom:
            show_toast(self, "L'intitulé de l'UE est obligatoire.",
                       success=False)
            return
        try:
            coef = float(self._coef.get())
        except ValueError:
            show_toast(self, "Le coefficient doit être un nombre (ex. 1.5).",
                       success=False)
            return

        ens_id = self._ens_map.get(self._ens.get())
        cls_id = self._cls_map.get(self._cls.get())
        desc   = self._desc.get().strip()

        if self._ue:
            ok, msg = update_matiere(self._ue["id"], nom, code,
                                     coef, ens_id, cls_id, desc)
        else:
            ok, msg = create_matiere(nom, code, coef, ens_id, cls_id, desc)

        if ok:
            show_toast(self, "UE enregistrée avec succès.")
            if self._on_save:
                self._on_save()
            self.after(800, self.destroy)
        else:
            show_toast(self, f"Erreur : {msg}", success=False)
