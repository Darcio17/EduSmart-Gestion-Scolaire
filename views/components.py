"""
EduSmart IA — Composants UI
Thème blanc professionnel, épuré
"""
import customtkinter as ctk
from config import C, F


# ══════════════════════════════════════════════════════════════
#  PRIMITIVES
# ══════════════════════════════════════════════════════════════

def _label(parent, text, style="body", color=None, **kw):
    return ctk.CTkLabel(parent, text=text, font=F.get(style, F["body"]),
                        text_color=color or C["text"],
                        fg_color="transparent", **kw)


class ELabel(ctk.CTkLabel):
    def __init__(self, parent, text, style="body", color=None, **kw):
        super().__init__(parent, text=text, font=F.get(style, F["body"]),
                         text_color=color or C["text"],
                         fg_color="transparent", **kw)


class EEntry(ctk.CTkEntry):
    def __init__(self, parent, placeholder="", show=None, **kw):
        cfg = dict(height=42, corner_radius=8,
                   fg_color=C["input_bg"],
                   border_color=C["border"], border_width=1,
                   text_color=C["text"],
                   placeholder_text_color=C["text_muted"],
                   font=F["body"])
        if placeholder:
            cfg["placeholder_text"] = placeholder
        if show:
            cfg["show"] = show
        cfg.update(kw)
        super().__init__(parent, **cfg)
        self.bind("<FocusIn>",  lambda e: self.configure(border_color=C["border_focus"]))
        self.bind("<FocusOut>", lambda e: self.configure(border_color=C["border"]))


class EOptionMenu(ctk.CTkOptionMenu):
    def __init__(self, parent, values, variable=None, cmd=None, width=None, **kw):
        cfg = dict(values=values or ["—"],
                   fg_color=C["input_bg"],
                   button_color=C["border_2"],
                   button_hover_color=C["primary"],
                   text_color=C["text"],
                   dropdown_fg_color=C["white"],
                   dropdown_hover_color=C["primary_muted"],
                   dropdown_text_color=C["text"],
                   font=F["body"],
                   dropdown_font=F["body"],
                   corner_radius=8,
                   dynamic_resizing=False)
        if variable:
            cfg["variable"] = variable
        if cmd:
            cfg["command"] = cmd
        if width:
            cfg["width"] = width
        cfg.update(kw)
        super().__init__(parent, **cfg)


class EButton(ctk.CTkButton):
    _VARIANTS = {
        "primary": (C["primary"],       C["primary_dark"],  C["text_white"]),
        "ghost":   (C["surface"],       C["bg"],            C["text_2"]),
        "outline": ("transparent",      C["primary_light"], C["primary"]),
        "danger":  (C["danger"],        "#B91C1C",          C["text_white"]),
        "success": (C["success"],       "#15803D",          C["text_white"]),
        "muted":   (C["surface_2"],     C["border"],        C["text_sub"]),
        "yellow":  (C["yellow"],        C["gold"],          C["text_white"]),
        "sidebar": ("transparent",      "#243352",          C["text_sidebar"]),
        "sidebar_active": ("#293959",  "#344668",           "#FFFFFF"),
    }

    def __init__(self, parent, text, variant="primary", icon="",
                 height=40, width=None, cmd=None, **kw):
        fg, hover, tc = self._VARIANTS.get(variant, self._VARIANTS["primary"])
        label = f"{icon}  {text}" if icon else text
        cfg = dict(text=label, height=height, corner_radius=8,
                   fg_color=fg, hover_color=hover,
                   text_color=tc, font=F["body_b"],
                   command=cmd, border_width=0)
        if width:
            cfg["width"] = width
        cfg.update(kw)
        super().__init__(parent, **cfg)


class EDivider(ctk.CTkFrame):
    def __init__(self, parent, color=None, **kw):
        super().__init__(parent, height=1, corner_radius=0,
                         fg_color=color or C["border"], **kw)


class ECard(ctk.CTkFrame):
    """Carte blanche avec ombre simulée via bordure."""
    def __init__(self, parent, accent=None, radius=12, **kw):
        super().__init__(parent, fg_color=C["surface"], corner_radius=radius,
                         border_width=1, border_color=C["border"], **kw)
        if accent:
            bar = ctk.CTkFrame(self, height=4, fg_color=accent, corner_radius=0)
            bar.pack(fill="x", side="top")


class EBadge(ctk.CTkLabel):
    _PRESETS = {
        "primary": (C["primary"],  C["primary_light"]),
        "success": (C["success"],  C["success_light"]),
        "warning": (C["warning"],  C["warning_light"]),
        "danger":  (C["danger"],   C["danger_light"]),
        "muted":   (C["text_sub"], C["surface_2"]),
        "purple":  (C["purple"],   C["purple_light"]),
        "yellow":  (C["gold"],     C["yellow_light"]),
    }

    def __init__(self, parent, text, preset="primary", **kw):
        tc, bg = self._PRESETS.get(preset, self._PRESETS["primary"])
        super().__init__(parent, text=f"  {text}  ",
                         font=F["caption_b"], text_color=tc,
                         fg_color=bg, corner_radius=4, **kw)


# ══════════════════════════════════════════════════════════════
#  PAGE HEADER
# ══════════════════════════════════════════════════════════════

class PageHeader(ctk.CTkFrame):
    def __init__(self, parent, title, subtitle="",
                 btn_label=None, btn_icon="+", btn_cmd=None, dark=False):
        super().__init__(parent, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)

        left = ctk.CTkFrame(self, fg_color="transparent")
        left.grid(row=0, column=0, sticky="w")

        title_color = C["text_white"] if dark else C["text"]
        sub_color   = C["yellow_light"] if dark else C["text_sub"]

        ELabel(left, title, style="h2", color=title_color).pack(anchor="w")
        if subtitle:
            ELabel(left, subtitle, style="caption",
                   color=sub_color).pack(anchor="w", pady=(2, 0))

        if btn_label and btn_cmd:
            btn_variant = "yellow" if dark else "primary"
            EButton(self, btn_label, icon=btn_icon, cmd=btn_cmd,
                    height=38, width=220,
                    variant=btn_variant).grid(row=0, column=1, sticky="e")


# ══════════════════════════════════════════════════════════════
#  KPI CARD
# ══════════════════════════════════════════════════════════════

class KPICard(ctk.CTkFrame):
    def __init__(self, parent, label, value, icon="", accent=None,
                 sub_label="", **kw):
        color = accent or C["primary"]
        super().__init__(parent, fg_color=C["surface"],
                         corner_radius=12, border_width=1,
                         border_color=C["border"], **kw)

        # Barre de couleur gauche
        bar = ctk.CTkFrame(self, width=4, fg_color=color, corner_radius=0)
        bar.pack(side="left", fill="y")
        bar.pack_propagate(False)

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=16, pady=14)

        # Ligne icône + label
        top = ctk.CTkFrame(body, fg_color="transparent")
        top.pack(fill="x")

        ic_bg = {
            C["primary"]:  C["primary_light"],
            C["success"]:  C["success_light"],
            C["warning"]:  C["warning_light"],
            C["danger"]:   C["danger_light"],
            C["purple"]:   C["purple_light"],
            C["cyan"]:     C["cyan_light"],
            C["text_sub"]: C["surface_2"],
        }.get(color, C["primary_light"])

        ic_frame = ctk.CTkFrame(top, width=36, height=36,
                                 fg_color=ic_bg, corner_radius=8)
        ic_frame.pack(side="left")
        ic_frame.pack_propagate(False)

        ELabel(ic_frame, icon, style="body_b", color=color).place(
            relx=0.5, rely=0.5, anchor="center")

        ELabel(body, str(value), style="h2", color=C["text"]).pack(
            anchor="w", pady=(10, 0))
        ELabel(body, label, style="caption", color=C["text_sub"]).pack(anchor="w")
        if sub_label:
            ELabel(body, sub_label, style="micro", color=C["text_muted"]).pack(anchor="w")


# ══════════════════════════════════════════════════════════════
#  BARRE DE RECHERCHE
# ══════════════════════════════════════════════════════════════

class SearchBar(ctk.CTkFrame):
    def __init__(self, parent, placeholder="Rechercher…", on_change=None, **kw):
        super().__init__(parent, fg_color="transparent", **kw)
        self.var = ctk.StringVar()
        if on_change:
            self.var.trace_add("write", lambda *_: on_change(self.var.get()))
        EEntry(self, textvariable=self.var,
               placeholder=f"  🔍   {placeholder}").pack(fill="x")

    def get(self):
        return self.var.get()


# ══════════════════════════════════════════════════════════════
#  TABLE DONNÉES
# ══════════════════════════════════════════════════════════════

class DataTable(ctk.CTkFrame):
    """
    Tableau professionnel avec header épinglé, lignes alternées, scroll.
    columns = [("Titre", weight), ...]
    """
    def __init__(self, parent, columns, **kw):
        super().__init__(parent, fg_color=C["surface"],
                         corner_radius=12, border_width=1,
                         border_color=C["border"], **kw)
        self.columns  = columns
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header — fond bleu pâle pour contraste avec fond jaune
        hdr = ctk.CTkFrame(self, fg_color=C["primary_muted"],
                            corner_radius=0, height=40)
        hdr.grid(row=0, column=0, sticky="ew")
        hdr.grid_propagate(False)
        for i, (title, w) in enumerate(columns):
            hdr.grid_columnconfigure(i, weight=w)
            ELabel(hdr, title, style="caption_b",
                   color=C["primary_dark"], anchor="w").grid(
                row=0, column=i, padx=16, pady=0, sticky="ew")
        EDivider(hdr, color=C["primary_light"]).grid(
            row=1, column=0, columnspan=len(columns), sticky="ew")

        # Body scrollable
        self._body = ctk.CTkScrollableFrame(
            self, fg_color="transparent",
            scrollbar_button_color=C["border_2"],
            scrollbar_button_hover_color=C["primary"])
        self._body.grid(row=1, column=0, sticky="nsew")
        for i, (_, w) in enumerate(columns):
            self._body.grid_columnconfigure(i, weight=w)

        # Footer
        foot = ctk.CTkFrame(self, fg_color=C["surface_2"],
                             corner_radius=0, height=32)
        foot.grid(row=2, column=0, sticky="ew")
        self._count = ELabel(foot, "", style="caption", color=C["text_muted"])
        self._count.pack(side="right", padx=16, pady=6)

    def render(self, rows, renderers):
        """
        rows      : list of dicts
        renderers : list of fn(row_dict, cell_frame) → None
        """
        for w in self._body.winfo_children():
            w.destroy()

        if not rows:
            ctk.CTkFrame(self._body, height=1, fg_color="transparent").grid(
                row=0, column=0)
            ELabel(self._body, "Aucune donnée à afficher.",
                   style="body", color=C["text_muted"]).grid(
                row=1, column=0, columnspan=len(self.columns), pady=48)
            self._count.configure(text="0 enregistrement")
            return

        for r, row in enumerate(rows):
            bg = C["surface"] if r % 2 == 0 else C["surface_2"]
            # Ligne de séparation légère
            if r > 0:
                sep = ctk.CTkFrame(self._body, height=1,
                                   fg_color=C["border"], corner_radius=0)
                sep.grid(row=r * 2 - 1, column=0,
                         columnspan=len(self.columns), sticky="ew")

            for c, fn in enumerate(renderers):
                cell = ctk.CTkFrame(self._body, fg_color=bg, corner_radius=0)
                cell.grid(row=r * 2, column=c,
                          padx=(16 if c == 0 else 0, 0),
                          pady=0, sticky="ew")
                fn(row, cell)

        self._count.configure(text=f"{len(rows)} enregistrement(s)")


# ══════════════════════════════════════════════════════════════
#  MODALE
# ══════════════════════════════════════════════════════════════

class EModal(ctk.CTkToplevel):
    def __init__(self, parent, title, width=540, height=580):
        super().__init__(parent)
        self.title(title)
        self.geometry(f"{width}x{height}")
        self.resizable(False, False)
        self.configure(fg_color=C["bg"])
        self.grab_set()
        self.focus_set()

        # Centrer sur parent
        self.update_idletasks()
        px = parent.winfo_rootx() + parent.winfo_width()  // 2
        py = parent.winfo_rooty() + parent.winfo_height() // 2
        self.geometry(f"{width}x{height}+{px-width//2}+{py-height//2}")

        # Header
        hdr = ctk.CTkFrame(self, fg_color=C["surface"],
                            height=56, corner_radius=0)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)

        left = ctk.CTkFrame(hdr, fg_color="transparent")
        left.pack(side="left", fill="y", padx=20)
        ctk.CTkFrame(left, width=4, fg_color=C["primary"],
                     corner_radius=2).pack(side="left", fill="y", padx=(0,12), pady=12)
        ELabel(left, title, style="h3").pack(side="left")

        EButton(hdr, "✕", variant="ghost", height=32, width=32,
                cmd=self.destroy).pack(side="right", padx=12, pady=12)

        EDivider(self).pack(fill="x")

        # Body
        self.body = ctk.CTkScrollableFrame(
            self, fg_color="transparent",
            scrollbar_button_color=C["border_2"])
        self.body.pack(fill="both", expand=True, padx=28, pady=20)
        self.body.grid_columnconfigure(0, weight=1)
        self._row = 0

    def field(self, label, values=None, show=None, default="", multiline=False):
        ELabel(self.body, label, style="caption_b",
               color=C["text_sub"], anchor="w").grid(
            row=self._row, column=0, sticky="ew", pady=(12, 4))
        self._row += 1

        if values is not None:
            w = EOptionMenu(self.body, values=values)
            if default:
                w.set(str(default))
        elif multiline:
            w = ctk.CTkTextbox(self.body, height=80,
                                fg_color=C["input_bg"],
                                border_color=C["border"], border_width=1,
                                text_color=C["text"], font=F["body"],
                                corner_radius=8)
        else:
            w = EEntry(self.body, show=show)
            if default:
                w.insert(0, str(default))

        w.grid(row=self._row, column=0, sticky="ew")
        self._row += 1
        return w

    def actions(self, save_cmd, save_label="Enregistrer", save_icon="✓"):
        EDivider(self.body).grid(row=self._row, column=0,
                                  sticky="ew", pady=(20, 0))
        self._row += 1
        row = ctk.CTkFrame(self.body, fg_color="transparent")
        row.grid(row=self._row, column=0, sticky="ew", pady=(12, 4))
        row.grid_columnconfigure((0, 1), weight=1)
        EButton(row, "Annuler", variant="ghost",
                cmd=self.destroy).grid(row=0, column=0, sticky="ew", padx=(0, 8))
        EButton(row, save_label, icon=save_icon,
                cmd=save_cmd).grid(row=0, column=1, sticky="ew", padx=(8, 0))
        self._row += 1


# ══════════════════════════════════════════════════════════════
#  TOAST & CONFIRM
# ══════════════════════════════════════════════════════════════

def show_toast(parent, msg, success=True, ms=3500):
    color  = C["success"] if success else C["danger"]
    icon   = "✓" if success else "✕"
    notif  = ctk.CTkFrame(parent, fg_color=color, corner_radius=10,
                           border_width=0)
    notif.place(relx=1.0, rely=1.0, anchor="se", x=-24, y=-24)
    ctk.CTkLabel(notif, text=f"   {icon}   {msg}   ",
                 font=F["body_b"], text_color=C["text_white"]).pack(padx=4, pady=12)
    parent.after(ms, lambda: notif.destroy() if notif.winfo_exists() else None)


def show_confirm(parent, title, msg, on_yes):
    dlg = ctk.CTkToplevel(parent)
    dlg.title(title)
    dlg.geometry("420x200")
    dlg.resizable(False, False)
    dlg.configure(fg_color=C["surface"])
    dlg.grab_set()
    dlg.update_idletasks()
    px = parent.winfo_rootx() + parent.winfo_width()  // 2 - 210
    py = parent.winfo_rooty() + parent.winfo_height() // 2 - 100
    dlg.geometry(f"420x200+{px}+{py}")

    body = ctk.CTkFrame(dlg, fg_color="transparent")
    body.pack(fill="both", expand=True, padx=28, pady=24)
    ELabel(body, title, style="h3", color=C["danger"]).pack(anchor="w")
    ELabel(body, msg,   style="body", color=C["text_sub"]).pack(anchor="w", pady=(6,20))
    row = ctk.CTkFrame(body, fg_color="transparent")
    row.pack(fill="x")
    row.grid_columnconfigure((0,1), weight=1)
    EButton(row, "Annuler", variant="ghost",
            cmd=dlg.destroy).grid(row=0, column=0, sticky="ew", padx=(0,8))
    EButton(row, "Confirmer", variant="danger",
            cmd=lambda: [on_yes(), dlg.destroy()]).grid(row=0, column=1, sticky="ew", padx=(8,0))


# ══════════════════════════════════════════════════════════════
#  RENDERERS STANDARDS (helpers pour DataTable)
# ══════════════════════════════════════════════════════════════

def r_text(key, style="body", color=None, bold=False):
    """Renderer texte standard."""
    def fn(row, cell):
        val = str(row.get(key, "—") or "—")
        ELabel(cell, val,
               style="body_b" if bold else style,
               color=color or C["text"],
               anchor="w").pack(anchor="w", padx=0, pady=8)
    return fn


def r_badge(key, mapping=None):
    """
    Renderer badge.
    mapping = {value: preset_str}  ex: {True: "success", False: "danger"}
    """
    def fn(row, cell):
        val = row.get(key)
        if mapping:
            preset = mapping.get(val, "muted")
            EBadge(cell, str(val), preset=preset).pack(pady=8, anchor="w")
        else:
            EBadge(cell, str(val) if val is not None else "—").pack(pady=8, anchor="w")
    return fn


def r_note(key="valeur"):
    def fn(row, cell):
        val = row.get(key, 0) or 0
        preset = "success" if val >= 10 else "danger"
        EBadge(cell, f"{val} / 20", preset=preset).pack(pady=8, anchor="w")
    return fn
