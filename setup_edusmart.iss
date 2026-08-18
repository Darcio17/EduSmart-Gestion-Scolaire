; ============================================================
;  EduSmart Université — Script Inno Setup v3.0
;  Darcy Massengo.inc  |  2025-2026
; ============================================================

#define AppName        "EduSmart Université"
#define AppVersion     "3.0.0"
#define AppPublisher   "Darcy Massengo.inc"
#define AppURL         "https://edusmart-solutions.com"
#define AppExeName     "EduSmart.exe"
#define AppId          "{{A1B2C3D4-E5F6-7890-ABCD-EF1234567890}"

[Setup]
AppId                   = {#AppId}
AppName                 = {#AppName}
AppVersion              = {#AppVersion}
AppPublisher            = {#AppPublisher}
AppPublisherURL         = {#AppURL}
AppSupportURL           = {#AppURL}
AppUpdatesURL           = {#AppURL}
AppCopyright            = Copyright (c) 2025-2026 {#AppPublisher}

; Répertoire d'installation par défaut
DefaultDirName          = {autopf}\{#AppName}
DefaultGroupName        = {#AppName}

; Fichier de sortie
OutputDir               = ..\Output
OutputBaseFilename      = EduSmart_Setup_v3.0

; Icône de l'installateur
SetupIconFile           = assets\edusmart.ico
UninstallDisplayIcon    = {app}\{#AppExeName}
UninstallDisplayName    = {#AppName} v{#AppVersion}

; Compression maximale
Compression             = lzma2/ultra64
SolidCompression        = yes
LZMAUseSeparateProcess  = yes

; Interface
WizardStyle             = modern
WizardSizePercent       = 110
WizardResizable         = no

; Droits nécessaires
PrivilegesRequired      = admin
PrivilegesRequiredOverridesAllowed = commandline

; Langue
ShowLanguageDialog      = no

; Fichier de licence
LicenseFile             = LICENSE.txt

; Images du wizard (optionnel — décommenter si vous avez des images)
; WizardImageFile       = assets\setup_banner.bmp
; WizardSmallImageFile  = assets\setup_icon.bmp

; Minimum Windows 10
MinVersion              = 10.0

; Créer un dossier Program Files propre
DisableProgramGroupPage = no
AllowNoIcons            = yes

; Informations version pour Windows
VersionInfoVersion      = 3.0.0.0
VersionInfoCompany      = {#AppPublisher}
VersionInfoDescription  = Installateur EduSmart Université
VersionInfoCopyright    = Copyright (c) 2025-2026 {#AppPublisher}
VersionInfoProductName  = {#AppName}
VersionInfoProductVersion = {#AppVersion}

[Languages]
Name: "french"; MessagesFile: "compiler:Languages\French.isl"

[Tasks]
Name: "desktopicon";    Description: "Créer une icône sur le &Bureau";          GroupDescription: "Icônes supplémentaires :"; Flags: unchecked
Name: "quicklaunchicon"; Description: "Créer une icône dans la &barre des tâches"; GroupDescription: "Icônes supplémentaires :"; Flags: unchecked; OnlyBelowVersion: 6.1

[Files]
; ── Exécutable et fichiers compilés ──────────────────────────
Source: "dist\EduSmart\*";          DestDir: "{app}";            Flags: ignoreversion recursesubdirs createallsubdirs

; NOTE : edusmart.db n'est plus installé dans {app}. Program Files
; est en lecture seule pour un utilisateur standard, ce qui causait
; l'erreur "attempt to write a readonly database". L'application
; crée maintenant sa base dans %LOCALAPPDATA%\EduSmart Université
; (voir config.py) au premier lancement.

; ── Documentation ────────────────────────────────────────────
Source: "README.md";                DestDir: "{app}\docs";       Flags: ignoreversion
Source: "DOCUMENTATION_CODE.md";    DestDir: "{app}\docs";       Flags: ignoreversion
Source: "LICENSE.txt";              DestDir: "{app}";            Flags: ignoreversion

; ── Icône ─────────────────────────────────────────────────────
Source: "assets\edusmart.ico";      DestDir: "{app}\assets";     Flags: ignoreversion

[Dirs]
; Dossiers créés à l'installation
; (edusmart.db et les bulletins PDF vivent désormais dans
;  %LOCALAPPDATA%\EduSmart Université, créé par l'application elle-même)
Name: "{app}\assets"
Name: "{app}\docs"

[Icons]
; Menu Démarrer
Name: "{group}\{#AppName}";         Filename: "{app}\{#AppExeName}";  IconFilename: "{app}\assets\edusmart.ico"
Name: "{group}\Désinstaller {#AppName}"; Filename: "{uninstallexe}"

; Bureau (si coché)
Name: "{autodesktop}\{#AppName}";   Filename: "{app}\{#AppExeName}";  IconFilename: "{app}\assets\edusmart.ico"; Tasks: desktopicon

; Barre de lancement rapide
Name: "{userappdata}\Microsoft\Internet Explorer\Quick Launch\{#AppName}"; Filename: "{app}\{#AppExeName}"; Tasks: quicklaunchicon

[Run]
; Lancer l'application après installation (optionnel)
Filename: "{app}\{#AppExeName}"; Description: "Lancer {#AppName} maintenant"; Flags: nowait postinstall skipifsilent

[UninstallRun]
; Nettoyage avant désinstallation
Filename: "taskkill.exe"; Parameters: "/F /IM EduSmart.exe"; Flags: runhidden

[UninstallDelete]
; Supprimer les fichiers générés par l'application dans {app}
; (la base de données et les bulletins, dans %LOCALAPPDATA%, sont
;  volontairement conservés lors de la désinstallation)
Type: filesandordirs; Name: "{app}\__pycache__"

[Registry]
; Enregistrement Windows pour « Ajout/Suppression de programmes »
Root: HKLM; Subkey: "Software\{#AppPublisher}\{#AppName}"; ValueType: string; ValueName: "InstallPath"; ValueData: "{app}"; Flags: uninsdeletekey
Root: HKLM; Subkey: "Software\{#AppPublisher}\{#AppName}"; ValueType: string; ValueName: "Version";     ValueData: "{#AppVersion}"

[Messages]
; Messages personnalisés en français
WelcomeLabel1         = Bienvenue dans l'assistant d'installation de [name]
WelcomeLabel2         = Cet assistant va installer [name/ver] sur votre ordinateur.%n%nEduSmart Université est un système de gestion scolaire intelligent intégrant une IA de prédiction académique.%n%nIl est recommandé de fermer toutes les autres applications avant de continuer.%n%nCliquez sur Suivant pour continuer.
FinishedLabel         = L'installation de [name] est terminée.%n%nVous pouvez lancer l'application depuis le Bureau ou le menu Démarrer.%n%nMerci d'utiliser EduSmart Université — Darcy Massengo.inc
FinishedHeadingLabel  = Installation de [name] terminée !
