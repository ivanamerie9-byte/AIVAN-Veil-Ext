; Скрипт для создания инсталлера AIVAN Veil Ext
#define MyAppName "AIVAN Veil Ext"
#define MyAppVersion "1.0"
#define MyAppPublisher "AIVAN Inc."
#define MyAppExeName "AIVAN Veil Ext.exe"

[Setup]
; Уникальный идентификатор приложения (можно не менять)
AppId={{A1B2C3D4-E5F6-7890-ABCD-EF1234567890}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}

[Setup]
; ... другие настройки ...

; Установка в C:\AIVAN Software
DefaultDirName={sd}\AIVAN Software

; ...
DisableProgramGroupPage=yes
WizardStyle=modern
; Путь к иконке самого установщика (должна лежать рядом с этим .iss файлом)
SetupIconFile=icon.ico 
OutputBaseFilename=AIVAN_Veil_Ext_Setup
OutputDir=Output
Compression=lzma
SolidCompression=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"


[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
; ИСПОЛЬЗУЕМ ВАШ ПУТЬ К DIST
Source: "C:\Users\user\source\repos\rutracker_lister\VeilExt2\dist\AIVAN Veil Ext\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\icon.ico"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\icon.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#MyAppName}}"; Flags: nowait postinstall skipifsilent