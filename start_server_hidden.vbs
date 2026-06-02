Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")

projectRoot = fso.GetParentFolderName(WScript.ScriptFullName)
pythonExe = projectRoot & "\.venv\Scripts\python.exe"
outLog = projectRoot & "\server.out.log"
errLog = projectRoot & "\server.err.log"

command = "cmd /c " & Chr(34) & "cd /d " & Chr(34) & projectRoot & Chr(34) & " && " & Chr(34) & pythonExe & Chr(34) & " -B -m backend.app 1>>" & Chr(34) & outLog & Chr(34) & " 2>>" & Chr(34) & errLog & Chr(34) & Chr(34)
shell.Run command, 0, False
