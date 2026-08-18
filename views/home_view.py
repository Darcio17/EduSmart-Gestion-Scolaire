"""
EduSmart Université — Page d'accueil simplifiée
Thème : Bleu dégradé × Jaune pâle
"""
import customtkinter as ctk
from datetime import datetime
from config import APP_NAME, APP_VERSION

# ── Palette ────────────────────────────────────────────────────
BG        = "#F0F4FF"   # fond bleu très pâle
TOP_BG    = "#1D4ED8"   # barre haute bleu foncé
FOOT_BG   = "#DBEAFE"   # barre basse
YELLOW    = "#FDE047"   # jaune lumineux
TITLE_CLR = "#1E3A8A"   # bleu très foncé
BLUE_MID  = "#3B82F6"   # bleu moyen
BLUE_LT   = "#93C5FD"   # bleu clair
BLUE_BDR  = "#BFDBFE"   # bordure carte
WHITE     = "#FFFFFF"
DK_BLUE   = "#1E40AF"


class HomeView(ctk.CTk):

    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.state("zoomed")
        self.configure(fg_color=BG)
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=0)
        self.grid_columnconfigure(0, weight=1)
        self._build_topbar()
        self._build_center()
        self._build_footer()

    # ── Barre haute ───────────────────────────────────────────
    def _build_topbar(self):
        top = ctk.CTkFrame(self, fg_color=TOP_BG, corner_radius=0, height=52)
        top.grid(row=0, column=0, sticky="ew")
        top.grid_propagate(False)

        # Logo + nom (gauche)
        left = ctk.CTkFrame(top, fg_color="transparent")
        left.pack(side="left", padx=24, pady=11)

        logo_sq = ctk.CTkFrame(left, width=28, height=28,
                                fg_color=YELLOW, corner_radius=7)
        logo_sq.pack(side="left")
        logo_sq.pack_propagate(False)
        ctk.CTkLabel(logo_sq, text="E",
                     font=("Segoe UI", 13, "bold"),
                     text_color=DK_BLUE,
                     fg_color="transparent").place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(left, text=f"  {APP_NAME}",
                     font=("Segoe UI", 13, "bold"),
                     text_color=WHITE,
                     fg_color="transparent").pack(side="left")

        # Version (droite)
        ctk.CTkLabel(top, text=f"v{APP_VERSION}",
                     font=("Segoe UI", 11),
                     text_color=BLUE_LT,
                     fg_color="transparent").pack(side="right", padx=24)

    # ── Zone centrale ─────────────────────────────────────────
    def _build_center(self):
        center = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        center.grid(row=1, column=0, sticky="nsew")

        # Conteneur centré
        wrap = ctk.CTkFrame(center, fg_color="transparent")
        wrap.place(relx=0.5, rely=0.5, anchor="center")

        # ── Logo ──────────────────────────────────────────────
        logo_box = ctk.CTkFrame(wrap, width=80, height=80,
                                 fg_color=TOP_BG, corner_radius=20)
        logo_box.pack()
        logo_box.pack_propagate(False)
        ctk.CTkLabel(logo_box, text="E",
                     font=("Segoe UI", 36, "bold"),
                     text_color=YELLOW,
                     fg_color="transparent").place(relx=0.5, rely=0.5, anchor="center")

        # ── Titre ─────────────────────────────────────────────
        ctk.CTkLabel(wrap,
                     text="Bienvenue sur EduSmart",
                     font=("Segoe UI", 28, "bold"),
                     text_color=TITLE_CLR,
                     fg_color="transparent").pack(pady=(18, 4))

        ctk.CTkLabel(wrap,
                     text="Système intégré de gestion scolaire universitaire",
                     font=("Segoe UI", 13),
                     text_color=BLUE_MID,
                     fg_color="transparent").pack()

        ctk.CTkLabel(wrap,
                     text=f"Année scolaire 2025–2026",
                     font=("Segoe UI", 11),
                     text_color=BLUE_LT,
                     fg_color="transparent").pack(pady=(2, 0))

        # ── Cartes statistiques ───────────────────────────────
        self._build_stat_cards(wrap)

        # ── Bouton connexion ──────────────────────────────────
        ctk.CTkButton(
            wrap,
            text="Accéder au tableau de bord  →",
            font=("Segoe UI", 13, "bold"),
            fg_color=TOP_BG,
            hover_color=DK_BLUE,
            text_color=WHITE,
            height=48,
            corner_radius=12,
            width=280,
            command=self.show_login
        ).pack(pady=(28, 0))

        ctk.CTkLabel(wrap,
                     text="Connectez-vous pour accéder à votre espace",
                     font=("Segoe UI", 10),
                     text_color=BLUE_LT,
                     fg_color="transparent").pack(pady=(6, 0))

    def _build_stat_cards(self, parent):
        try:
            from models.models import get_stats_dashboard
            s = get_stats_dashboard()
        except Exception:
            s = {}

        items = [
            (str(s.get("nb_etudiants",  0)), "Étudiants", False),
            (str(s.get("nb_enseignants",0)), "Enseignants", True),
            (str(s.get("nb_matieres",   0)), "Matières",  False),
            (str(s.get("nb_classes",    0)), "Classes",   False),
        ]

        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(pady=(26, 0))

        for val, lbl, yellow_card in items:
            bg     = YELLOW if yellow_card else WHITE
            border = YELLOW if yellow_card else BLUE_BDR
            vcolor = DK_BLUE if yellow_card else TITLE_CLR
            lcolor = DK_BLUE if yellow_card else BLUE_MID

            card = ctk.CTkFrame(row, fg_color=bg, corner_radius=12,
                                 border_width=2, border_color=border,
                                 width=130, height=80)
            card.pack(side="left", padx=6)
            card.pack_propagate(False)

            ctk.CTkLabel(card, text=val,
                         font=("Segoe UI", 22, "bold"),
                         text_color=vcolor,
                         fg_color="transparent").place(relx=0.5, rely=0.38, anchor="center")
            ctk.CTkLabel(card, text=lbl,
                         font=("Segoe UI", 10),
                         text_color=lcolor,
                         fg_color="transparent").place(relx=0.5, rely=0.72, anchor="center")

    # ── Pied de page ─────────────────────────────────────────
    def _build_footer(self):
        now = datetime.now()
        jours = ["Lundi","Mardi","Mercredi","Jeudi","Vendredi","Samedi","Dimanche"]
        mois  = ["janvier","février","mars","avril","mai","juin",
                  "juillet","août","septembre","octobre","novembre","décembre"]
        date_str = (f"{jours[now.weekday()]} {now.day} "
                    f"{mois[now.month-1]} {now.year}  ·  {now.strftime('%Hh%M')}")

        foot = ctk.CTkFrame(self, fg_color=FOOT_BG, corner_radius=0, height=40)
        foot.grid(row=2, column=0, sticky="ew")
        foot.grid_propagate(False)

        inner = ctk.CTkFrame(foot, fg_color="transparent")
        inner.pack(fill="x", padx=32)
        inner.pack_propagate(False)
        inner.place(relx=0, rely=0, relwidth=1, relheight=1)

        ctk.CTkLabel(inner, text="✓  Système opérationnel",
                     font=("Segoe UI", 11, "bold"),
                     text_color=DK_BLUE,
                     fg_color="transparent").pack(side="left")

        ctk.CTkLabel(inner, text=date_str,
                     font=("Segoe UI", 11),
                     text_color=BLUE_MID,
                     fg_color="transparent").pack(side="left", expand=True)

        ctk.CTkLabel(inner, text="Base de données connectée  ⬡",
                     font=("Segoe UI", 11, "bold"),
                     text_color=DK_BLUE,
                     fg_color="transparent").pack(side="right")

    # ── Navigation ────────────────────────────────────────────
    def show_login(self):
        self.withdraw()
        from views.login_view import LoginPage
        LoginPage(self, on_success=self._on_login_success,
                  on_back=self._on_back)

    def _on_login_success(self, user):
        from views.main_window import MainWindow
        MainWindow(user, on_logout=self._on_logout)

    def _on_back(self):
        self.deiconify()
        self.state("zoomed")
        self.lift()

    def _on_logout(self):
        self.deiconify()
        self.state("zoomed")
        self.lift()
