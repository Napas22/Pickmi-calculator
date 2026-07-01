; ============================================================
;  Inno Setup Script — Калькулятор для Windows 11
;  Требования: Inno Setup 6+ (https://jrsoftware.org/isdl.php)
;
;  Порядок сборки:
;    1. Запустить calicul\build.bat  ->  появится dist\calculator\
;    2. Открыть этот файл в Inno Setup Compiler -> Build
;    3. Готовый installer: dist\installer\CalculatorSetup_v1.0.exe
; ============================================================

#define AppName    "Калькулятор"
#define AppVersion "1.0"
#define AppExe     "calculator.exe"
#define AppPubl    "CC Calculator"

[Setup]
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPubl}
AppPublisherURL=
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
OutputDir=..\dist\installer
OutputBaseFilename=CalculatorSetup_v{#AppVersion}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
MinVersion=10.0.19041

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"

[Tasks]
Name: "desktopicon"; \
  Description: "Создать значок на рабочем столе"; \
  GroupDescription: "Дополнительные значки:"; \
  Flags: unchecked

[Files]
Source: "..\dist\calculator\*"; \
  DestDir: "{app}"; \
  Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#AppName}";                   Filename: "{app}\{#AppExe}"
Name: "{group}\Удалить {#AppName}";           Filename: "{uninstallexe}"
Name: "{autodesktop}\{#AppName}";             Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; \
  Description: "Запустить {#AppName}"; \
  Flags: nowait postinstall skipifsilent
