"""
EduSmart Université — Splash & Loading Screens
LoadingScreen : Design bleu foncé × jaune (fidèle au HTML de référence)
"""
import tkinter as tk
import customtkinter as ctk
import time, threading
from config import APP_NAME, APP_VERSION

# ── Palette SplashScreen (ancien design conservé) ─────────────
_BG   = "#0B1E3D"
_BG2  = "#0F2540"
_LINE = "#1B3560"
_TRK  = "#162A4A"
_BLUE = "#1B4FD8"
_BLU2 = "#3B82F6"
_SUB  = "#7A9CC7"
_PCT  = "#4A7FC0"
_DIM  = "#2E4A6A"
_PEND = "#4A5568"
_WHT  = "#FFFFFF"

# ── Palette LoadingScreen (fidèle au HTML) ────────────────────
LS_BG     = "#1D4ED8"   # fond bleu foncé
LS_BG2    = "#1E40AF"   # fond cercles déco
LS_YELLOW = "#FDE047"   # jaune vif (barre, badges, logo bg)
LS_WHITE  = "#FFFFFF"
LS_LT     = "#93C5FD"   # bleu clair (sous-titres, textes secondaires)
LS_BF_LT  = "#BFDBFE"   # bleu très clair (items steps)
LS_GREEN  = "#4ADE80"   # vert "connecté"
LS_STEP_OK_BG = "#FDE047"   # fond icône étape terminée
LS_STEP_BDR   = "rgba"       # (simulé via ctk)


# ── Spinner animé Canvas ──────────────────────────────────────
class _Spinner(tk.Canvas):
    def __init__(self, parent, size=48, bg_color=_BG, **kw):
        super().__init__(parent, width=size, height=size,
                         bg=bg_color, bd=0, highlightthickness=0, **kw)
        self._size  = size
        self._angle = 0
        self._alive = True
        self._tick()

    def _tick(self):
        if not self._alive:
            return
        try:
            if not self.winfo_exists():
                return
            s, p = self._size, 5
            self.delete("all")
            self.create_arc(p, p, s-p, s-p,
                            start=0, extent=359,
                            outline="#1B2E50", width=4, style="arc")
            self.create_arc(p, p, s-p, s-p,
                            start=self._angle, extent=90,
                            outline=_BLU2, width=4, style="arc")
            self._angle = (self._angle + 15) % 360
            self.after(40, self._tick)
        except Exception:
            pass

    def stop(self):
        self._alive = False


# ══════════════════════════════════════════════════════════════
#  SPLASH SCREEN (démarrage app)
# ══════════════════════════════════════════════════════════════
class SplashScreen(ctk.CTkToplevel):

    _STEPS = [
        "Base de données",
        "Authentification",
        "Modules pédagogiques",
        "Rapports & exports",
    ]

    def __init__(self, parent, on_done):
        super().__init__(parent)
        self.on_done   = on_done
        self._spin     = None
        self._step_lbl = []

        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.overrideredirect(True)
        self.geometry(f"{sw}x{sh}+0+0")
        self.configure(fg_color=_BG)
        self.lift()
        self.attributes("-topmost", True)

        self._build()
        self.after(300, self._run)

    def _build(self):
        wrap = ctk.CTkFrame(self, fg_color="transparent")
        wrap.place(relx=0.5, rely=0.5, anchor="center")

        logo_row = ctk.CTkFrame(wrap, fg_color="transparent")
        logo_row.pack(pady=(0, 38))

        logo_bg = ctk.CTkFrame(logo_row, width=52, height=52,
                                fg_color=_BLUE, corner_radius=12)
        logo_bg.pack(side="left")
        logo_bg.pack_propagate(False)
        ctk.CTkLabel(logo_bg, text="🎓",
                     font=("Segoe UI Emoji", 24),
                     fg_color="transparent").place(relx=0.5, rely=0.5, anchor="center")

        txt = ctk.CTkFrame(logo_row, fg_color="transparent")
        txt.pack(side="left", padx=(14, 0))
        ctk.CTkLabel(txt, text=APP_NAME,
                     font=("Segoe UI", 20),
                     text_color=_WHT,
                     fg_color="transparent", anchor="w").pack(anchor="w")
        ctk.CTkLabel(txt, text="SYSTÈME DE GESTION UNIVERSITAIRE",
                     font=("Segoe UI", 8),
                     text_color=_SUB,
                     fg_color="transparent", anchor="w").pack(anchor="w", pady=(4, 0))

        self._spin = _Spinner(wrap, size=48)
        self._spin.pack(pady=(0, 22))

        prog = ctk.CTkFrame(wrap, fg_color="transparent")
        prog.pack(fill="x", pady=(0, 16))

        hdr = ctk.CTkFrame(prog, fg_color="transparent")
        hdr.pack(fill="x", pady=(0, 8))

        self._msg = ctk.CTkLabel(hdr, text="Initialisation du système…",
                                  font=("Segoe UI", 11),
                                  text_color=_SUB,
                                  fg_color="transparent", anchor="w")
        self._msg.pack(side="left")

        self._pct = ctk.CTkLabel(hdr, text="0%",
                                  font=("Segoe UI", 11),
                                  text_color=_PCT,
                                  fg_color="transparent", anchor="e")
        self._pct.pack(side="right")

        self._bar = ctk.CTkProgressBar(prog, width=360, height=6,
                                        corner_radius=20,
                                        fg_color=_TRK,
                                        progress_color=_BLUE)
        self._bar.set(0)
        self._bar.pack()

        grid = ctk.CTkFrame(wrap, fg_color="transparent")
        grid.pack(pady=(16, 0))
        grid.grid_columnconfigure(0, weight=1)
        grid.grid_columnconfigure(1, weight=1)

        for i, label in enumerate(self._STEPS):
            r, c = i // 2, i % 2
            card = ctk.CTkFrame(grid, fg_color=_BG2,
                                 corner_radius=8,
                                 border_width=1, border_color=_LINE,
                                 width=172, height=40)
            card.grid(row=r, column=c, padx=4, pady=4)
            card.pack_propagate(False)

            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.place(relx=0.08, rely=0.5, anchor="w")

            ico = ctk.CTkLabel(inner, text="○",
                                font=("Segoe UI", 12),
                                text_color=_LINE,
                                fg_color="transparent")
            ico.pack(side="left", padx=(0, 8))

            ctk.CTkLabel(inner, text=label,
                         font=("Segoe UI", 10),
                         text_color=_PEND,
                         fg_color="transparent").pack(side="left")

            self._step_lbl.append(ico)

        ctk.CTkLabel(wrap, text=f"v{APP_VERSION}  —  EduSmart Université",
                     font=("Segoe UI", 9),
                     text_color=_DIM,
                     fg_color="transparent").pack(pady=(28, 0))

    def _run(self):
        seq = [
            (0.22, "Connexion à la base de données…",      0),
            (0.45, "Vérification de l'authentification…",  1),
            (0.68, "Chargement des modules pédagogiques…", 2),
            (0.88, "Préparation des rapports…",             3),
            (1.00, "Démarrage en cours…",                   None),
        ]
        def run():
            for v, msg, step in seq:
                time.sleep(0.30)
                self.after(0, lambda v=v, m=msg, s=step: self._upd(v, m, s))
            time.sleep(0.32)
            self.after(0, self._finish)
        threading.Thread(target=run, daemon=True).start()

    def _upd(self, v, msg, step):
        if not self.winfo_exists():
            return
        self._bar.set(v)
        self._msg.configure(text=msg)
        self._pct.configure(text=f"{int(v * 100)}%")
        if step is not None and step < len(self._step_lbl):
            self._step_lbl[step].configure(text="✓", text_color=_BLU2)

    def _finish(self):
        if self._spin:
            self._spin.stop()
        if self.winfo_exists():
            self.destroy()
        self.on_done()


# ══════════════════════════════════════════════════════════════
#  LOADING SCREEN (après connexion)  — Design HTML de référence
#  Fond bleu foncé #1D4ED8 × Jaune #FDE047
# ══════════════════════════════════════════════════════════════
class LoadingScreen(ctk.CTkToplevel):

    _STEPS = [
        "Vérification des droits d'accès",
        "Chargement des données scolaires",
        "Synchronisation des modules",
        "Analyse IA — profil élèves",
        "Préparation du tableau de bord",
    ]
    _PCTS = [20, 42, 63, 82, 100]
    _MSGS = [
        "Vérification des droits d'accès…",
        "Chargement des données scolaires…",
        "Synchronisation des modules…",
        "Analyse IA — profil élèves…",
        "Préparation du tableau de bord…",
    ]

    def __init__(self, parent, user, on_done):
        super().__init__(parent)
        self.user    = user
        self.on_done = on_done
        self._step_frames = []
        self._step_icons  = []
        self._dot_alive   = True
        self._dot_on      = True

        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.overrideredirect(True)
        self.geometry(f"{sw}x{sh}+0+0")
        self.configure(fg_color=LS_BG)
        self.lift()
        self.attributes("-topmost", True)

        self._build()
        self._blink_dot()
        self.after(900, self._start_steps)

    # ── Construction ─────────────────────────────────────────
    def _build(self):
        from config import ROLES

        # Cercles décoratifs (fond)
        ctk.CTkFrame(self, width=200, height=200,
                     fg_color="#2563EB", corner_radius=100).place(x=-40, y=-40)
        ctk.CTkFrame(self, width=140, height=140,
                     fg_color="#FDE047", corner_radius=70).place(
            relx=1.0, x=-110, y=30)
        ctk.CTkFrame(self, width=220, height=220,
                     fg_color=LS_BG2, corner_radius=110).place(
            relx=1.0, x=-200, rely=1.0, y=-200)
        ctk.CTkFrame(self, width=120, height=120,
                     fg_color="#FDE047", corner_radius=60).place(
            x=-30, rely=1.0, y=-130)

        # Cercles concentriques (centre, très discrets)
        for r in [480, 350]:
            ring = ctk.CTkFrame(self, width=r, height=r,
                                 fg_color="transparent",
                                 border_width=1, border_color="#FFFFFF",
                                 corner_radius=r // 2)
            ring.place(relx=0.5, rely=0.5,
                       x=-r//2, y=-r//2)

        # Conteneur principal centré
        wrap = ctk.CTkFrame(self, fg_color="transparent",
                             width=400)
        wrap.place(relx=0.5, rely=0.5, anchor="center")
        wrap.pack_propagate(False)

        # ── Logo + titre app ─────────────────────────────────
        header = ctk.CTkFrame(wrap, fg_color="transparent")
        header.pack(pady=(0, 32))

        # Logo carré jaune 80×80 avec rings
        logo_outer = ctk.CTkFrame(header, width=80, height=80,
                                   fg_color=LS_YELLOW, corner_radius=20)
        logo_outer.pack()
        logo_outer.pack_propagate(False)
        ctk.CTkLabel(logo_outer, text="🎓",
                     font=("Segoe UI Emoji", 38),
                     fg_color="transparent",
                     text_color=LS_BG).place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(header, text="EduSmart",
                     font=("Segoe UI", 20, "bold"),
                     text_color=LS_WHITE,
                     fg_color="transparent").pack(pady=(12, 0))
        ctk.CTkLabel(header, text="Préparation de votre espace…",
                     font=("Segoe UI", 11),
                     text_color=LS_LT,
                     fg_color="transparent").pack(pady=(3, 0))

        # ── Badge utilisateur ─────────────────────────────────
        prenom = self.user.get("prenom", "") or ""
        nom    = self.user.get("nom",    "") or ""
        email  = self.user.get("email",  "") or ""
        initiales = ((prenom[:1] + nom[:1]) or "AD").upper()
        from config import ROLES
        role_txt  = ROLES.get(self.user.get("role", ""), "Utilisateur")

        badge_outer = ctk.CTkFrame(wrap, fg_color="#FFFFFF",
                                    corner_radius=25,
                                    border_width=1, border_color="#FFFFFF")
        badge_outer.configure(fg_color="#FFFFFF")
        # Simule rgba(255,255,255,.08) via un bleu légèrement plus clair
        badge = ctk.CTkFrame(wrap, fg_color="#2563EB",
                              corner_radius=25,
                              border_width=1, border_color="#3B82F6")
        badge.pack(pady=(0, 24), padx=0)

        badge_inner = ctk.CTkFrame(badge, fg_color="transparent")
        badge_inner.pack(padx=18, pady=10, fill="x")

        # Avatar jaune
        av = ctk.CTkFrame(badge_inner, width=32, height=32,
                           fg_color=LS_YELLOW, corner_radius=16)
        av.pack(side="left")
        av.pack_propagate(False)
        ctk.CTkLabel(av, text=initiales,
                     font=("Segoe UI", 11, "bold"),
                     fg_color="transparent",
                     text_color=LS_BG).place(relx=0.5, rely=0.5, anchor="center")

        info = ctk.CTkFrame(badge_inner, fg_color="transparent")
        info.pack(side="left", padx=(10, 6))
        ctk.CTkLabel(info, text=role_txt,
                     font=("Segoe UI", 11, "bold"),
                     text_color=LS_WHITE,
                     fg_color="transparent").pack(anchor="w")
        ctk.CTkLabel(info, text=email,
                     font=("Segoe UI", 9),
                     text_color=LS_LT,
                     fg_color="transparent").pack(anchor="w")

        # Point vert clignotant
        self._green_dot = ctk.CTkFrame(badge_inner, width=8, height=8,
                                        fg_color=LS_GREEN, corner_radius=4)
        self._green_dot.pack(side="left", padx=(4, 0))
        self._green_dot.pack_propagate(False)

        # ── Barre de progression ──────────────────────────────
        prog_frame = ctk.CTkFrame(wrap, fg_color="transparent")
        prog_frame.pack(fill="x", pady=(0, 16), padx=0)

        row = ctk.CTkFrame(prog_frame, fg_color="transparent")
        row.pack(fill="x", pady=(0, 6))
        self._msg_lbl = ctk.CTkLabel(row, text="Initialisation…",
                                      font=("Segoe UI", 11),
                                      text_color=LS_LT,
                                      fg_color="transparent", anchor="w")
        self._msg_lbl.pack(side="left")
        self._pct_lbl = ctk.CTkLabel(row, text="0%",
                                      font=("Segoe UI", 11, "bold"),
                                      text_color=LS_YELLOW,
                                      fg_color="transparent", anchor="e")
        self._pct_lbl.pack(side="right")

        self._bar = ctk.CTkProgressBar(prog_frame, width=380, height=8,
                                        corner_radius=20,
                                        fg_color="#3B82F6",
                                        progress_color=LS_YELLOW)
        self._bar.set(0)
        self._bar.pack()

        # ── Étapes ────────────────────────────────────────────
        steps_frame = ctk.CTkFrame(wrap, fg_color="transparent")
        steps_frame.pack(fill="x", pady=(16, 0))

        for label in self._STEPS:
            row_fr = ctk.CTkFrame(steps_frame, fg_color="#2563EB",
                                   corner_radius=10,
                                   border_width=1, border_color="#3B82F6")
            row_fr.pack(fill="x", pady=3)

            inner = ctk.CTkFrame(row_fr, fg_color="transparent")
            inner.pack(padx=14, pady=9, fill="x")

            ic = ctk.CTkFrame(inner, width=20, height=20,
                               fg_color="transparent",
                               border_width=2, border_color="#4B5563",
                               corner_radius=10)
            ic.pack(side="left")
            ic.pack_propagate(False)

            ctk.CTkLabel(inner, text=label,
                         font=("Segoe UI", 11),
                         text_color=LS_BF_LT,
                         fg_color="transparent").pack(side="left", padx=(10, 0))

            self._step_frames.append(row_fr)
            self._step_icons.append(ic)

        # ── Message "Tout est prêt" (caché initialement) ──────
        self._done_frame = ctk.CTkFrame(wrap, fg_color="#2E1A00",
                                         corner_radius=10,
                                         border_width=1, border_color="#FDE047")
        self._done_inner = ctk.CTkFrame(self._done_frame, fg_color="transparent")
        self._done_inner.pack(padx=18, pady=10)
        ctk.CTkLabel(self._done_inner, text="✓",
                     font=("Segoe UI", 16, "bold"),
                     text_color=LS_YELLOW,
                     fg_color="transparent").pack(side="left", padx=(0, 8))
        ctk.CTkLabel(self._done_inner,
                     text="Tout est prêt — redirection en cours…",
                     font=("Segoe UI", 12, "bold"),
                     text_color=LS_YELLOW,
                     fg_color="transparent").pack(side="left")

    # ── Animation dot ─────────────────────────────────────────
    def _blink_dot(self):
        if not self._dot_alive:
            return
        try:
            if not self.winfo_exists():
                return
            self._dot_on = not self._dot_on
            color = LS_GREEN if self._dot_on else "#1D4ED8"
            self._green_dot.configure(fg_color=color)
            self.after(750, self._blink_dot)
        except Exception:
            pass

    # ── Séquence de chargement ────────────────────────────────
    def _start_steps(self):
        self._current_step = 0
        self._current_pct  = 0
        self._next_step()

    def _next_step(self):
        if not self.winfo_exists():
            return
        i = self._current_step
        if i >= len(self._STEPS):
            self._show_done()
            return

        # Activer l'étape courante (fond légèrement plus clair + bordure jaune)
        self._step_frames[i].configure(fg_color="#2A4FA8",
                                        border_color="#FDE047")
        self._step_icons[i].configure(border_color=LS_YELLOW)
        self._msg_lbl.configure(text=self._MSGS[i])
        target = self._PCTS[i]
        self._animate_bar(self._current_pct, target, i)

    def _animate_bar(self, start, target, step_idx):
        if not self.winfo_exists():
            return
        if start >= target:
            # Étape terminée
            ic = self._step_icons[step_idx]
            for w in ic.winfo_children():
                w.destroy()
            ic.configure(fg_color=LS_YELLOW, border_color=LS_YELLOW)
            ctk.CTkLabel(ic, text="✓",
                         font=("Segoe UI", 9, "bold"),
                         text_color=LS_BG,
                         fg_color="transparent").place(relx=0.5, rely=0.5, anchor="center")

            self._current_pct  = target
            self._current_step += 1
            self.after(380, self._next_step)
            return

        nxt = min(start + 2, target)
        self._pct_lbl.configure(text=f"{nxt}%")
        self._bar.set(nxt / 100)
        self.after(20, lambda: self._animate_bar(nxt, target, step_idx))

    def _show_done(self):
        if not self.winfo_exists():
            return
        self._dot_alive = False
        self._done_frame.pack(pady=(16, 0), fill="x", padx=0)
        self.after(1200, self._finish)

    def _finish(self):
        if self.winfo_exists():
            self.destroy()
        self.on_done()
