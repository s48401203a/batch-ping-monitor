# -*- coding: utf-8 -*-
"""
创建桌面快捷方式 - 简化版
"""

import os
import sys

def main():
    # 配置输出编码
    if sys.platform == 'win32':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except:
            pass

    # 获取桌面路径（使用PowerShell获取真实桌面路径）
    import subprocess
    try:
        result = subprocess.run(
            ['powershell', '-Command', "[Environment]::GetFolderPath('Desktop')"],
            capture_output=True,
            text=True,
            check=True
        )
        desktop = result.stdout.strip()
    except:
        desktop = os.path.join(os.path.expanduser('~'), 'Desktop')

    if not os.path.exists(desktop):
        print(f'错误: 无法找到桌面目录')
        print(f'尝试的路径: {desktop}')
        input('按回车键退出...')
        return

    # 当前程序目录
    current_dir = r'D:\AI\ping工具'

    # 创建批处理文件内容
    bat_content = f'''@echo off
cd /d "{current_dir}"
call "启动程序.bat"
'''

    # 桌面批处理文件路径
    desktop_bat = os.path.join(desktop, 'PingMonitor.bat')

    try:
        # 写入批处理文件（使用GBK编码）
        with open(desktop_bat, 'w', encoding='gbk') as f:
            f.write(bat_content)

        print('=' * 60)
        print('  桌面快捷方式创建成功！')
        print('=' * 60)
        print()
        print(f'快捷方式位置: {desktop_bat}')
        print()
        print('您可以双击桌面上的 "PingMonitor.bat" 启动程序。')
        print()
        print('提示: 如需更改图标，可以右键批处理文件 -> 属性 -> 更改图标')
        print()

    except Exception as e:
        print(f'创建失败: {e}')
        print()

    input('按回车键退出...')

if __name__ == '__main__':
    main()
