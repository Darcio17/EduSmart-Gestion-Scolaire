"""
EduSmart IA — Gestion des Utilisateurs
En-tête bleu dégradé | Mise en page propre sans superposition
"""
import customtkinter as ctk
from config import C, F, ROLES
from models.models import get_all_users, create_user, update_user
from views.components import (ELabel, EButton, EDivider, ECard,
                               PageHeader, DataTable, EModal, EBadge,
                               r_text, show_toast)


class UtilisateursView(ctk.CTkFrame):
    def __init__(self, parent, user):
        super().__init__(parent, fg_color=C["bg"], corner_radius=0)
        self.user = user
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)   # ligne tableau extensible
        self._build()
        self._refresh()

    def _build(self):
        # ── En-tête bleu dégradé (row=0) ─────────────────────
        top = ctk.CTkFrame(self, fg_color=C["gradient_dark"],
                            corner_radius=0, height=76)
        top.grid(row=0, column=0, sticky="ew")
        top.grid_propagate(False)

        strip = ctk.CTkFrame(top, fg_color=C["gradient_light"],
                              corner_radius=0, height=4)
        strip.pack(side="bottom", fill="x")

        inner = ctk.CTkFrame(top, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=28, pady=10)
        PageHeader(inner, "Utilisateurs",
                   "Gérez les comptes d'accès à l'application EduSmart IA.",
                   btn_label="Nouvel utilisateur",
                   btn_icon="+",
                   btn_cmd=self._open_create,
                   dark=True).pack(fill="x")

        # ── Résumé rôles (row=1) ──────────────────────────────
        summary = ECard(self, radius=10)
        summary.grid(row=1, column=0, sticky="ew", padx=28, pady=(14, 0))

        s_inner = ctk.CTkFrame(summary, fg_color="transparent")
        s_inner.pack(fill="x", padx=20, pady=14)
        s_inner.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self._role_labels = {}
        colors_map = {
            "admin":      C["danger"],
            "enseignant": C["primary"],
            "scolarite":  C["purple"],
            "etudiant":   C["success"],
        }
        for i, (key, label) in enumerate(ROLES.items()):
            bloc  = ctk.CTkFrame(s_inner, fg_color="transparent")
            bloc.grid(row=0, column=i, sticky="nsew", padx=8)
            color = colors_map.get(key, C["text_sub"])

            lbl_val = ELabel(bloc, "0", style="h2", color=color)
            lbl_val.pack(anchor="w")
            ELabel(bloc, label, style="caption",
                   color=C["text_sub"]).pack(anchor="w")
            self._role_labels[key] = lbl_val

        # ── Tableau (row=2, extensible) ───────────────────────
        cols = [("Nom", 2), ("Prénom", 2), ("Email", 3),
                ("Rôle", 2), ("Statut", 1), ("Actions", 1)]
        self._table = DataTable(self, cols)
        self._table.grid(row=2, column=0, padx=28, pady=(10, 24), sticky="nsew")

    def _refresh(self):
        users = get_all_users()

        counts = {k: 0 for k in ROLES}
        for u in users:
            if u.get("role") in counts and u.get("actif"):
                counts[u["role"]] += 1
        for key, lbl in self._role_labels.items():
            lbl.configure(text=str(counts.get(key, 0)))

        def role_renderer(row, cell):
            role_key   = row.get("role", "")
            role_label = ROLES.get(role_key, role_key)
            preset_map = {
                "admin":      "danger",
                "enseignant": "primary",
                "scolarite":  "purple",
                "etudiant":   "success",
            }
            EBadge(cell, role_label,
                   preset=preset_map.get(role_key, "muted")).pack(pady=8, anchor="w")

        def statut_renderer(row, cell):
            ok = row.get("actif", 0)
            EBadge(cell, "Actif" if ok else "Inactif",
                   preset="success" if ok else "muted").pack(pady=8, anchor="w")

        def act(row, cell):
            if row.get("id") == self.user["id"]:
                ELabel(cell, "Votre compte", style="caption",
                       color=C["text_muted"]).pack(pady=8, anchor="w")
                return
            ok   = row.get("actif", 0)
            text = "Désactiver" if ok else "Activer"
            var  = "muted" if ok else "success"
            EButton(cell, text, variant=var, height=30, width=90,
                    cmd=lambda r=row: self._toggle(r)).pack(pady=6, anchor="w")

        renderers = [
            r_text("nom"),
            r_text("prenom"),
            r_text("email", color=C["text_sub"]),
            role_renderer,
            statut_renderer,
            act,
        ]
        self._table.render(users, renderers)

    def _toggle(self, user):
        update_user(user["id"], user["nom"], user["prenom"],
                    user["email"], user["role"],
                    0 if user["actif"] else 1)
        self._refresh()

    def _open_create(self):
        UtilisateurModal(self, on_save=self._refresh)


# ══════════════════════════════════════════════════════════════
#  MODAL NOUVEL UTILISATEUR
# ══════════════════════════════════════════════════════════════
class UtilisateurModal(EModal):
    def __init__(self, parent, on_save=None):
        super().__init__(parent, "Nouvel utilisateur", width=480, height=500)
        self._on_save = on_save

        self._nom   = self.field("Nom *")
        self._prnom = self.field("Prénom *")
        self._email = self.field("Email *")
        self._mdp   = self.field("Mot de passe *", show="•")
        self._role  = self.field("Rôle *",
                                  values=["admin", "enseignant",
                                          "scolarite", "etudiant"])
        self.actions(self._save)

    def _save(self):
        if not all([self._nom.get(), self._prnom.get(),
                    self._email.get(), self._mdp.get()]):
            show_toast(self, "Tous les champs sont obligatoires.", success=False)
            return
        ok, msg = create_user(
            self._nom.get(), self._prnom.get(),
            self._email.get(), self._mdp.get(),
            self._role.get()
        )
        if ok:
            show_toast(self, "Utilisateur créé avec succès.")
            if self._on_save:
                self._on_save()
            self.after(800, self.destroy)
        else:
            show_toast(self, f"Erreur : {msg}", success=False)
