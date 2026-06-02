Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")

projectRoot = fso.GetParentFolderName(WScript.ScriptFullName)
launcher = projectRoot & "\start_lan_server.cmd"

shell.Run "cmd /c """ & launcher & """", 0, False
