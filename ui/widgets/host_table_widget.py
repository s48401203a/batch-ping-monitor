# -*- coding: utf-8 -*-
"""
主机列表表格组件
显示所有监控主机的实时数据
"""

from PyQt5.QtWidgets import QTableWidget, QTableWidgetItem, QHeaderView, QCheckBox, QWidget, QHBoxLayout, QSizePolicy, QMenu, QAction
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QColor, QCursor


class HostTableWidget(QTableWidget):
    """主机列表表格组件"""

    # 信号：勾选状态改变
    check_state_changed = pyqtSignal(str, bool)  # (host, checked)
    # 信号：请求删除主机
    host_delete_requested = pyqtSignal(str)  # (host)

    def __init__(self, parent=None):
        """初始化表格组件"""
        super().__init__(parent)

        # 设置列（增加勾选列）
        self.setColumnCount(9)
        self.setHorizontalHeaderLabels([
            '启用', '主机', '别名', '状态', '当前延迟(ms)',
            '平均延迟(ms)', '最小/最大(ms)', '丢包率(%)', 'TTL'
        ])

        # 配置表格
        self.setEditTriggers(QTableWidget.NoEditTriggers)  # 只读
        self.setSelectionBehavior(QTableWidget.SelectRows)  # 选择整行
        self.setSelectionMode(QTableWidget.SingleSelection)  # 单选
        self.setAlternatingRowColors(True)  # 交替行颜色

        # 启用右键菜单
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)

        # 禁用水平滚动条以避免不必要的空白
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)

        # 设置表格尺寸策略：水平方向使用Minimum，防止过度拉伸
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        # 调整列宽 - 根据内容自适应
        header = self.horizontalHeader()

        # 所有列根据内容自动调整
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)  # 启用
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)  # 主机
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)  # 别名
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)  # 状态
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)  # 当前延迟
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)  # 平均延迟
        header.setSectionResizeMode(6, QHeaderView.ResizeToContents)  # 最小/最大
        header.setSectionResizeMode(7, QHeaderView.ResizeToContents)  # 丢包率
        header.setSectionResizeMode(8, QHeaderView.ResizeToContents)  # TTL

        # 最后一列拉伸填充剩余空间
        header.setStretchLastSection(True)

        # 存储行索引映射和勾选框
        self.host_rows = {}  # {host: row_index}
        self.host_checkboxes = {}  # {host: QCheckBox}

        # 默认主题颜色
        self.theme_colors = {
            'panel_bg': '#2b2b2b',
            'text': '#cccccc',
            'text_bright': '#ffffff',
            'border': '#3c3c3c',
            'control_bg': '#3c3c3c',
            'border_focus': '#094771',
        }

        # 应用默认样式
        self.apply_theme(self.theme_colors)

    def apply_theme(self, theme_colors):
        """应用主题样式"""
        self.theme_colors = theme_colors
        self.setStyleSheet(f"""
            QTableWidget {{
                background-color: {theme_colors['panel_bg']};
                color: {theme_colors['text']};
                gridline-color: {theme_colors['border']};
                border: 1px solid {theme_colors['border']};
                alternate-background-color: {theme_colors['control_bg']};
            }}
            QTableWidget::item {{
                padding: 5px;
                background-color: transparent;
            }}
            QTableWidget::item:selected {{
                background-color: {theme_colors['border_focus']};
                color: {theme_colors['text_bright']};
            }}
            QHeaderView::section {{
                background-color: {theme_colors['control_bg']};
                color: {theme_colors['text_bright']};
                padding: 5px;
                border: 1px solid {theme_colors['panel_bg']};
                font-weight: bold;
            }}
        """)

    def apply_dark_theme(self):
        """兼容旧版本的方法"""
        self.apply_theme(self.theme_colors)

    def add_host(self, host, alias=None):
        """
        添加主机到表格

        Args:
            host: 主机IP或域名
            alias: 主机别名
        """
        if host in self.host_rows:
            return  # 已存在

        row = self.rowCount()
        self.insertRow(row)
        self.host_rows[host] = row

        # 创建勾选框
        checkbox = QCheckBox()
        checkbox.setChecked(True)  # 默认勾选
        checkbox.stateChanged.connect(lambda state, h=host: self.on_checkbox_changed(h, state))

        # 将勾选框居中显示
        checkbox_widget = QWidget()
        checkbox_layout = QHBoxLayout(checkbox_widget)
        checkbox_layout.addWidget(checkbox)
        checkbox_layout.setAlignment(Qt.AlignCenter)
        checkbox_layout.setContentsMargins(0, 0, 0, 0)

        self.setCellWidget(row, 0, checkbox_widget)
        self.host_checkboxes[host] = checkbox

        # 设置初始值（列索引都加1）
        self.setItem(row, 1, QTableWidgetItem(host))
        self.setItem(row, 2, QTableWidgetItem(alias if alias else host))
        self.setItem(row, 3, QTableWidgetItem('未知'))
        self.setItem(row, 4, QTableWidgetItem('-'))
        self.setItem(row, 5, QTableWidgetItem('-'))
        self.setItem(row, 6, QTableWidgetItem('-'))
        self.setItem(row, 7, QTableWidgetItem('-'))
        self.setItem(row, 8, QTableWidgetItem('-'))

        # 居中对齐
        for col in range(3, 9):
            self.item(row, col).setTextAlignment(Qt.AlignCenter)

    def on_checkbox_changed(self, host, state):
        """勾选框状态改变"""
        checked = (state == Qt.Checked)
        self.check_state_changed.emit(host, checked)

    def show_context_menu(self, position):
        """显示右键菜单"""
        # 获取点击的行
        row = self.rowAt(position.y())
        if row < 0:
            return

        # 获取该行的主机
        host_item = self.item(row, 1)
        if not host_item:
            return

        host = host_item.text()

        # 创建右键菜单
        menu = QMenu(self)
        delete_action = QAction('删除此主机', self)
        delete_action.triggered.connect(lambda: self.host_delete_requested.emit(host))
        menu.addAction(delete_action)

        # 显示菜单
        menu.exec_(QCursor.pos())

    def remove_host(self, host):
        """
        从表格移除主机

        Args:
            host: 主机IP或域名
        """
        if host in self.host_rows:
            row = self.host_rows[host]
            self.removeRow(row)

            # 更新行索引映射和勾选框映射
            del self.host_rows[host]
            if host in self.host_checkboxes:
                del self.host_checkboxes[host]

            for h, r in list(self.host_rows.items()):
                if r > row:
                    self.host_rows[h] = r - 1

    def update_host_data(self, stats):
        """
        更新主机数据

        Args:
            stats: 统计信息字典
        """
        host = stats['host']
        if host not in self.host_rows:
            return

        row = self.host_rows[host]

        # 更新状态（列索引加1）
        status = stats['status']
        status_text = {
            'online': '在线',
            'offline': '离线',
            'error': '错误',
            'unknown': '未知'
        }.get(status, '未知')
        self.item(row, 3).setText(status_text)

        # 更新状态颜色
        status_color = self.get_status_color(stats['current_latency'], status)
        self.item(row, 3).setBackground(QColor(status_color))

        # 更新当前延迟
        current_latency = stats['current_latency']
        if current_latency >= 0:
            self.item(row, 4).setText(f"{current_latency:.1f}")
        else:
            self.item(row, 4).setText('-')

        # 更新平均延迟
        avg_latency = stats['avg_latency']
        if avg_latency > 0:
            self.item(row, 5).setText(f"{avg_latency:.1f}")
        else:
            self.item(row, 5).setText('-')

        # 更新最小/最大延迟
        min_lat = stats['min_latency']
        max_lat = stats['max_latency']
        if min_lat > 0 and max_lat > 0:
            self.item(row, 6).setText(f"{min_lat:.1f} / {max_lat:.1f}")
        else:
            self.item(row, 6).setText('-')

        # 更新丢包率
        loss_rate = stats['packet_loss_rate']
        self.item(row, 7).setText(f"{loss_rate:.1f}")

        # 更新TTL
        ttl = stats['ttl']
        if ttl > 0:
            self.item(row, 8).setText(str(ttl))
        else:
            self.item(row, 8).setText('-')

    def get_status_color(self, latency, status):
        """
        根据延迟获取状态颜色

        Args:
            latency: 延迟（毫秒）
            status: 状态

        Returns:
            str: 颜色代码
        """
        if status != 'online' or latency < 0:
            return '#d32f2f'  # 红色 - 离线/错误

        if latency < 100:
            return '#388e3c'  # 绿色 - 正常
        elif latency < 300:
            return '#f57c00'  # 橙色 - 延迟较高
        else:
            return '#d32f2f'  # 红色 - 延迟过高

    def clear_all(self):
        """清空所有主机"""
        self.setRowCount(0)
        self.host_rows.clear()
        self.host_checkboxes.clear()

    def get_selected_host(self):
        """
        获取当前选中的主机

        Returns:
            str: 主机IP或域名，如果没有选中则返回None
        """
        current_row = self.currentRow()
        if current_row >= 0:
            return self.item(current_row, 1).text()  # 列索引改为1
        return None

    def get_checked_hosts(self):
        """
        获取所有勾选的主机列表

        Returns:
            list: 被勾选的主机IP/域名列表
        """
        checked_hosts = []
        for host, checkbox in self.host_checkboxes.items():
            if checkbox.isChecked():
                checked_hosts.append(host)
        return checked_hosts

    def is_host_checked(self, host):
        """
        检查主机是否被勾选

        Args:
            host: 主机IP或域名

        Returns:
            bool: 是否被勾选
        """
        if host in self.host_checkboxes:
            return self.host_checkboxes[host].isChecked()
        return False

    def set_host_checked(self, host, checked):
        """
        设置主机的勾选状态

        Args:
            host: 主机IP或域名
            checked: 是否勾选
        """
        if host in self.host_checkboxes:
            self.host_checkboxes[host].setChecked(checked)
