# PowerShell Script - Create Desktop Shortcut

# Get current script directory
$ScriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path

# Get desktop path
$DesktopPath = [Environment]::GetFolderPath('Desktop')

# Create WScript.Shell object
$WshShell = New-Object -ComObject WScript.Shell

# Shortcut full path
$ShortcutPath = Join-Path $DesktopPath '批量Ping监控工具.lnk'

# Create shortcut
$Shortcut = $WshShell.CreateShortcut($ShortcutPath)
$Shortcut.TargetPath = Join-Path $ScriptPath '启动程序.bat'
$Shortcut.WorkingDirectory = $ScriptPath
$Shortcut.Description = '批量Ping可视化监控工具'
$Shortcut.IconLocation = 'C:\Windows\System32\imageres.dll,84'

# Save shortcut
$Shortcut.Save()

# Display success message
Write-Host '========================================'
Write-Host '  Desktop shortcut created successfully!'
Write-Host '========================================'
Write-Host ''
Write-Host "Shortcut location: $ShortcutPath"
Write-Host ''
pause
