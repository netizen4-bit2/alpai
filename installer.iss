[Setup]
AppName=ALP Terminal
AppVersion=1.9.5
DefaultDirName={autopf}\ALP Terminal
DefaultGroupName=ALP Terminal
OutputDir=dist
OutputBaseFilename=ALP_Setup_Win64
Compression=lzma
SolidCompression=yes
LicenseFile=LICENSE
PrivilegesRequired=lowest
SetupIconFile=assets\alp_bow.ico
UninstallDisplayIcon={app}\ALP_Terminal_Win64.exe

[Files]
Source: "dist\ALP_Terminal_Win64.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "assets\alp_bow.ico"; DestDir: "{app}"; DestName: "alp.ico"; Flags: ignoreversion

[Icons]
Name: "{group}\ALP Terminal"; Filename: "{app}\ALP_Terminal_Win64.exe"; IconFilename: "{app}\alp.ico"
Name: "{autodesktop}\ALP Terminal"; Filename: "{app}\ALP_Terminal_Win64.exe"; Tasks: desktopicon; IconFilename: "{app}\alp.ico"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"

[Run]
Filename: "{app}\ALP_Terminal_Win64.exe"; Description: "{cm:LaunchProgram,ALP Terminal}"; Flags: nowait postinstall skipifsilent
