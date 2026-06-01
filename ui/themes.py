# -*- coding: utf-8 -*-
"""
主题管理模块
定义多套配色主题
"""


class Theme:
    """主题基类"""

    def __init__(self, name, colors):
        self.name = name
        self.colors = colors


# 深色经典主题（原始主题）
DARK_CLASSIC = Theme('深色经典', {
    'name': '深色经典',
    'window_bg': '#1e1e1e',
    'panel_bg': '#2b2b2b',
    'control_bg': '#3c3c3c',
    'control_hover': '#4a4a4a',
    'control_pressed': '#2a2a2a',
    'control_disabled': '#2a2a2a',
    'text': '#cccccc',
    'text_disabled': '#666666',
    'text_bright': '#ffffff',
    'border': '#3c3c3c',
    'border_focus': '#0d7ea2',
    'chart_bg': '#1e1e1e',
    'grid': '#3c3c3c',
    'title': '#ffffff',
    'status_bar_bg': '#2b2b2b',
})

# 深蓝科技主题
DARK_BLUE = Theme('深蓝科技', {
    'name': '深蓝科技',
    'window_bg': '#0d1117',
    'panel_bg': '#161b22',
    'control_bg': '#21262d',
    'control_hover': '#30363d',
    'control_pressed': '#161b22',
    'control_disabled': '#161b22',
    'text': '#c9d1d9',
    'text_disabled': '#484f58',
    'text_bright': '#f0f6fc',
    'border': '#30363d',
    'border_focus': '#388bfd',
    'chart_bg': '#0d1117',
    'grid': '#30363d',
    'title': '#58a6ff',
    'status_bar_bg': '#161b22',
})

# 紫色梦幻主题
PURPLE_DREAM = Theme('紫色梦幻', {
    'name': '紫色梦幻',
    'window_bg': '#1a1625',
    'panel_bg': '#251e35',
    'control_bg': '#332b47',
    'control_hover': '#443959',
    'control_pressed': '#251e35',
    'control_disabled': '#251e35',
    'text': '#d4c5f9',
    'text_disabled': '#6c5b8a',
    'text_bright': '#f0e6ff',
    'border': '#443959',
    'border_focus': '#9d7ff5',
    'chart_bg': '#1a1625',
    'grid': '#443959',
    'title': '#b794f6',
    'status_bar_bg': '#251e35',
})

# 深绿护眼主题
DARK_GREEN = Theme('深绿护眼', {
    'name': '深绿护眼',
    'window_bg': '#0f1e13',
    'panel_bg': '#1a2e20',
    'control_bg': '#263d2d',
    'control_hover': '#345042',
    'control_pressed': '#1a2e20',
    'control_disabled': '#1a2e20',
    'text': '#c5e5d0',
    'text_disabled': '#5a7566',
    'text_bright': '#e8f5ec',
    'border': '#345042',
    'border_focus': '#4ade80',
    'chart_bg': '#0f1e13',
    'grid': '#345042',
    'title': '#6ee7a0',
    'status_bar_bg': '#1a2e20',
})

# 暖色舒适主题
WARM_COMFORT = Theme('暖色舒适', {
    'name': '暖色舒适',
    'window_bg': '#1e1410',
    'panel_bg': '#2b1f18',
    'control_bg': '#3d2e23',
    'control_hover': '#4d3d2f',
    'control_pressed': '#2b1f18',
    'control_disabled': '#2b1f18',
    'text': '#e5d4c5',
    'text_disabled': '#75665a',
    'text_bright': '#f5eee8',
    'border': '#4d3d2f',
    'border_focus': '#f59e42',
    'chart_bg': '#1e1410',
    'grid': '#4d3d2f',
    'title': '#ffb366',
    'status_bar_bg': '#2b1f18',
})

# 所有可用主题列表
THEMES = [
    DARK_CLASSIC,
    DARK_BLUE,
    PURPLE_DREAM,
    DARK_GREEN,
    WARM_COMFORT,
]


def get_theme_stylesheet(theme):
    """
    根据主题生成QSS样式表

    Args:
        theme: Theme对象

    Returns:
        str: QSS样式字符串
    """
    colors = theme.colors

    return f"""
        QMainWindow {{
            background-color: {colors['window_bg']};
        }}
        QWidget {{
            background-color: {colors['window_bg']};
            color: {colors['text']};
        }}
        QPushButton {{
            background-color: {colors['control_bg']};
            color: {colors['text_bright']};
            border: 1px solid {colors['border']};
            padding: 6px 12px;
            border-radius: 3px;
            font-size: 14px;
        }}
        QPushButton:hover {{
            background-color: {colors['control_hover']};
        }}
        QPushButton:pressed {{
            background-color: {colors['control_pressed']};
        }}
        QPushButton:disabled {{
            background-color: {colors['control_disabled']};
            color: {colors['text_disabled']};
        }}
        QPushButton:checked {{
            background-color: {colors['border_focus']};
            color: {colors['text_bright']};
            font-weight: bold;
        }}
        QLineEdit {{
            background-color: {colors['panel_bg']};
            color: {colors['text_bright']};
            border: 1px solid {colors['border']};
            padding: 5px;
            border-radius: 3px;
        }}
        QLineEdit:focus {{
            border: 1px solid {colors['border_focus']};
        }}
        QStatusBar {{
            background-color: {colors['status_bar_bg']};
            color: {colors['text']};
        }}
        QLabel {{
            background-color: transparent;
        }}
        QComboBox {{
            background-color: {colors['control_bg']};
            color: {colors['text_bright']};
            border: 1px solid {colors['border']};
            padding: 5px;
            border-radius: 3px;
        }}
        QComboBox:hover {{
            background-color: {colors['control_hover']};
        }}
        QComboBox::drop-down {{
            border: none;
        }}
        QComboBox QAbstractItemView {{
            background-color: {colors['panel_bg']};
            color: {colors['text_bright']};
            selection-background-color: {colors['border_focus']};
        }}
    """
