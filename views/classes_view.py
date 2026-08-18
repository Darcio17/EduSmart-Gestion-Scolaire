"""EduSmart IA — Gestion des Classes"""
import customtkinter as ctk
from config import C, F
from models.models import get_all_classes, create_classe, delete_classe
from views.components import (ELabel, EButton, EDivider, ECard, PageHeader,
                               EModal, show_toast, show_confirm)

_COLORS = {
    "Terminale": C["primary"], "Première": C["purple"],
    "Seconde":   C["cyan"],    "Troisième": C["warning"],
}


class ClassesView(ctk.CTkFrame):
    def __init__(self, parent, user):
        super().__init__(parent, fg_color=C["bg"], corner_radius=0)
        self.user = user
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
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
        PageHeader(inner, "Promotions",
                   "Créez et gérez les classes de l'établissement.",
                   btn_label="Nouvelle classe",
                   btn_cmd=self._open_create,
                   dark=True).pack(fill="x")

        # Grille scrollable
        self._grid = ctk.CTkScrollableFrame(
            self, fg_color="transparent",
            scrollbar_button_color=C["border_2"])
        self._grid.grid(row=1, column=0, padx=28, pady=(14, 24), sticky="nsew")
        for i in range(4):
            self._grid.grid_columnconfigure(i, weight=1)

    def _refresh(self):
        for w in self._grid.winfo_children():
            w.destroy()
        classes = get_all_classes()
        if not classes:
            ELabel(self._grid, "Aucune classe enregistrée.",
                   style="body", color=C["text_muted"]).grid(row=0, column=0, pady=50)
            return
        for i, cls in enumerate(classes):
            color = _COLORS.get(cls["niveau"], C["success"])
            card  = ECard(self._grid, accent=color, radius=12)
            card.grid(row=i // 4, column=i % 4, padx=6, pady=6, sticky="nsew")
            body = ctk.CTkFrame(card, fg_color="transparent")
            body.pack(fill="both", expand=True, padx=16, pady=14)
            ELabel(body, cls["nom"],    style="h3").pack(anchor="w")
            ELabel(body, cls["niveau"], style="caption", color=color).pack(anchor="w", pady=(2, 0))
            EDivider(body).pack(fill="x", pady=8)
            for lbl, val in [("Année", cls.get("annee_scolaire", "—")),
                              ("Desc.", cls.get("description", "—"))]:
                r = ctk.CTkFrame(body, fg_color="transparent")
                r.pack(fill="x", pady=1)
                ELabel(r, lbl, style="caption", color=C["text_muted"]).pack(side="left")
                ELabel(r, val, style="caption").pack(side="right")
            EButton(body, "Supprimer", variant="danger", icon="✕", height=30,
                    cmd=lambda c=cls: show_confirm(
                        self, "Supprimer",
                        f"Supprimer la classe {c['nom']} ?",
                        on_yes=lambda: [delete_classe(c["id"]),
                                        show_toast(self, "Classe supprimée."),
                                        self._refresh()])
                    ).pack(anchor="e", pady=(10, 0))

    def _open_create(self):
        ClasseModal(self, on_save=self._refresh)


class ClasseModal(EModal):
    def __init__(self, parent, on_save=None):
        super().__init__(parent, "Nouvelle classe", width=460, height=420)
        self._on_save = on_save
        from datetime import datetime
        annee = f"{datetime.now().year}-{datetime.now().year + 1}"
        self._nom   = self.field("Nom de la classe *")
        self._niv   = self.field("Niveau",
                                  values=["Terminale", "Première", "Seconde",
                                          "Troisième", "CM2", "CM1"])
        self._annee = self.field("Année scolaire *", default=annee)
        self._desc  = self.field("Description")
        self.actions(self._save)

    def _save(self):
        if not self._nom.get() or not self._annee.get():
            from views.components import show_toast
            show_toast(self, "Nom et année obligatoires.", success=False)
            return
        ok, msg = create_classe(self._nom.get(), self._niv.get(),
                                 self._annee.get(), self._desc.get())
        if ok:
            if self._on_save:
                self._on_save()
            self.destroy()
        else:
            from views.components import show_toast
            show_toast(self, f"Erreur : {msg}", success=False)
