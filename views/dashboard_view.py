"""
EduSmart IA — Tableau de bord
"""
import customtkinter as ctk
from config import C, F, ROLES
from models.models import get_stats_dashboard, get_moyennes_par_classe
from views.components import ELabel, ECard, KPICard, EDivider


class DashboardView(ctk.CTkScrollableFrame):
    def __init__(self, parent, user):
        super().__init__(parent, fg_color=C["bg"], corner_radius=0,
                         scrollbar_button_color=C["border_2"])
        self.user = user
        self.grid_columnconfigure(0, weight=1)
        self._build()

    def _build(self):
        stats    = get_stats_dashboard()
        moyennes = get_moyennes_par_classe()

        from datetime import datetime

        # ── Bannière de bienvenue (dégradé bleu → jaune pâle) ──
        hero = ctk.CTkFrame(self, fg_color=C["gradient_dark"], corner_radius=14)
        hero.grid(row=0, column=0, padx=28, pady=(24, 0), sticky="ew")
        hero.grid_columnconfigure(1, weight=1)

        # Avatar cercle jaune
        av = ctk.CTkFrame(hero, width=52, height=52,
                          fg_color=C["yellow"], corner_radius=26)
        av.grid(row=0, column=0, padx=20, pady=20)
        av.grid_propagate(False)
        init = (self.user.get("prenom","U") or "U")[0].upper()
        ctk.CTkLabel(av, text=init, font=("Segoe UI",18,"bold"),
                     text_color=C["gradient_dark"],
                     fg_color="transparent").place(relx=.5, rely=.5, anchor="center")

        txt = ctk.CTkFrame(hero, fg_color="transparent")
        txt.grid(row=0, column=1, sticky="w")
        ctk.CTkLabel(txt,
                     text=f"Bonjour, {self.user.get('prenom','')} {self.user.get('nom','')} 👋",
                     font=("Segoe UI",15,"bold"), text_color=C["text_white"],
                     fg_color="transparent").pack(anchor="w")
        ctk.CTkLabel(txt,
                     text=ROLES.get(self.user.get("role",""), ""),
                     font=F["caption"], text_color=C["yellow_light"],
                     fg_color="transparent").pack(anchor="w", pady=(2,0))

        ctk.CTkLabel(hero,
                     text=datetime.now().strftime("%A %d %B %Y"),
                     font=F["caption"], text_color=C["yellow_light"],
                     fg_color="transparent").grid(row=0, column=2, padx=20)

        # ── KPI ────────────────────────────────────────────────
        ELabel(self, "Vue d'ensemble", style="h3",
               color=C["text_sub"]).grid(row=1, column=0,
                                          padx=28, pady=(20, 8), sticky="w")

        kpi_frame = ctk.CTkFrame(self, fg_color="transparent")
        kpi_frame.grid(row=2, column=0, padx=28, sticky="ew")
        for i in range(4):
            kpi_frame.grid_columnconfigure(i, weight=1)

        kpis = [
            ("Étudiants inscrits",   stats["nb_etudiants"],   "👥", C["primary"]),
            ("Enseignants",           stats["nb_enseignants"], "◈",  C["purple"]),
            ("Promotions actives",    stats["nb_classes"],     "▦",  C["cyan"]),
            ("Unités d'enseignement", stats["nb_matieres"],    "≡",  C["warning"]),
            ("Notes enregistrées",    stats["nb_notes"],       "◧",  C["success"]),
            ("Absences signalées",    stats["nb_absences"],    "◫",  C["danger"]),
            ("Utilisateurs actifs",   stats["nb_utilisateurs"],"⚙",  C["text_sub"]),
        ]
        for i, (label, value, icon, accent) in enumerate(kpis):
            KPICard(kpi_frame, label, value, icon=icon, accent=accent).grid(
                row=i // 4, column=i % 4, padx=5, pady=5, sticky="nsew")

        # ── Moyennes par classe ────────────────────────────────
        if moyennes:
            ELabel(self, "Performances par promotion", style="h3",
                   color=C["text_sub"]).grid(row=3, column=0,
                                              padx=28, pady=(24, 8), sticky="w")

            chart = ECard(self)
            chart.grid(row=4, column=0, padx=28, sticky="ew")

            hdr = ctk.CTkFrame(chart, fg_color=C["surface_2"],
                                corner_radius=0, height=40)
            hdr.pack(fill="x")
            hdr.grid_columnconfigure((0,1,2), weight=1)
            for i, h in enumerate(["Classe", "Moyenne", "Indicateur"]):
                ctk.CTkLabel(hdr, text=h, font=F["caption_b"],
                             text_color=C["text_sub"], anchor="w",
                             fg_color="transparent").grid(
                    row=0, column=i, padx=16, pady=10, sticky="ew")
            EDivider(hdr).grid(row=1, column=0, columnspan=3, sticky="ew")

            for idx, m in enumerate(moyennes):
                moy   = m["moyenne"] or 0
                color = C["success"] if moy >= 10 else C["danger"]
                bg    = C["surface"] if idx % 2 == 0 else C["surface_2"]

                row_f = ctk.CTkFrame(chart, fg_color=bg, height=44,
                                      corner_radius=0)
                row_f.pack(fill="x")
                row_f.grid_columnconfigure((0,1,2), weight=1)
                row_f.grid_propagate(False)

                ctk.CTkLabel(row_f, text=m["classe"],
                             font=F["body_b"], text_color=C["text"],
                             anchor="w", fg_color="transparent").grid(
                    row=0, column=0, padx=16, pady=12, sticky="ew")

                ctk.CTkLabel(row_f, text=f"{moy:.1f} / 20",
                             font=F["body_b"], text_color=color,
                             anchor="w", fg_color="transparent").grid(
                    row=0, column=1, padx=16, pady=12, sticky="ew")

                # Barre
                bar_wrap = ctk.CTkFrame(row_f, fg_color="transparent")
                bar_wrap.grid(row=0, column=2, padx=16, pady=14, sticky="ew")
                bar_bg = ctk.CTkFrame(bar_wrap, height=8, fg_color=C["border"],
                                       corner_radius=4)
                bar_bg.pack(fill="x")
                ctk.CTkFrame(bar_bg, height=8, fg_color=color,
                              corner_radius=4).place(
                    relx=0, rely=0, relwidth=max(0.02, moy/20), relheight=1)

                if idx < len(moyennes) - 1:
                    EDivider(chart).pack(fill="x")

        # ── Accès rapides ──────────────────────────────────────
        ELabel(self, "Modules disponibles", style="h3",
               color=C["text_sub"]).grid(row=5, column=0,
                                          padx=28, pady=(24, 8), sticky="w")

        mods_frame = ctk.CTkFrame(self, fg_color="transparent")
        mods_frame.grid(row=6, column=0, padx=28, pady=(0, 28), sticky="ew")
        mods_frame.grid_columnconfigure((0,1,2,3), weight=1)

        modules = [
            (C["primary"],  "📋", "Notes & Évaluations",
             "Saisie des notes, calcul automatique des moyennes par UE."),
            (C["success"],  "📅", "Absences",
             "Suivi et justification des absences par promotion et par UE."),
            (C["warning"],  "📄", "Relevés de notes PDF",
             "Génération automatique des relevés de notes universitaires."),
            (C["purple"],   "⬡",  "Intelligence IA",
             "Prédiction d'échec universitaire et recommandations personnalisées."),
        ]
        for i, (accent, icon, title, desc) in enumerate(modules):
            card = ECard(mods_frame, accent=accent, radius=12)
            card.grid(row=0, column=i, padx=5, sticky="nsew")
            b = ctk.CTkFrame(card, fg_color="transparent")
            b.pack(fill="both", expand=True, padx=16, pady=14)

            ic = ctk.CTkFrame(b, width=40, height=40,
                              fg_color={
                                  C["primary"]: C["primary_light"],
                                  C["success"]: C["success_light"],
                                  C["warning"]: C["warning_light"],
                                  C["purple"]:  C["purple_light"],
                              }.get(accent, C["primary_light"]),
                              corner_radius=10)
            ic.pack(anchor="w")
            ic.pack_propagate(False)
            ctk.CTkLabel(ic, text=icon, font=("Segoe UI Emoji",16),
                         fg_color="transparent").place(relx=.5, rely=.5, anchor="center")

            ELabel(b, title, style="h3").pack(anchor="w", pady=(10, 4))
            ELabel(b, desc, style="caption", color=C["text_sub"]).pack(anchor="w")
