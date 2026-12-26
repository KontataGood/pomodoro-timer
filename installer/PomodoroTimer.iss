#ifndef AppVersion
  #error AppVersion must be supplied using /DAppVersion=...
#endif

[Setup]
AppId=KontataGood.PomodoroTimer
AppName=Pomodoro Timer
AppVersion={#AppVersion}
AppPublisher=KontataGood
AppPublisherURL=https://github.com/KontataGood/pomodoro-timer
DefaultDirName={localappdata}\Programs\PomodoroTimer
DefaultGroupName=Pomodoro Timer
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
UninstallDisplayIcon={app}\PomodoroTimer.exe
SetupIconFile=..\assets\pomodoro_icon.ico
OutputDir=..\dist\installer
OutputBaseFilename=PomodoroTimer-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\PomodoroTimer-OneDir\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Pomodoro Timer"; Filename: "{app}\PomodoroTimer.exe"; WorkingDir: "{app}"
Name: "{autodesktop}\Pomodoro Timer"; Filename: "{app}\PomodoroTimer.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\PomodoroTimer.exe"; Description: "{cm:LaunchProgram,Pomodoro Timer}"; Flags: nowait postinstall skipifsilent

[Code]
// Remove only the autostart entry pointing to this installed executable.
// User settings and session history are deliberately never deleted.
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  RunCommand, InstalledExe: String;
begin
  if CurUninstallStep = usUninstall then
  begin
    InstalledExe := ExpandConstant('{app}\PomodoroTimer.exe');
    if RegQueryStringValue(HKCU, 'Software\Microsoft\Windows\CurrentVersion\Run',
      'PomodoroTimer', RunCommand) then
    begin
      if (CompareText(RunCommand, InstalledExe) = 0) or
         (CompareText(RunCommand, '"' + InstalledExe + '"') = 0) then
        RegDeleteValue(HKCU, 'Software\Microsoft\Windows\CurrentVersion\Run', 'PomodoroTimer');
    end;
  end;
end;
