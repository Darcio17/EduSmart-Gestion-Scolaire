"""
EduSmart Université — Page de connexion
CTkToplevel (dialogue plein écran), sans identifiants pré-remplis
"""
import customtkinter as ctk
from config import C, F, APP_NAME, APP_VERSION
from models.models import authenticate

BG      = "#0B1628"
BG2     = "#0E1B30"
BG3     = "#142645"
LINE    = "#1A2F4A"
BLUE    = "#2563EB"
BLUE_H  = "#3B82F6"
BLUE_D  = "#1D4ED8"
MID     = "#64748B"
WHITE   = "#FFFFFF"


class LoginPage(ctk.CTkToplevel):
    """
    Page de connexion plein écran — appelée depuis HomeView.
    Aucun identifiant pré-rempli pour des raisons de sécurité.
    """

    def __init__(self, parent, on_success, on_back):
        super().__init__(parent)
        self.on_success = on_success
        self.on_back    = on_back

        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"{sw}x{sh}+0+0")
        self.title(APP_NAME)
        self.configure(fg_color=BG)
        self.after(30, lambda: self.state("zoomed"))
        self.lift()
        self.focus_force()

        self._build()

    def _build(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)   # gauche branding
        self.grid_columnconfigure(1, weight=0)   # droite formulaire

        # ── PANNEAU GAUCHE — Branding ───────────────────────────
        left = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        left.grid(row=0, column=0, sticky="nsew")
        left.grid_rowconfigure(0, weight=1)
        left.grid_columnconfigure(0, weight=1)

        # Barre latérale bleue
        ctk.CTkFrame(left, width=5, fg_color=BLUE,
                     corner_radius=0).place(x=0, rely=0, relheight=1)

        brand = ctk.CTkFrame(left, fg_color="transparent")
        brand.place(relx=0.5, rely=0.47, anchor="center")

        # Logo multi-couches 3D
        halo_out = ctk.CTkFrame(brand, width=140, height=140,
                                 fg_color="#060D1A", corner_radius=70)
        halo_out.pack()
        halo_out.pack_propagate(False)

        halo_mid = ctk.CTkFrame(halo_out, width=118, height=118,
                                 fg_color=BG3, corner_radius=59)
        halo_mid.place(relx=0.5, rely=0.5, anchor="center")
        halo_mid.pack_propagate(False)

        halo_in = ctk.CTkFrame(halo_mid, width=96, height=96,
                                fg_color=BG2, corner_radius=48,
                                border_width=2, border_color=BLUE)
        halo_in.place(relx=0.5, rely=0.5, anchor="center")
        halo_in.pack_propagate(False)

        ctk.CTkLabel(halo_in, text="🎓",
                     font=("Segoe UI Emoji", 44),
                     fg_color="transparent").place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(brand, text=APP_NAME,
                     font=("Segoe UI", 30, "bold"),
                     text_color=WHITE,
                     fg_color="transparent").pack(pady=(22, 4))

        sub = ctk.CTkFrame(brand, fg_color="transparent")
        sub.pack()
        ctk.CTkLabel(sub, text="Gestion Universitaire ",
                     font=("Segoe UI", 11),
                     text_color=MID,
                     fg_color="transparent").pack(side="left")
        ctk.CTkLabel(sub, text="Intelligente",
                     font=("Segoe UI", 11, "bold"),
                     text_color=BLUE,
                     fg_color="transparent").pack(side="left")

        # Séparateur
        sep = ctk.CTkFrame(brand, fg_color="transparent")
        sep.pack(pady=24)
        ctk.CTkFrame(sep, width=60, height=1,
                     fg_color=LINE, corner_radius=0).pack(side="left")
        ctk.CTkFrame(sep, width=7, height=7,
                     fg_color=BLUE, corner_radius=4).pack(side="left", padx=8)
        ctk.CTkFrame(sep, width=60, height=1,
                     fg_color=LINE, corner_radius=0).pack(side="left")

        # Features list
        features = [
            ("◉", "Gestion complète des dossiers étudiants"),
            ("▦", "Suivi des promotions et inscriptions"),
            ("◧", "Notes, absences et relevés de notes"),
            ("⬡", "Prédictions IA et analyse de risque"),
        ]
        for ico, txt in features:
            row = ctk.CTkFrame(brand, fg_color="transparent")
            row.pack(fill="x", pady=4)
            ctk.CTkLabel(row, text=ico,
                         font=("Segoe UI", 10, "bold"),
                         text_color=BLUE,
                         fg_color="transparent", width=20).pack(side="left")
            ctk.CTkLabel(row, text=txt,
                         font=("Segoe UI", 10),
                         text_color=MID,
                         fg_color="transparent", anchor="w").pack(side="left", padx=(8, 0))

        # Lien retour accueil
        ctk.CTkButton(
            left, text="← Retour à l'accueil",
            fg_color="transparent", hover_color=BG3,
            text_color=MID, font=("Segoe UI", 9),
            height=30, corner_radius=6,
            command=self._back).place(relx=0.5, rely=0.93, anchor="center")

        ctk.CTkLabel(left,
                     text=f"© 2025 EduSmart Solutions  —  v{APP_VERSION}",
                     font=("Segoe UI", 8),
                     text_color=LINE,
                     fg_color="transparent").place(relx=0.5, rely=0.97, anchor="center")

        # ── PANNEAU DROIT — Formulaire ──────────────────────────
        right = ctk.CTkFrame(self, fg_color=C["white"],
                              corner_radius=0, width=480)
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_propagate(False)
        right.grid_rowconfigure(0, weight=1)
        right.grid_columnconfigure(0, weight=1)

        # Trait de séparation
        ctk.CTkFrame(right, width=1, fg_color=C["border"],
                     corner_radius=0).place(x=0, rely=0, relheight=1)

        form = ctk.CTkFrame(right, fg_color="transparent")
        form.place(relx=0.5, rely=0.48, anchor="center")

        # ── Titre ──
        ctk.CTkLabel(form, text="Connexion",
                     font=("Segoe UI", 28, "bold"),
                     text_color=C["text"],
                     fg_color="transparent").pack(anchor="w")
        ctk.CTkLabel(form, text="Entrez vos identifiants pour accéder à votre espace.",
                     font=("Segoe UI", 10),
                     text_color=C["text_sub"],
                     fg_color="transparent").pack(anchor="w", pady=(4, 34))

        # ── Email ──
        ctk.CTkLabel(form, text="Adresse e-mail",
                     font=("Segoe UI", 10, "bold"),
                     text_color=C["text_sub"],
                     fg_color="transparent", anchor="w").pack(fill="x")
        self._email = ctk.CTkEntry(
            form, width=380, height=48, corner_radius=10,
            fg_color=C["input_bg"],
            border_color=C["border"], border_width=1,
            text_color=C["text"],
            placeholder_text="votre@universite.cd",
            placeholder_text_color=C["text_muted"],
            font=("Segoe UI", 11))
        self._email.pack(pady=(6, 18))
        self._email.bind("<FocusIn>",
                         lambda e: self._email.configure(border_color=C["border_focus"]))
        self._email.bind("<FocusOut>",
                         lambda e: self._email.configure(border_color=C["border"]))

        # ── Mot de passe ──
        ctk.CTkLabel(form, text="Mot de passe",
                     font=("Segoe UI", 10, "bold"),
                     text_color=C["text_sub"],
                     fg_color="transparent", anchor="w").pack(fill="x")
        self._pwd = ctk.CTkEntry(
            form, width=380, height=48, corner_radius=10,
            fg_color=C["input_bg"],
            border_color=C["border"], border_width=1,
            text_color=C["text"],
            placeholder_text="••••••••",
            placeholder_text_color=C["text_muted"],
            font=("Segoe UI", 11), show="•")
        self._pwd.pack(pady=(6, 8))
        self._pwd.bind("<FocusIn>",
                       lambda e: self._pwd.configure(border_color=C["border_focus"]))
        self._pwd.bind("<FocusOut>",
                       lambda e: self._pwd.configure(border_color=C["border"]))

        # ── Message erreur ──
        self._err = ctk.CTkLabel(form, text="",
                                  font=("Segoe UI", 10),
                                  text_color=C["danger"],
                                  fg_color="transparent")
        self._err.pack(pady=(6, 16))

        # ── Bouton 3D ──
        btn_shadow = ctk.CTkFrame(form, fg_color=BLUE_D, corner_radius=12)
        btn_shadow.pack(fill="x")
        self._btn = ctk.CTkButton(
            btn_shadow, text="Se connecter",
            width=380, height=50,
            corner_radius=10,
            fg_color=BLUE, hover_color=BLUE_H,
            text_color=WHITE,
            font=("Segoe UI", 13, "bold"),
            command=self._login)
        self._btn.pack(padx=0, pady=(0, 4))
        self._btn.bind("<ButtonPress-1>",   lambda e: self._btn.pack_configure(pady=(4, 0)))
        self._btn.bind("<ButtonRelease-1>", lambda e: self._btn.pack_configure(pady=(0, 4)))

        # Bindings clavier
        self._email.bind("<Return>", lambda e: self._pwd.focus())
        self._pwd.bind("<Return>",   lambda e: self._login())
        self.bind("<Escape>",        lambda e: self._back())

        # Focus auto sur email
        self.after(100, self._email.focus)

    def _login(self):
        email = self._email.get().strip()
        pwd   = self._pwd.get().strip()
        if not email or not pwd:
            self._err.configure(text="Veuillez renseigner tous les champs.")
            return
        self._btn.configure(text="Vérification…", state="disabled")
        self._err.configure(text="")
        self.after(80, lambda: self._do_login(email, pwd))

    def _do_login(self, email, pwd):
        user = authenticate(email, pwd)
        if user:
            self.withdraw()
            from views.splash_view import LoadingScreen
            LoadingScreen(self, user, on_done=lambda: self._open_main(user))
        else:
            self._err.configure(
                text="Identifiants incorrects. Vérifiez votre e-mail et mot de passe.")
            self._btn.configure(text="Se connecter", state="normal")
            self.deiconify()
            self.after(50, self._pwd.focus)

    def _open_main(self, user):
        self.destroy()
        self.on_success(user)

    def _back(self):
        self.destroy()
        self.on_back()
