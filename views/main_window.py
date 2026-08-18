"""
EduSmart IA — Fenêtre principale
Sidebar bleu marine + zone contenu blanche, full screen
"""
import customtkinter as ctk
from config import C, F, APP_NAME, ROLES, NAV


class MainWindow(ctk.CTkToplevel):
    def __init__(self, user, on_logout=None):
        super().__init__()
        self.user      = user
        self.on_logout = on_logout
        self._btns     = {}
        self._active   = None

        role = ROLES.get(user["role"], user["role"])
        self.title(f"{APP_NAME}  —  {role}")
        self.configure(fg_color=C["bg"])

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self._build_sidebar()
        self._build_topbar()
        self._build_content()
        self._navigate("dashboard")

        # Fullscreen après initialisation complète des widgets
        self.after(50, self._go_fullscreen)

        self.protocol("WM_DELETE_WINDOW", self._quit_app)

    def _go_fullscreen(self):
        self.state("zoomed")
        self.lift()
        self.focus_force()

    def _quit_app(self):
        self.destroy()
        __import__("sys").exit(0)

    # ── SIDEBAR ───────────────────────────────────────────────

    def _build_sidebar(self):
        sb = ctk.CTkFrame(self, width=240, fg_color=C["sidebar_bg"],
                          corner_radius=0)
        sb.grid(row=0, column=0, sticky="nsew")
        sb.grid_propagate(False)
        # 3 zones : logo (0) | nav scrollable (1, expand) | profil (2)
        sb.grid_rowconfigure(1, weight=1)
        sb.grid_columnconfigure(0, weight=1)

        # ── Logo (fixe en haut) ───────────────────────────────
        logo = ctk.CTkFrame(sb, fg_color=C["sidebar_top"], height=64,
                             corner_radius=0)
        logo.grid(row=0, column=0, sticky="ew")
        logo.grid_propagate(False)
        logo.grid_columnconfigure(0, weight=1)

        inner_logo = ctk.CTkFrame(logo, fg_color="transparent")
        inner_logo.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(inner_logo, text="🎓  EduSmart Université",
                     font=("Segoe UI", 12, "bold"),
                     text_color=C["text_white"],
                     fg_color="transparent").pack(side="left")

        # Séparateur bas logo
        ctk.CTkFrame(sb, height=1, fg_color="#1A2F4A",
                     corner_radius=0).grid(row=0, column=0, sticky="sew")

        # ── Navigation scrollable (milieu, extensible) ────────
        nav = ctk.CTkScrollableFrame(
            sb, fg_color="transparent",
            scrollbar_button_color=C["sidebar_top"],
            scrollbar_button_hover_color=C["primary"])
        nav.grid(row=1, column=0, sticky="nsew")
        nav.grid_columnconfigure(0, weight=1)

        role  = self.user["role"]
        g_row = 0

        for section, items in NAV:
            visible = [(l, ico, k) for l, ico, k, roles in items if role in roles]
            if not visible:
                continue

            # Étiquette de section
            ctk.CTkLabel(nav, text=section,
                         font=F["micro"],
                         text_color=C["text_sidebar_muted"],
                         fg_color="transparent",
                         anchor="w").grid(
                row=g_row, column=0,
                padx=18, pady=(14, 2), sticky="ew")
            g_row += 1

            for label, icon, key in visible:
                btn = ctk.CTkButton(
                    nav,
                    text=f"  {icon}   {label}",
                    anchor="w", height=40, corner_radius=8,
                    fg_color="transparent",
                    hover_color="#243352",
                    text_color=C["text_sidebar"],
                    font=F["body"],
                    command=lambda k=key: self._navigate(k))
                btn.grid(row=g_row, column=0, sticky="ew",
                         padx=8, pady=1)
                self._btns[key] = btn
                g_row += 1

        # Espace en bas de la liste
        ctk.CTkFrame(nav, height=10, fg_color="transparent").grid(
            row=g_row, column=0)

        # Séparateur haut profil
        ctk.CTkFrame(sb, height=1, fg_color="#1A2F4A",
                     corner_radius=0).grid(row=1, column=0, sticky="sew")

        # ── Profil utilisateur (fixe en bas) ─────────────────
        prof = ctk.CTkFrame(sb, fg_color="#1F2D4C", corner_radius=0)
        prof.grid(row=2, column=0, sticky="sew")

        info_row = ctk.CTkFrame(prof, fg_color="transparent")
        info_row.pack(fill="x", padx=12, pady=(10, 6))

        # Avatar
        av = ctk.CTkFrame(info_row, width=36, height=36,
                          fg_color=C["primary"], corner_radius=18)
        av.pack(side="left")
        av.pack_propagate(False)
        initiale = (self.user.get("prenom", "U") or "U")[0].upper()
        ctk.CTkLabel(av, text=initiale,
                     font=("Segoe UI", 14, "bold"),
                     text_color=C["text_white"],
                     fg_color="transparent").place(relx=0.5, rely=0.5, anchor="center")

        inf = ctk.CTkFrame(info_row, fg_color="transparent")
        inf.pack(side="left", padx=(10, 0), fill="both", expand=True)
        ctk.CTkLabel(inf,
                     text=f"{self.user.get('prenom','')} {self.user.get('nom','')}",
                     font=F["caption_b"],
                     text_color=C["text_white"],
                     fg_color="transparent", anchor="w").pack(anchor="w")
        ctk.CTkLabel(inf,
                     text=ROLES.get(self.user.get("role", ""), ""),
                     font=F["caption"],
                     text_color=C["text_sidebar_muted"],
                     fg_color="transparent", anchor="w").pack(anchor="w")

        ctk.CTkButton(prof, text="⎋  Déconnexion",
                      height=32, corner_radius=6,
                      fg_color="transparent",
                      hover_color=C["danger"],
                      text_color=C["text_sidebar_muted"],
                      font=F["caption_b"],
                      border_width=1, border_color="#344668",
                      command=self._logout).pack(
            padx=12, pady=(0, 12), fill="x")

    # ── TOPBAR ────────────────────────────────────────────────

    def _build_topbar(self):
        # Topbar transparente — les vues ont leur propre en-tête bleu
        self._topbar = ctk.CTkFrame(self, fg_color=C["bg"],
                                     height=0, corner_radius=0,
                                     border_width=0)
        self._topbar.grid(row=0, column=1, sticky="new")
        self._topbar.grid_propagate(False)
        self._topbar.grid_columnconfigure(0, weight=1)
        # Label fantôme pour garder la compatibilité avec _navigate()
        self._page_title = ctk.CTkLabel(
            self._topbar, text="",
            font=F["h3"], text_color=C["text"],
            fg_color="transparent", anchor="w")
        self._page_title.grid(row=0, column=0)

    # ── CONTENU ───────────────────────────────────────────────

    def _build_content(self):
        self._content = ctk.CTkFrame(self, fg_color=C["bg"],
                                      corner_radius=0)
        self._content.grid(row=0, column=1, sticky="nsew")
        self._content.grid_rowconfigure(0, weight=1)
        self._content.grid_columnconfigure(0, weight=1)

    # ── NAVIGATION ────────────────────────────────────────────

    _PAGE_TITLES = {
        "dashboard":    "Tableau de bord",
        "etudiants":    "Gestion des étudiants",
        "classes":      "Gestion des classes",
        "enseignants":  "Gestion des enseignants",
        "matieres":     "Gestion des matières",
        "inscriptions": "Inscriptions",
        "notes":        "Gestion des notes",
        "absences":     "Gestion des absences",
        "bulletins":    "Bulletins scolaires",
        "ia":           "Analyse IA & Prédictions",
        "utilisateurs": "Gestion des utilisateurs",
    }

    def _navigate(self, key):
        for k, btn in self._btns.items():
            if k == key:
                btn.configure(fg_color="#293959",
                               text_color=C["text_white"])
            else:
                btn.configure(fg_color="transparent",
                               text_color=C["text_sidebar"])

        for w in self._content.winfo_children():
            w.destroy()

        self._page_title.configure(
            text=self._PAGE_TITLES.get(key, key.title()))

        view = self._load_view(key)
        if view:
            view.grid(row=0, column=0, sticky="nsew")
        self._active = key

    def _load_view(self, key):
        try:
            if key == "dashboard":
                from views.dashboard_view import DashboardView
                return DashboardView(self._content, self.user)
            elif key == "etudiants":
                from views.etudiants_view import EtudiantsView
                return EtudiantsView(self._content, self.user)
            elif key == "classes":
                from views.classes_view import ClassesView
                return ClassesView(self._content, self.user)
            elif key == "enseignants":
                from views.enseignants_view import EnseignantsView
                return EnseignantsView(self._content, self.user)
            elif key == "matieres":
                from views.matieres_view import MatieresView
                return MatieresView(self._content, self.user)
            elif key == "inscriptions":
                from views.inscriptions_view import InscriptionsView
                return InscriptionsView(self._content, self.user)
            elif key == "notes":
                from views.notes_view import NotesView
                return NotesView(self._content, self.user)
            elif key == "absences":
                from views.absences_view import AbsencesView
                return AbsencesView(self._content, self.user)
            elif key == "bulletins":
                from views.bulletins_view import BulletinsView
                return BulletinsView(self._content, self.user)
            elif key == "ia":
                from views.ia_view import IAView
                return IAView(self._content, self.user)
            elif key == "utilisateurs":
                from views.utilisateurs_view import UtilisateursView
                return UtilisateursView(self._content, self.user)
        except Exception as ex:
            import traceback
            err = ctk.CTkFrame(self._content, fg_color="transparent")
            ctk.CTkLabel(err, text=f"Erreur de chargement : {ex}\n\n{traceback.format_exc()}",
                         font=F["caption"], text_color=C["danger"],
                         wraplength=800, justify="left").pack(padx=24, pady=24)
            return err

    def _logout(self):
        self.destroy()
        if self.on_logout:
            self.on_logout()
