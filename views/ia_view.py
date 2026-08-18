"""
EduSmart IA — Module Intelligence Artificielle
Prédiction des risques d'échec, recommandations pédagogiques
"""
import customtkinter as ctk
from config import C, F
from models.models import (get_all_classes, get_etudiants_classe,
                            calculer_moyenne_etudiant, get_total_absences,
                            get_notes_etudiant)
from ai_module.ai_engine import analyser_etudiant, analyser_classe
from views.components import (ELabel, EButton, EOptionMenu, EDivider,
                               ECard, EBadge, PageHeader)


class IAView(ctk.CTkFrame):
    def __init__(self, parent, user):
        super().__init__(parent, fg_color=C["bg"], corner_radius=0)
        self.user = user
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._cls_map = {c["nom"]: c["id"] for c in get_all_classes()}
        self._build()

    def _build(self):
        # En-tête bleu dégradé
        top = ctk.CTkFrame(self, fg_color=C["gradient_dark"], corner_radius=0, height=76)
        top.grid(row=0, column=0, sticky="ew")
        top.grid_propagate(False)
        ctk.CTkFrame(top, fg_color=C["gradient_light"],
                     corner_radius=0, height=4).pack(side="bottom", fill="x")
        inner = ctk.CTkFrame(top, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=28, pady=10)
        PageHeader(inner, "Analyse IA & Prédictions",
                   "Prédiction des risques d'échec et recommandations pédagogiques.",
                   dark=True).pack(fill="x")
        EDivider(self).grid(row=0, column=0, sticky="ew", pady=(76, 0))

        # Barre de commandes
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=1, column=0, padx=28, pady=(12, 0), sticky="ew")

        ELabel(bar, "Classe à analyser :", style="caption_b",
               color=C["text_sub"]).pack(side="left", padx=(0, 8))
        self._cls_var = ctk.StringVar()
        EOptionMenu(bar, values=list(self._cls_map.keys()) or ["—"],
                    variable=self._cls_var, width=200).pack(side="left", padx=(0, 12))
        EButton(bar, "Lancer l'analyse", icon="▶",
                cmd=self._analyze).pack(side="left")

        # Zone résultats scrollable
        self._scroll = ctk.CTkScrollableFrame(
            self, fg_color="transparent",
            scrollbar_button_color=C["border_2"],
            scrollbar_button_hover_color=C["primary"])
        self._scroll.grid(row=2, column=0, padx=28, pady=(12, 24), sticky="nsew")
        self._scroll.grid_columnconfigure(0, weight=1)

        # Message initial
        ELabel(self._scroll,
               "Sélectionnez une classe et lancez l'analyse pour afficher les résultats.",
               style="body", color=C["text_muted"]).grid(row=0, column=0, pady=60)

    # ── ANALYSE ───────────────────────────────────────────────

    def _analyze(self):
        for w in self._scroll.winfo_children():
            w.destroy()

        cls_id = self._cls_map.get(self._cls_var.get())
        if not cls_id:
            ELabel(self._scroll, "Veuillez sélectionner une classe.",
                   style="body", color=C["text_muted"]).grid(row=0, column=0, pady=40)
            return

        etudiants = get_etudiants_classe(cls_id)
        if not etudiants:
            ELabel(self._scroll, "Aucun étudiant inscrit dans cette classe.",
                   style="body", color=C["text_muted"]).grid(row=0, column=0, pady=40)
            return

        # Collecte des données
        etu_data = []
        for e in etudiants:
            moy   = calculer_moyenne_etudiant(e["id"])
            notes = get_notes_etudiant(e["id"])
            abs_t = get_total_absences(e["id"])
            etu_data.append({
                "id":       e["id"],
                "nom":      f"{e['nom']} {e['prenom']}",
                "matricule":e.get("matricule", ""),
                "moyenne":  moy,
                "absences": abs_t,
                "nb_notes": len(notes),
            })

        rapport = analyser_classe(etu_data)
        self._render_rapport(rapport, etu_data)

    # ── RENDU ─────────────────────────────────────────────────

    def _render_rapport(self, rapport, etu_data):
        r = 0

        # ── Bandeau synthèse ──────────────────────────────────
        synthese = ECard(self._scroll, radius=12)
        synthese.grid(row=r, column=0, sticky="ew", pady=(0, 20))
        r += 1

        syn_inner = ctk.CTkFrame(synthese, fg_color="transparent")
        syn_inner.pack(fill="x", padx=24, pady=20)
        syn_inner.grid_columnconfigure((0, 1, 2, 3), weight=1)

        kpis = [
            ("Étudiants analysés",   rapport["nb_etudiants"],          C["primary"]),
            ("Moyenne de classe",    f"{rapport['moyenne_classe']}/20", C["cyan"]),
            ("Taux de réussite",     f"{rapport['taux_reussite']} %",   C["success"]),
            ("Étudiants en danger",  rapport["nb_en_danger"],           C["danger"]),
        ]
        for i, (label, value, color) in enumerate(kpis):
            bloc = ctk.CTkFrame(syn_inner, fg_color="transparent")
            bloc.grid(row=0, column=i, padx=8, sticky="nsew")

            # Barre colorée gauche
            wrap = ctk.CTkFrame(bloc, fg_color="transparent")
            wrap.pack(fill="x")
            bar = ctk.CTkFrame(wrap, width=3, fg_color=color, corner_radius=1)
            bar.pack(side="left", fill="y", padx=(0, 10))
            bar.pack_propagate(False)

            txt = ctk.CTkFrame(wrap, fg_color="transparent")
            txt.pack(side="left", fill="both")
            ELabel(txt, str(value), style="h2", color=color).pack(anchor="w")
            ELabel(txt, label, style="caption", color=C["text_sub"]).pack(anchor="w")

            if i < 3:
                ctk.CTkFrame(syn_inner, width=1, fg_color=C["border"],
                              corner_radius=0).grid(row=0, column=i, sticky="nes",
                                                    padx=(0, 0))

        # ── Étudiants en danger ────────────────────────────────
        if rapport["etudiants_en_danger"]:
            self._section_label(r, "⚠  Étudiants en situation critique", C["danger"])
            r += 1
            for a in rapport["etudiants_en_danger"]:
                etu = next((e for e in etu_data if e["id"] == a["etudiant_id"]), {})
                self._student_card(r, a, etu, C["danger"], C["danger_light"])
                r += 1

        # ── À surveiller ──────────────────────────────────────
        if rapport["etudiants_a_surveiller"]:
            self._section_label(r, "◉  Étudiants à surveiller", C["warning"])
            r += 1
            for a in rapport["etudiants_a_surveiller"]:
                etu = next((e for e in etu_data if e["id"] == a["etudiant_id"]), {})
                self._student_card(r, a, etu, C["warning"], C["warning_light"])
                r += 1

        EDivider(self._scroll).grid(row=r, column=0, sticky="ew", pady=(8, 16))
        r += 1

        # ── Tableau récapitulatif ──────────────────────────────
        ELabel(self._scroll, "Récapitulatif de la classe",
               style="h3", color=C["text_sub"]).grid(
            row=r, column=0, sticky="w", pady=(0, 10))
        r += 1

        table = ECard(self._scroll, radius=12)
        table.grid(row=r, column=0, sticky="ew")
        table.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)

        # Header tableau
        hdr = ctk.CTkFrame(table, fg_color=C["surface_2"],
                            corner_radius=0, height=40)
        hdr.grid(row=0, column=0, columnspan=5, sticky="ew")
        hdr.grid_propagate(False)
        hdr.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)
        for i, h in enumerate(["Étudiant", "Matricule", "Moyenne", "Absences", "Niveau de risque"]):
            ELabel(hdr, h, style="caption_b", color=C["text_sub"],
                   anchor="w").grid(row=0, column=i, padx=14, sticky="ew")
        EDivider(hdr).grid(row=1, column=0, columnspan=5, sticky="ew")

        for idx, a in enumerate(rapport["analyses"]):
            etu   = next((e for e in etu_data if e["id"] == a["etudiant_id"]), {})
            bg    = C["surface"] if idx % 2 == 0 else C["surface_2"]
            moy   = etu.get("moyenne", 0)
            moy_c = C["success"] if moy >= 10 else C["danger"]

            row_idx = idx + 1

            if idx > 0:
                EDivider(table).grid(row=row_idx * 2 - 1, column=0,
                                     columnspan=5, sticky="ew")

            vals = [
                (a.get("nom", ""),          C["text"],    False),
                (etu.get("matricule","—"),   C["text_muted"], False),
                (f"{moy} / 20",             moy_c,        True),
                (f"{etu.get('absences',0)} h", C["warning"] if etu.get("absences",0)>15 else C["text_sub"], False),
            ]
            for c, (val, col, bold) in enumerate(vals):
                cell = ctk.CTkFrame(table, fg_color=bg, corner_radius=0)
                cell.grid(row=row_idx * 2, column=c,
                          padx=(14 if c == 0 else 0, 0), pady=0, sticky="ew")
                ELabel(cell, val,
                       style="body_b" if bold else "body",
                       color=col, anchor="w").pack(anchor="w", padx=0, pady=8)

            # Colonne risque avec barre
            risk_cell = ctk.CTkFrame(table, fg_color=bg, corner_radius=0)
            risk_cell.grid(row=row_idx * 2, column=4, padx=14, pady=4, sticky="ew")

            risk_row = ctk.CTkFrame(risk_cell, fg_color="transparent")
            risk_row.pack(fill="x", pady=2)

            ELabel(risk_row, a["niveau_risque"], style="caption_b",
                   color=a["couleur_risque"]).pack(side="left")

            bar_bg = ctk.CTkFrame(risk_cell, height=6, fg_color=C["border"],
                                   corner_radius=3)
            bar_bg.pack(fill="x", pady=(0, 6))
            ctk.CTkFrame(bar_bg, height=6,
                         fg_color=a["couleur_risque"],
                         corner_radius=3).place(
                relx=0, rely=0,
                relwidth=max(0.02, a["score_risque"]),
                relheight=1)

    def _section_label(self, row, text, color):
        ELabel(self._scroll, text, style="h3", color=color).grid(
            row=row, column=0, sticky="w", pady=(12, 8))

    def _student_card(self, row, analyse, etu, accent, bg_light):
        card = ctk.CTkFrame(self._scroll, fg_color=C["surface"],
                             corner_radius=12, border_width=1,
                             border_color=accent)
        card.grid(row=row, column=0, sticky="ew", pady=(0, 8))

        # Barre colorée gauche
        left_bar = ctk.CTkFrame(card, width=4, fg_color=accent, corner_radius=0)
        left_bar.pack(side="left", fill="y")
        left_bar.pack_propagate(False)

        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=20, pady=16)

        # En-tête étudiant
        top = ctk.CTkFrame(body, fg_color="transparent")
        top.pack(fill="x")
        top.grid_columnconfigure(0, weight=1)

        ELabel(top, analyse.get("nom", ""),
               style="h3", color=C["text"]).grid(row=0, column=0, sticky="w")

        right = ctk.CTkFrame(top, fg_color="transparent")
        right.grid(row=0, column=1, sticky="e")

        ELabel(right, f"Score de risque :",
               style="caption", color=C["text_sub"]).pack(side="left", padx=(0, 6))
        EBadge(right, f"{analyse['pourcentage_risque']} %",
               preset="danger" if analyse["en_danger"] else "warning").pack(side="left")

        # Infos chiffrées
        info_row = ctk.CTkFrame(body, fg_color=bg_light, corner_radius=8)
        info_row.pack(fill="x", pady=(10, 0))
        info_inner = ctk.CTkFrame(info_row, fg_color="transparent")
        info_inner.pack(fill="x", padx=14, pady=10)
        info_inner.grid_columnconfigure((0, 1, 2), weight=1)

        moy = etu.get("moyenne", 0)
        infos = [
            ("Moyenne générale",  f"{moy}/20",                  C["success"] if moy >= 10 else C["danger"]),
            ("Absences totales",  f"{etu.get('absences',0)} h",  C["warning"]),
            ("Notes enregistrées",f"{etu.get('nb_notes',0)}",    C["primary"]),
        ]
        for i, (label, val, color) in enumerate(infos):
            b = ctk.CTkFrame(info_inner, fg_color="transparent")
            b.grid(row=0, column=i, sticky="nsew")
            ELabel(b, val,   style="h3",     color=color).pack(anchor="w")
            ELabel(b, label, style="caption", color=C["text_sub"]).pack(anchor="w")

        EDivider(body).pack(fill="x", pady=(12, 0))

        # Recommandations
        rec_label = ctk.CTkFrame(body, fg_color="transparent")
        rec_label.pack(fill="x", pady=(10, 6))
        ELabel(rec_label, "Recommandations IA",
               style="caption_b", color=C["text_sub"]).pack(side="left")

        recs_frame = ctk.CTkFrame(body, fg_color="transparent")
        recs_frame.pack(fill="x")

        for i, rec in enumerate(analyse.get("recommandations", [])):
            rec_row = ctk.CTkFrame(recs_frame, fg_color="transparent")
            rec_row.pack(fill="x", pady=2)

            # Puce colorée
            ctk.CTkFrame(rec_row, width=6, height=6,
                         fg_color=accent, corner_radius=3).pack(
                side="left", padx=(0, 8), pady=6)

            ELabel(rec_row, rec, style="caption",
                   color=C["text"], anchor="w").pack(side="left", fill="x")

        # Commentaire bulletin
        comment = analyse.get("commentaire_bulletin", "")
        if comment:
            EDivider(body).pack(fill="x", pady=(10, 0))
            comment_box = ctk.CTkFrame(body, fg_color=C["surface_2"],
                                        corner_radius=8)
            comment_box.pack(fill="x", pady=(10, 0))
            ELabel(comment_box, "💬  Commentaire bulletin IA",
                   style="caption_b", color=C["text_sub"]).pack(
                anchor="w", padx=14, pady=(10, 4))
            ELabel(comment_box, comment,
                   style="caption", color=C["text_2"],
                   wraplength=700, justify="left", anchor="w").pack(
                anchor="w", padx=14, pady=(0, 10))
