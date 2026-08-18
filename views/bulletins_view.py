"""
EduSmart IA — Génération des Bulletins PDF
"""
import os
import threading
import customtkinter as ctk
from datetime import datetime
from config import C, F, BULLETINS_DIR
from models.models import (get_all_classes, get_etudiants_classe,
                            calculer_moyenne_etudiant, get_total_absences)
from views.components import (ELabel, EButton, EEntry, EOptionMenu, EDivider,
                               ECard, EBadge, PageHeader, DataTable, show_toast)


class BulletinsView(ctk.CTkFrame):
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
        PageHeader(inner, "Bulletins Scolaires",
                   "Générez les bulletins PDF avec notes, moyennes et analyse IA.",
                   dark=True).pack(fill="x")
        EDivider(self).grid(row=0, column=0, sticky="ew", pady=(76, 0))

        # Panneau de configuration
        config = ECard(self, radius=12)
        config.grid(row=1, column=0, padx=28, pady=(16, 0), sticky="ew")

        cfg_inner = ctk.CTkFrame(config, fg_color="transparent")
        cfg_inner.pack(fill="x", padx=24, pady=20)
        cfg_inner.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # Classe
        ELabel(cfg_inner, "Classe", style="caption_b",
               color=C["text_sub"]).grid(row=0, column=0, sticky="w", pady=(0, 4))
        self._cls_var = ctk.StringVar()
        EOptionMenu(cfg_inner,
                    values=list(self._cls_map.keys()) or ["—"],
                    variable=self._cls_var,
                    cmd=self._load_students,
                    width=160).grid(row=1, column=0, sticky="ew", padx=(0, 14))

        # Période
        ELabel(cfg_inner, "Période", style="caption_b",
               color=C["text_sub"]).grid(row=0, column=1, sticky="w", pady=(0, 4))
        self._per_var = ctk.StringVar(value="S1")
        EOptionMenu(cfg_inner, values=["S1", "S2"],
                    variable=self._per_var,
                    width=100).grid(row=1, column=1, sticky="ew", padx=(0, 14))

        # Année scolaire
        ELabel(cfg_inner, "Année scolaire", style="caption_b",
               color=C["text_sub"]).grid(row=0, column=2, sticky="w", pady=(0, 4))
        self._annee = EEntry(cfg_inner)
        self._annee.insert(0, f"{datetime.now().year}-{datetime.now().year + 1}")
        self._annee.grid(row=1, column=2, sticky="ew", padx=(0, 14))

        # Bouton principal
        self._gen_btn = EButton(cfg_inner, "Générer tous les bulletins",
                                 icon="📄", variant="primary",
                                 cmd=self._generate_all)
        self._gen_btn.grid(row=1, column=3, sticky="ew")

        # Barre de statut
        self._status = ELabel(cfg_inner, "", style="caption", color=C["text_muted"])
        self._status.grid(row=2, column=0, columnspan=4, sticky="w", pady=(10, 0))

        # Table étudiants
        cols = [("Matricule", 1), ("Étudiant", 3),
                ("Moy. S1", 1), ("Moy. S2", 1),
                ("Absences", 1), ("Action individuelle", 1)]
        self._table = DataTable(self, cols)
        self._table.grid(row=2, column=0, padx=28, pady=(12, 24), sticky="nsew")

    def _load_students(self, _=None):
        cls_id = self._cls_map.get(self._cls_var.get())
        if not cls_id:
            return

        etudiants = get_etudiants_classe(cls_id)
        enriched  = []
        for e in etudiants:
            e["moy_s1"]  = calculer_moyenne_etudiant(e["id"], "S1")
            e["moy_s2"]  = calculer_moyenne_etudiant(e["id"], "S2")
            e["abs_tot"] = get_total_absences(e["id"])
            enriched.append(e)

        cls_id_ref = cls_id

        def moy_renderer(key):
            def fn(row, cell):
                val    = row.get(key, 0) or 0
                preset = "success" if val >= 10 else ("danger" if val > 0 else "muted")
                EBadge(cell, f"{val} / 20", preset=preset).pack(pady=8, anchor="w")
            return fn

        def abs_renderer(row, cell):
            val = row.get("abs_tot", 0) or 0
            ELabel(cell, f"{val} h",
                   style="body", color=C["warning"] if val > 15 else C["text_sub"],
                   anchor="w").pack(pady=8, anchor="w")

        def act(row, cell):
            EButton(cell, "Générer PDF", icon="📄",
                    variant="outline", height=30,
                    cmd=lambda r=row, cid=cls_id_ref: self._generate_one(r, cid)
                    ).pack(pady=6, anchor="w")

        renderers = [
            r_text_local("matricule", color=C["primary"], bold=True),
            r_text_local("nom"),
            moy_renderer("moy_s1"),
            moy_renderer("moy_s2"),
            abs_renderer,
            act,
        ]
        self._table.render(enriched, renderers)

    def _generate_one(self, etudiant, cls_id):
        self._generate([(etudiant, cls_id)])

    def _generate_all(self):
        cls_id = self._cls_map.get(self._cls_var.get())
        if not cls_id:
            show_toast(self, "Veuillez sélectionner une classe.", success=False)
            return
        etudiants = get_etudiants_classe(cls_id)
        if not etudiants:
            show_toast(self, "Aucun étudiant inscrit dans cette classe.", success=False)
            return
        self._generate([(e, cls_id) for e in etudiants])

    def _generate(self, items):
        self._gen_btn.configure(state="disabled", text="Génération en cours…")

        periode = self._per_var.get()
        annee   = self._annee.get().strip()

        def run():
            from utils.bulletin_generator import generer_bulletin
            ok_count = 0
            for i, (etu, cid) in enumerate(items):
                self._status.configure(
                    text=f"  Traitement {i + 1}/{len(items)} — {etu['nom']} {etu['prenom']}…"
                )
                ok, _ = generer_bulletin(etu["id"], cid, periode, annee)
                if ok:
                    ok_count += 1

            def done():
                self._gen_btn.configure(state="normal",
                                         text="Générer tous les bulletins")
                self._status.configure(text="")
                if ok_count:
                    show_toast(self,
                               f"{ok_count} bulletin(s) généré(s) → {BULLETINS_DIR}")
                    try:
                        os.startfile(BULLETINS_DIR)
                    except Exception:
                        pass
                else:
                    show_toast(self,
                               "Échec. Vérifiez que ReportLab est installé.",
                               success=False)

            self.after(100, done)

        threading.Thread(target=run, daemon=True).start()


# Helper local (évite import circulaire)
def r_text_local(key, color=None, bold=False):
    from config import C as _C, F as _F
    import customtkinter as _ctk

    def fn(row, cell):
        val = str(row.get(key, "—") or "—")
        _ctk.CTkLabel(cell, text=val,
                      font=_F["body_b"] if bold else _F["body"],
                      text_color=color or _C["text"],
                      fg_color="transparent",
                      anchor="w").pack(anchor="w", pady=8)
    return fn
