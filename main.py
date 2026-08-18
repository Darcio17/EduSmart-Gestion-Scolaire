"""
EduSmart Université v3.0 — Point d'entrée principal
"""
import sys
import os
import customtkinter as ctk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

from database.db import init_database
init_database()

if __name__ == "__main__":
    from views.home_view import HomeView
    from views.splash_view import SplashScreen

    # HomeView est la fenêtre racine permanente
    app = HomeView()
    app.withdraw()   # Masquée pendant le splash

    def on_splash_done():
        app.deiconify()
        app.state("zoomed")
        app.lift()
        app.focus_force()

    SplashScreen(app, on_done=on_splash_done)
    app.mainloop()
