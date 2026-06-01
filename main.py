# -*- coding: utf-8 -*-
"""
批量Ping可视化监控工具
主程序入口
"""

import sys
import platform
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QFont
from ui.main_window import MainWindow


def hide_console():
    """隐藏控制台窗口（仅Windows）"""
    if platform.system() == 'Windows':
        try:
            import ctypes
            whnd = ctypes.windll.kernel32.GetConsoleWindow()
            if whnd != 0:
                ctypes.windll.user32.ShowWindow(whnd, 0)  # 0 = SW_HIDE
        except:
            pass


def main():
    """主函数"""
    # 隐藏控制台窗口
    hide_console()

    # 创建应用程序实例
    app = QApplication(sys.argv)

    # 设置应用程序信息
    app.setApplicationName('批量Ping监控工具')
    app.setOrganizationName('PingMonitor')

    # 设置全局字体（类似macOS的优雅字体）
    # 优先使用微软雅黑（Windows最接近macOS苹方的字体）
    font = QFont("Microsoft YaHei UI", 11)  # 微软雅黑UI，11pt
    font.setStyleHint(QFont.SansSerif)
    app.setFont(font)

    # 创建并显示主窗口
    window = MainWindow()
    window.show()

    # 运行应用程序事件循环
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
