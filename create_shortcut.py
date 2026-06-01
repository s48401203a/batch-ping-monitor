# -*- coding: utf-8 -*-
"""
创建桌面快捷方式
"""

import os
import sys
from pathlib import Path

def create_shortcut():
    """创建桌面快捷方式"""
    try:
        import win32com.client

        # 获取桌面路径
        desktop = Path.home() / 'Desktop'

        # 获取当前脚本所在目录
        current_dir = Path(__file__).parent.absolute()

        # 快捷方式路径（使用英文名避免编码问题）
        shortcut_path = desktop / 'PingMonitor.lnk'

        # 目标批处理文件
        target_path = current_dir / '启动程序.bat'

        # 创建快捷方式
        shell = win32com.client.Dispatch("WScript.Shell")
        shortcut = shell.CreateShortCut(str(shortcut_path))
        shortcut.TargetPath = str(target_path)
        shortcut.WorkingDirectory = str(current_dir)
        shortcut.Description = '批量Ping可视化监控工具'
        shortcut.IconLocation = 'C:\\Windows\\System32\\imageres.dll,84'
        shortcut.save()

        print('=' * 50)
        print('  桌面快捷方式创建成功！')
        print('=' * 50)
        print()
        print(f'快捷方式位置: {shortcut_path}')
        print()
        print('您现在可以通过桌面快捷方式启动程序了。')
        print()

        return True

    except ImportError:
        print('错误: 缺少 pywin32 库')
        print('正在安装 pywin32...')
        print()

        # 尝试安装 pywin32
        import subprocess
        result = subprocess.run([sys.executable, '-m', 'pip', 'install', 'pywin32'],
                              capture_output=True, text=True)

        if result.returncode == 0:
            print('pywin32 安装成功！请重新运行此脚本。')
            print()
            input('按回车键退出...')
            return False
        else:
            print('pywin32 安装失败。')
            print('请手动运行: pip install pywin32')
            print()
            input('按回车键退出...')
            return False

    except Exception as e:
        print(f'创建快捷方式失败: {e}')
        print()
        input('按回车键退出...')
        return False

if __name__ == '__main__':
    # 配置输出编码
    if sys.platform == 'win32':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except:
            pass

    success = create_shortcut()

    if success:
        input('按回车键退出...')
