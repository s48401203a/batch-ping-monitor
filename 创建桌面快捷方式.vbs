Set WshShell = CreateObject("WScript.Shell")

' 获取当前脚本所在目录
ScriptPath = WScript.ScriptFullName
ScriptFolder = Left(ScriptPath, InStrRev(ScriptPath, "\"))

' 获取桌面路径
DesktopPath = WshShell.SpecialFolders("Desktop")

' 创建快捷方式
Set oShellLink = WshShell.CreateShortcut(DesktopPath & "\批量Ping监控工具.lnk")

' 设置快捷方式属性
oShellLink.TargetPath = ScriptFolder & "启动程序.bat"
oShellLink.WorkingDirectory = ScriptFolder
oShellLink.Description = "批量Ping可视化监控工具"
oShellLink.IconLocation = "C:\Windows\System32\imageres.dll,84"

' 保存快捷方式
oShellLink.Save

' 显示成功消息
MsgBox "桌面快捷方式创建成功！" & vbCrLf & vbCrLf & "快捷方式位置：" & vbCrLf & DesktopPath & "\批量Ping监控工具.lnk", vbInformation, "成功"
