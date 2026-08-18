"""EduSmart IA — Gestion des Enseignants"""
import customtkinter as ctk
from config import C, F
from models.models import get_all_enseignants, create_enseignant, delete_enseignant
from views.components import ELabel,EButton,EDivider,PageHeader,DataTable,EModal,r_text,show_toast,show_confirm

class EnseignantsView(ctk.CTkFrame):
    def __init__(self, parent, user):
        super().__init__(parent, fg_color=C["bg"], corner_radius=0)
        self.user=user; self.grid_columnconfigure(0,weight=1); self.grid_rowconfigure(1,weight=1)
        self._build(); self._refresh()

    def _build(self):
        top=ctk.CTkFrame(self,fg_color=C["gradient_dark"],corner_radius=0,height=76)
        top.grid(row=0,column=0,sticky="ew"); top.grid_propagate(False)
        ctk.CTkFrame(top,fg_color=C["gradient_light"],corner_radius=0,height=4).pack(side="bottom",fill="x")
        inner=ctk.CTkFrame(top,fg_color="transparent")
        inner.pack(fill="both",expand=True,padx=28,pady=10)
        PageHeader(inner,"Enseignants","Personnel enseignant de l'établissement.",
                   btn_label="Nouvel enseignant",btn_cmd=self._open_create,dark=True).pack(fill="x")
        EDivider(self).grid(row=0,column=0,sticky="ew",pady=(76,0))
        cols=[("Nom",2),("Prénom",2),("Email",3),("Téléphone",1),("Spécialité",2),("Actions",1)]
        self._table=DataTable(self,cols)
        self._table.grid(row=1,column=0,padx=28,pady=(12,24),sticky="nsew")

    def _refresh(self):
        data=get_all_enseignants()
        def act(row,cell):
            EButton(cell,"Supprimer",variant="danger",icon="✕",height=30,
                    cmd=lambda r=row: show_confirm(self,"Supprimer",f"Supprimer {r['nom']} {r['prenom']} ?",
                    on_yes=lambda:[delete_enseignant(r["id"]),show_toast(self,"Enseignant supprimé."),self._refresh()])
                    ).pack(pady=6,anchor="w")
        self._table.render(data,[r_text("nom"),r_text("prenom"),r_text("email",color=C["text_sub"]),
                                  r_text("telephone"),r_text("specialite"),act])

    def _open_create(self): EnseignantModal(self, on_save=self._refresh)

class EnseignantModal(EModal):
    def __init__(self, parent, on_save=None):
        super().__init__(parent,"Nouvel enseignant",width=480,height=500)
        self._on_save=on_save
        self._nom=self.field("Nom *"); self._prenom=self.field("Prénom *"); self._email=self.field("Email *")
        self._tel=self.field("Téléphone"); self._spec=self.field("Spécialité"); self._date=self.field("Date d'embauche (AAAA-MM-JJ)")
        self.actions(self._save)

    def _save(self):
        if not self._nom.get() or not self._email.get():
            show_toast(self,"Nom et email obligatoires.",success=False); return
        ok,msg=create_enseignant(self._nom.get(),self._prenom.get(),self._email.get(),self._tel.get(),self._spec.get(),self._date.get())
        if ok:
            if self._on_save: self._on_save()
            self.destroy()
        else: show_toast(self,f"Erreur : {msg}",success=False)
