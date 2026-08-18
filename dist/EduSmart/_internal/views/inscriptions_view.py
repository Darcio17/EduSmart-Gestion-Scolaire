"""EduSmart IA — Gestion des Inscriptions"""
import customtkinter as ctk
from datetime import datetime
from config import C, F
from models.models import get_all_classes,get_all_etudiants,get_etudiants_non_inscrits,inscrire_etudiant,get_etudiants_classe
from views.components import ELabel,EButton,EOptionMenu,EDivider,PageHeader,DataTable,EModal,r_text,show_toast

class InscriptionsView(ctk.CTkFrame):
    def __init__(self,parent,user):
        super().__init__(parent,fg_color=C["bg"],corner_radius=0)
        self.user=user; self.grid_columnconfigure(0,weight=1); self.grid_rowconfigure(2,weight=1)
        self._cls_map={c["nom"]:c["id"] for c in get_all_classes()}; self._build()

    def _build(self):
        top=ctk.CTkFrame(self,fg_color=C["gradient_dark"],corner_radius=0,height=76)
        top.grid(row=0,column=0,sticky="ew"); top.grid_propagate(False)
        ctk.CTkFrame(top,fg_color=C["gradient_light"],corner_radius=0,height=4).pack(side="bottom",fill="x")
        inner=ctk.CTkFrame(top,fg_color="transparent"); inner.pack(fill="both",expand=True,padx=28,pady=10)
        PageHeader(inner,"Inscriptions","Inscrivez les étudiants dans leurs classes.",
                   btn_label="Inscrire",btn_cmd=self._open_create,dark=True).pack(fill="x")
        EDivider(self).grid(row=0,column=0,sticky="ew",pady=(76,0))
        bar=ctk.CTkFrame(self,fg_color="transparent")
        bar.grid(row=1,column=0,padx=28,pady=(12,0),sticky="ew")
        ELabel(bar,"Classe :",style="caption_b",color=C["text_sub"]).pack(side="left",padx=(0,8))
        self._cls_var=ctk.StringVar()
        EOptionMenu(bar,values=list(self._cls_map.keys()) or ["—"],variable=self._cls_var,cmd=self._refresh,width=200).pack(side="left")
        cols=[("Matricule",1),("Nom",2),("Prénom",2),("Année scolaire",2),("Statut",1)]
        self._table=DataTable(self,cols)
        self._table.grid(row=2,column=0,padx=28,pady=(10,24),sticky="nsew")

    def _refresh(self,_=None):
        cls_id=self._cls_map.get(self._cls_var.get())
        if not cls_id: return
        data=get_etudiants_classe(cls_id)
        self._table.render(data,[r_text("matricule",color=C["primary"],bold=True),r_text("nom"),r_text("prenom"),r_text("annee_scolaire"),r_text("statut")])

    def _open_create(self): InscriptionModal(self,on_save=self._refresh)

class InscriptionModal(EModal):
    def __init__(self,parent,on_save=None):
        super().__init__(parent,"Nouvelle inscription",width=460,height=380)
        self._on_save=on_save
        etu=get_etudiants_non_inscrits()
        self._etu_map={f"{e['matricule']} — {e['nom']} {e['prenom']}":e["id"] for e in etu}
        cls=get_all_classes(); self._cls_map={c["nom"]:c["id"] for c in cls}
        etu_labels=list(self._etu_map.keys()) or ["Aucun étudiant disponible"]
        self._etu=self.field("Étudiant non inscrit *",values=etu_labels)
        self._cls=self.field("Classe *",values=list(self._cls_map.keys()) or ["—"])
        self._ann=self.field("Année scolaire *",default=f"{datetime.now().year}-{datetime.now().year+1}")
        self.actions(self._save,save_label="Inscrire")

    def _save(self):
        eid=self._etu_map.get(self._etu.get()); cid=self._cls_map.get(self._cls.get()); ann=self._ann.get().strip()
        if not eid or not cid or not ann: show_toast(self,"Tous les champs sont obligatoires.",success=False); return
        ok,msg=inscrire_etudiant(eid,cid,ann)
        if ok:
            if self._on_save: self._on_save()
            self.destroy()
        else: show_toast(self,f"Erreur : {msg}",success=False)
