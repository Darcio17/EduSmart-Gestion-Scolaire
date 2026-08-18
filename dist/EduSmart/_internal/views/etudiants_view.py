"""
EduSmart IA — Gestion des Étudiants
"""
import customtkinter as ctk
from config import C, F
from models.models import (get_all_etudiants, create_etudiant, update_etudiant,
                            delete_etudiant, generate_matricule)
from views.components import (ELabel, EButton, EDivider, PageHeader, SearchBar,
                               DataTable, EModal, EBadge,
                               r_text, show_toast, show_confirm)


class EtudiantsView(ctk.CTkFrame):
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
        ctk.CTkFrame(top, fg_color=C["gradient_light"],
                     corner_radius=0, height=4).pack(side="bottom", fill="x")
        inner = ctk.CTkFrame(top, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=28, pady=10)

        PageHeader(inner,
                   "Étudiants",
                   "Gérez les dossiers et matricules des étudiants.",
                   btn_label="Nouvel étudiant",
                   btn_icon="+",
                   btn_cmd=self._open_create,
                   dark=True).pack(fill="x")

        EDivider(self).grid(row=1, column=0, sticky="ew")

        # ── Toolbar ───────────────────────────────────────────
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.grid(row=1, column=0, sticky="ew", padx=28, pady=12)
        toolbar.grid_columnconfigure(0, weight=1)

        SearchBar(toolbar, "Rechercher par nom, prénom ou matricule…",
                  on_change=self._refresh).grid(row=0, column=0, sticky="ew", padx=(0,16))

        self._count_lbl = ELabel(toolbar, "", style="caption", color=C["text_muted"])
        self._count_lbl.grid(row=0, column=1, sticky="e")

        # ── Table ─────────────────────────────────────────────
        cols = [("Matricule",1), ("Nom",2), ("Prénom",2),
                ("Naissance",1), ("Sexe",1), ("Email",2),
                ("Téléphone",1), ("Actions",1)]
        self._table = DataTable(self, cols)
        self._table.grid(row=2, column=0, padx=28, pady=(0,24), sticky="nsew")

    def _refresh(self, search=""):
        data = get_all_etudiants(search)
        self._count_lbl.configure(text=f"{len(data)} étudiant(s)")

        def act(row, cell):
            fr = ctk.CTkFrame(cell, fg_color="transparent")
            fr.pack(anchor="w", pady=6)
            EButton(fr, "Modifier", icon="✏", variant="outline",
                    height=30, width=90,
                    cmd=lambda r=row: self._open_edit(r)).pack(side="left", padx=(0,4))
            EButton(fr, "", icon="✕", variant="danger",
                    height=30, width=34,
                    cmd=lambda r=row: self._confirm_delete(r)).pack(side="left")

        renderers = [
            r_text("matricule", color=C["primary"], bold=True),
            r_text("nom"),
            r_text("prenom"),
            r_text("date_naissance", color=C["text_sub"]),
            r_text("sexe"),
            r_text("email", color=C["text_sub"]),
            r_text("telephone"),
            act,
        ]
        self._table.render(data, renderers)

    def _open_create(self):
        EtudiantModal(self, on_save=self._refresh)

    def _open_edit(self, etudiant):
        EtudiantModal(self, etudiant=etudiant, on_save=self._refresh)

    def _confirm_delete(self, etudiant):
        show_confirm(self, "Supprimer l'étudiant",
                     f"Supprimer {etudiant['prenom']} {etudiant['nom']} ?\nCette action est irréversible.",
                     on_yes=lambda: [delete_etudiant(etudiant["id"]),
                                     show_toast(self, "Étudiant supprimé."),
                                     self._refresh()])


class EtudiantModal(EModal):
    def __init__(self, parent, etudiant=None, on_save=None):
        title = "Modifier l'étudiant" if etudiant else "Nouvel étudiant"
        super().__init__(parent, title, width=540, height=640)
        self._etudiant = etudiant
        self._on_save  = on_save
        e = etudiant or {}

        self._mat   = self.field("Matricule *",                    default=e.get("matricule", generate_matricule()))
        self._nom   = self.field("Nom *",                          default=e.get("nom", ""))
        self._prnom = self.field("Prénom *",                       default=e.get("prenom", ""))
        self._ddn   = self.field("Date de naissance (AAAA-MM-JJ)", default=e.get("date_naissance", ""))
        self._lieu  = self.field("Lieu de naissance",              default=e.get("lieu_naissance", ""))
        self._sexe  = self.field("Sexe", values=["M", "F"],        default=e.get("sexe", "M"))
        self._email = self.field("Email",                          default=e.get("email", ""))
        self._tel   = self.field("Téléphone",                      default=e.get("telephone", ""))
        self._adr   = self.field("Adresse",                        default=e.get("adresse", ""))
        self.actions(self._save)

    def _save(self):
        mat  = self._mat.get().strip()
        nom  = self._nom.get().strip()
        prn  = self._prnom.get().strip()
        if not mat or not nom or not prn:
            show_toast(self, "Matricule, nom et prénom sont obligatoires.", success=False)
            return
        args = (mat, nom, prn, self._ddn.get(), self._lieu.get(),
                self._sexe.get(), self._email.get(), self._tel.get(), self._adr.get())
        ok, msg = (update_etudiant(self._etudiant["id"], *args)
                   if self._etudiant else create_etudiant(*args))
        if ok:
            if self._on_save:
                self._on_save()
            self.destroy()
        else:
            show_toast(self, f"Erreur : {msg}", success=False)
