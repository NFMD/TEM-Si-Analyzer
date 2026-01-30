; Inno Setup Script for TEM Si Analyzer
[Setup]
AppName=TEM Si Analyzer
AppVersion=1.0
DefaultDirName={autopf}\TEM_Si_Analyzer
DefaultGroupName=TEM Si Analyzer
OutputDir=.
OutputBaseFilename=TEM_Si_Analyzer_Setup
Compression=lzma
SolidCompression=yes
PrivilegesRequired=admin

[Files]
; 빌드된 exe 파일을 설치 폴더로 복사
Source: "dist\TEM_Si_Analyzer.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\TEM Si Analyzer"; Filename: "{app}\TEM_Si_Analyzer.exe"
Name: "{commondesktop}\TEM Si Analyzer"; Filename: "{app}\TEM_Si_Analyzer.exe"

[Run]
Filename: "{app}\TEM_Si_Analyzer.exe"; Description: "{cm:LaunchProgram,TEM Si Analyzer}"; Flags: nowait postinstall skipifsilent
