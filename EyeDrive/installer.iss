#define MyAppName "EyeDrive"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "EyeDrive"
#define MyAppExeName "EyeDrive.exe"

[Setup]
AppId={{5B8C56F2-34D6-47B4-BE12-7D9F733C5094}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={localappdata}\Programs\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
OutputDir=installer
OutputBaseFilename=EyeDrive_Setup
#ifexist "icon.ico"
SetupIconFile=icon.ico
#endif
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2/max
SolidCompression=no
WizardStyle=modern
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
DiskSpanning=yes
DiskSliceSize=1500000000
SlicesPerDisk=1

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Dirs]
Name: "{app}\avatars"; Flags: uninsneveruninstall

[Files]
Source: "dist\EyeDrive\EyeDrive.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\EyeDrive\config.json"; DestDir: "{app}"; Flags: ignoreversion onlyifdoesntexist uninsneveruninstall
Source: "dist\EyeDrive\_internal\*"; DestDir: "{app}\_internal"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{userdesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch {#MyAppName}"; Flags: nowait postinstall skipifsilent
