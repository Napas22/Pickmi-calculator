Dim fso, sh, dir, script, pywin, i
Dim candidates(5)

Set fso = CreateObject("Scripting.FileSystemObject")
Set sh  = CreateObject("WScript.Shell")

dir    = fso.GetParentFolderName(WScript.ScriptFullName)
script = dir & "\calculator.py"

candidates(0) = sh.ExpandEnvironmentStrings("%LocalAppData%") & "\Python\bin\pythonw.exe"
candidates(1) = sh.ExpandEnvironmentStrings("%LocalAppData%") & "\Programs\Python\Python314\pythonw.exe"
candidates(2) = sh.ExpandEnvironmentStrings("%LocalAppData%") & "\Programs\Python\Python313\pythonw.exe"
candidates(3) = sh.ExpandEnvironmentStrings("%LocalAppData%") & "\Programs\Python\Python312\pythonw.exe"
candidates(4) = sh.ExpandEnvironmentStrings("%LocalAppData%") & "\Programs\Python\Python311\pythonw.exe"
candidates(5) = sh.ExpandEnvironmentStrings("%LocalAppData%") & "\Programs\Python\Python310\pythonw.exe"

pywin = ""
For i = 0 To 5
    If fso.FileExists(candidates(i)) Then
        pywin = candidates(i)
        Exit For
    End If
Next

If pywin = "" Then
    MsgBox "Python не найден. Скачайте с https://www.python.org/downloads/", 16, "Ошибка"
    WScript.Quit 1
End If

sh.Run Chr(34) & pywin & Chr(34) & " " & Chr(34) & script & Chr(34), 0, False
