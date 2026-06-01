# -*- coding: utf-8 -*-
"""
主窗口
整合所有UI组件和功能逻辑
"""

from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                              QPushButton, QLabel, QLineEdit, QSplitter,
                              QInputDialog, QFileDialog, QMessageBox, QStatusBar,
                              QComboBox, QButtonGroup, QScrollArea)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QIcon, QFont
from datetime import datetime

from ui.widgets.chart_widget import ChartWidget
from ui.widgets.host_table_widget import HostTableWidget
from core.ping_worker import PingWorker
from core.data_store import DataStore
from core.host_manager import HostManager
from core.history_manager import HistoryManager
from ui.themes import THEMES, get_theme_stylesheet


class MainWindow(QMainWindow):
    """主窗口类"""

    def __init__(self):
        """初始化主窗口"""
        super().__init__()

        # 初始化数据管理器
        self.data_store = DataStore(max_points=10000)  # 增加数据点以支持更长时间
        self.host_manager = HostManager()
        self.history_manager = HistoryManager(max_days=7)  # 保留7天历史数据
        self.ping_workers = {}  # {host: PingWorker}

        # 监控状态
        self.is_monitoring = False

        # 当前主题
        self.current_theme = THEMES[0]  # 默认使用第一个主题

        # 初始化UI
        self.init_ui()

        # 创建定时器用于更新UI
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_ui)

        # 创建定时器用于更新当前时间显示
        self.clock_timer = QTimer()
        self.clock_timer.timeout.connect(self.update_clock)
        self.clock_timer.start(1000)  # 每秒更新一次

        # 创建定时器用于定期保存历史数据
        self.save_timer = QTimer()
        self.save_timer.timeout.connect(self.save_history)
        self.save_timer.start(60000)  # 每分钟保存一次

        # 加载配置和历史数据
        self.load_config()
        self.load_history()

        # 标记是否已自动启动过监控
        self.auto_started = False

    def showEvent(self, event):
        """窗口显示事件"""
        super().showEvent(event)
        # 只在第一次显示时自动启动监控
        if not self.auto_started:
            self.auto_started = True
            # 延迟1秒启动监控，确保UI完全就绪
            QTimer.singleShot(1000, self.auto_start_monitoring)

    def auto_start_monitoring(self):
        """自动开始监控"""
        # 检查是否有勾选的主机
        checked_hosts = self.table_widget.get_checked_hosts()
        if checked_hosts:
            self.start_monitoring()

    def init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle('批量Ping可视化监控工具')
        self.setGeometry(100, 100, 1400, 800)

        # 应用主题
        self.apply_theme(self.current_theme)

        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # 主布局（增大间距，模仿macOS风格）
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 15, 15, 5)  # 底部边距缩小到5px
        main_layout.setSpacing(12)

        # 顶部工具栏（当前时间 + 主题选择）
        top_toolbar = self.create_top_toolbar()
        main_layout.addWidget(top_toolbar)

        # 控制面板
        control_panel = self.create_control_panel()
        main_layout.addWidget(control_panel)

        # 统计面板
        self.stats_panel = self.create_stats_panel()
        main_layout.addWidget(self.stats_panel)

        # 分割器（图表和表格）
        self.splitter = QSplitter(Qt.Vertical)

        # 图表容器（包含图例和图表）
        chart_container = QWidget()
        chart_layout = QVBoxLayout(chart_container)
        chart_layout.setContentsMargins(0, 0, 0, 0)
        chart_layout.setSpacing(5)

        # 图例面板（在图表上方）
        self.legend_panel = self.create_legend_panel()
        chart_layout.addWidget(self.legend_panel)

        # 图表区域
        self.chart_widget = ChartWidget()
        chart_layout.addWidget(self.chart_widget)

        self.splitter.addWidget(chart_container)

        # 表格区域
        self.table_widget = HostTableWidget()
        self.table_widget.check_state_changed.connect(self.on_host_check_changed)
        self.table_widget.host_delete_requested.connect(self.delete_single_host)
        self.splitter.addWidget(self.table_widget)

        # 设置分割比例（图表占2/3，表格占1/3）
        self.splitter.setStretchFactor(0, 2)
        self.splitter.setStretchFactor(1, 1)

        main_layout.addWidget(self.splitter)

        # 状态栏
        self.statusBar = QStatusBar()
        self.statusBar.setMaximumHeight(30)  # 限制状态栏最大高度
        self.setStatusBar(self.statusBar)
        self.statusBar.showMessage('就绪')

    def create_top_toolbar(self):
        """创建顶部工具栏（主题选择 + 时间范围 + 当前时间）"""
        toolbar = QWidget()
        layout = QHBoxLayout(toolbar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)

        # 主题选择
        theme_label = QLabel('主题:')
        theme_label_font = QFont("Microsoft YaHei UI", 12)
        theme_label.setFont(theme_label_font)
        layout.addWidget(theme_label)

        self.theme_combo = QComboBox()
        for theme in THEMES:
            self.theme_combo.addItem(theme.name)
        self.theme_combo.currentIndexChanged.connect(self.on_theme_changed)
        self.theme_combo.setMinimumWidth(140)
        self.theme_combo.setMinimumHeight(32)
        layout.addWidget(self.theme_combo)

        layout.addSpacing(25)

        # 时间筛选
        filter_label = QLabel('时间范围:')
        filter_label_font = QFont("Microsoft YaHei UI", 12)
        filter_label.setFont(filter_label_font)
        layout.addWidget(filter_label)

        # 创建按钮组（用于互斥选择）
        self.time_filter_group = QButtonGroup()
        self.time_filter_group.setExclusive(True)

        # 时间筛选按钮列表
        time_filters = [
            ('10分钟', 10 * 60),
            ('30分钟', 30 * 60),
            ('1小时', 60 * 60),
            ('6小时', 6 * 60 * 60),
            ('12小时', 12 * 60 * 60),
            ('1天', 24 * 60 * 60),
            ('3天', 3 * 24 * 60 * 60),
            ('全部', None),
        ]

        for i, (label, seconds) in enumerate(time_filters):
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.setMinimumHeight(32)
            btn.setMinimumWidth(70)
            # 设置更明显的样式
            btn.setStyleSheet("""
                QPushButton {
                    font-size: 14px;
                    font-weight: bold;
                    padding: 4px 8px;
                }
            """)
            btn.clicked.connect(lambda checked, s=seconds: self.on_time_filter_changed(s))
            self.time_filter_group.addButton(btn, i)
            layout.addWidget(btn)

            # 默认选中"30分钟"
            if seconds == 30 * 60:
                btn.setChecked(True)
                # 初始化时设置默认时间范围
                QTimer.singleShot(100, lambda: self.on_time_filter_changed(seconds))

        layout.addStretch()

        # 当前时间显示（右上角，加粗加大）
        self.clock_label = QLabel()
        clock_font = QFont("Microsoft YaHei UI", 16)
        clock_font.setBold(True)
        self.clock_label.setFont(clock_font)
        self.update_clock()  # 初始化时间显示
        layout.addWidget(self.clock_label)

        return toolbar

    def create_control_panel(self):
        """创建控制面板"""
        panel = QWidget()
        layout = QHBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)

        # 添加主机
        self.host_input = QLineEdit()
        self.host_input.setPlaceholderText('输入IP地址或域名...')
        self.host_input.setMinimumWidth(350)  # 加宽输入框
        self.host_input.setMinimumHeight(34)  # 增加高度
        self.host_input.returnPressed.connect(self.add_host_and_start)  # 回车自动添加并开始监控
        layout.addWidget(self.host_input)

        add_btn = QPushButton('添加主机')
        add_btn.setMinimumHeight(32)  # 统一按钮高度
        add_btn.clicked.connect(self.add_host)
        layout.addWidget(add_btn)

        remove_btn = QPushButton('移除选中')
        remove_btn.setMinimumHeight(32)
        remove_btn.clicked.connect(self.remove_host)
        layout.addWidget(remove_btn)

        layout.addSpacing(20)

        # 导入/导出
        import_btn = QPushButton('导入列表')
        import_btn.setMinimumHeight(32)
        import_btn.clicked.connect(self.import_hosts)
        layout.addWidget(import_btn)

        export_btn = QPushButton('导出列表')
        export_btn.setMinimumHeight(32)
        export_btn.clicked.connect(self.export_hosts)
        layout.addWidget(export_btn)

        layout.addSpacing(20)

        # 监控控制
        self.start_btn = QPushButton('开始监控')
        self.start_btn.setMinimumHeight(32)
        self.start_btn.clicked.connect(self.start_monitoring)
        layout.addWidget(self.start_btn)

        self.stop_btn = QPushButton('停止监控')
        self.stop_btn.setMinimumHeight(32)
        self.stop_btn.clicked.connect(self.stop_monitoring)
        self.stop_btn.setEnabled(False)
        layout.addWidget(self.stop_btn)

        clear_btn = QPushButton('清空列表')
        clear_btn.setMinimumHeight(32)
        clear_btn.clicked.connect(self.clear_all)
        layout.addWidget(clear_btn)

        layout.addStretch()

        return panel

    def create_stats_panel(self):
        """创建统计面板"""
        panel = QWidget()
        layout = QHBoxLayout(panel)
        layout.setContentsMargins(5, 5, 5, 5)

        # 统计标签
        self.total_hosts_label = QLabel('总主机数: 0')
        self.online_hosts_label = QLabel('在线: 0')
        self.offline_hosts_label = QLabel('离线: 0')

        # 设置样式
        label_style = """
            QLabel {
                color: #ffffff;
                font-size: 15px;
                font-weight: bold;
                padding: 5px 10px;
                background-color: #3c3c3c;
                border-radius: 3px;
            }
        """
        self.total_hosts_label.setStyleSheet(label_style)
        self.online_hosts_label.setStyleSheet(label_style + "QLabel { background-color: #388e3c; }")
        self.offline_hosts_label.setStyleSheet(label_style + "QLabel { background-color: #d32f2f; }")

        layout.addWidget(self.total_hosts_label)
        layout.addWidget(self.online_hosts_label)
        layout.addWidget(self.offline_hosts_label)
        layout.addStretch()

        return panel

    def create_legend_panel(self):
        """创建图例面板（图表上方的按钮组，支持横向滚动）"""
        panel = QWidget()
        panel.setMaximumHeight(50)  # 稍微增加高度
        layout = QHBoxLayout(panel)
        layout.setContentsMargins(10, 5, 10, 5)
        layout.setSpacing(8)

        # 添加标签
        label = QLabel('曲线显示:')
        label_font = QFont("Microsoft YaHei UI", 11)
        label.setFont(label_font)
        layout.addWidget(label)

        # 创建滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_area.setMaximumHeight(40)
        scroll_area.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        # 创建图例按钮容器（用于动态添加按钮）
        self.legend_buttons_widget = QWidget()
        self.legend_buttons_layout = QHBoxLayout(self.legend_buttons_widget)
        self.legend_buttons_layout.setContentsMargins(0, 0, 0, 0)
        self.legend_buttons_layout.setSpacing(8)
        self.legend_buttons_layout.addStretch()

        scroll_area.setWidget(self.legend_buttons_widget)
        layout.addWidget(scroll_area, 1)  # 让滚动区域占据剩余空间

        # 存储图例按钮 {host: QPushButton}
        self.legend_buttons = {}

        return panel

    def add_legend_button(self, host, alias, color):
        """添加图例按钮"""
        btn = QPushButton(alias if alias else host)
        btn.setCheckable(True)
        btn.setChecked(True)  # 默认选中
        btn.setMinimumHeight(28)
        btn.setMinimumWidth(80)

        # 设置按钮样式（带颜色色块）
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: 2px solid {color};
                border-radius: 4px;
                padding: 4px 10px;
                font-size: 12pt;
                font-weight: bold;
            }}
            QPushButton:checked {{
                background-color: {color};
                border: 2px solid white;
            }}
            QPushButton:!checked {{
                background-color: #555555;
                color: #888888;
                border: 2px solid #777777;
            }}
            QPushButton:hover {{
                border: 2px solid #ffffff;
            }}
        """)

        # 连接点击事件
        btn.clicked.connect(lambda checked, h=host: self.on_legend_button_clicked(h, checked))

        # 插入到布局（在stretch之前）
        count = self.legend_buttons_layout.count()
        self.legend_buttons_layout.insertWidget(count - 1, btn)
        self.legend_buttons[host] = btn

    def remove_legend_button(self, host):
        """移除图例按钮"""
        if host in self.legend_buttons:
            btn = self.legend_buttons[host]
            self.legend_buttons_layout.removeWidget(btn)
            btn.deleteLater()
            del self.legend_buttons[host]

    def on_legend_button_clicked(self, host, checked):
        """图例按钮被点击"""
        # 同步曲线显示状态
        if checked:
            self.chart_widget.show_curve(host)
        else:
            self.chart_widget.hide_curve(host)

        # 同步表格勾选状态
        self.table_widget.set_host_checked(host, checked)

        # 更新监控状态
        if checked:
            if self.is_monitoring:
                self.start_host_monitoring(host)
        else:
            if self.is_monitoring:
                self.stop_host_monitoring(host)

    def apply_theme(self, theme):
        """应用主题"""
        # 应用主题样式表
        self.setStyleSheet(get_theme_stylesheet(theme))

        # 更新图表主题
        if hasattr(self, 'chart_widget'):
            self.chart_widget.apply_theme(theme.colors)

        # 更新表格主题
        if hasattr(self, 'table_widget'):
            self.table_widget.apply_theme(theme.colors)

    def on_theme_changed(self, index):
        """主题切换事件"""
        self.current_theme = THEMES[index]
        self.apply_theme(self.current_theme)
        self.statusBar.showMessage(f'已切换到 {self.current_theme.name} 主题')

    def on_time_filter_changed(self, seconds):
        """时间筛选切换事件"""
        self.chart_widget.set_time_range(seconds)
        if seconds is None:
            self.statusBar.showMessage('显示全部时间范围')
        elif seconds < 3600:
            self.statusBar.showMessage(f'显示最近 {seconds // 60} 分钟')
        elif seconds < 86400:
            self.statusBar.showMessage(f'显示最近 {seconds // 3600} 小时')
        else:
            self.statusBar.showMessage(f'显示最近 {seconds // 86400} 天')

    def update_clock(self):
        """更新当前时间显示"""
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.clock_label.setText(current_time)

    def add_host_and_start(self):
        """回车添加主机并自动开始监控（不询问别名）"""
        host = self.host_input.text().strip()
        if not host:
            return

        # 使用主机地址作为别名
        alias = host

        # 添加到管理器
        if self.host_manager.add_host(host, alias):
            # 添加到数据存储
            self.data_store.add_host(host, alias)

            # 添加到UI
            color = self.chart_widget.add_host(host, alias)
            self.table_widget.add_host(host, alias)

            # 添加图例按钮
            self.add_legend_button(host, alias, color)

            self.host_input.clear()
            self.update_stats()
            self.statusBar.showMessage(f'已添加主机: {host}')

            # 自动开始监控
            if not self.is_monitoring:
                self.start_monitoring()
            else:
                # 如果已经在监控，启动该主机的监控
                self.start_host_monitoring(host)
        else:
            self.statusBar.showMessage(f'主机 {host} 已存在')

    def add_host(self):
        """添加主机"""
        host = self.host_input.text().strip()
        if not host:
            QMessageBox.warning(self, '警告', '请输入主机地址！')
            return

        # 询问别名
        alias, ok = QInputDialog.getText(self, '设置别名',
                                          f'为 {host} 设置别名（可选）：',
                                          text=host)
        if not ok:
            return

        # 添加到管理器
        if self.host_manager.add_host(host, alias):
            # 添加到数据存储
            self.data_store.add_host(host, alias)

            # 添加到UI
            color = self.chart_widget.add_host(host, alias)  # 获取分配的颜色
            self.table_widget.add_host(host, alias)

            # 添加图例按钮
            self.add_legend_button(host, alias, color)

            # 如果正在监控，立即启动该主机的监控
            if self.is_monitoring:
                self.start_host_monitoring(host)

            self.host_input.clear()
            self.update_stats()
            self.statusBar.showMessage(f'已添加主机: {host}')
        else:
            QMessageBox.warning(self, '警告', '该主机已存在！')

    def remove_host(self):
        """移除选中的主机"""
        host = self.table_widget.get_selected_host()
        if not host:
            QMessageBox.warning(self, '警告', '请先选择要移除的主机！')
            return
        self.delete_single_host(host)

    def delete_single_host(self, host):
        """删除单个主机（供右键菜单调用）"""
        if not host:
            return

        # 停止该主机的监控
        if host in self.ping_workers:
            self.ping_workers[host].stop()
            del self.ping_workers[host]

        # 从管理器移除
        self.host_manager.remove_host(host)
        self.data_store.remove_host(host)

        # 从UI移除
        self.chart_widget.remove_host(host)
        self.table_widget.remove_host(host)
        self.remove_legend_button(host)

        self.update_stats()
        self.statusBar.showMessage(f'已移除主机: {host}')

    def import_hosts(self):
        """从文件导入主机列表"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, '导入主机列表', '',
            'Text Files (*.txt);;CSV Files (*.csv);;All Files (*)'
        )

        if file_path:
            count = self.host_manager.import_from_file(file_path)

            # 更新UI
            for host_info in self.host_manager.get_all_hosts():
                host = host_info['host']
                alias = host_info['alias']

                if host not in self.data_store.get_all_hosts():
                    self.data_store.add_host(host, alias)
                    self.chart_widget.add_host(host, alias)
                    self.table_widget.add_host(host, alias)

            self.update_stats()
            QMessageBox.information(self, '成功', f'成功导入 {count} 个主机')

    def export_hosts(self):
        """导出主机列表到文件"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, '导出主机列表', 'hosts.txt',
            'Text Files (*.txt);;CSV Files (*.csv);;All Files (*)'
        )

        if file_path:
            if self.host_manager.export_to_file(file_path):
                QMessageBox.information(self, '成功', '主机列表已导出')
            else:
                QMessageBox.critical(self, '错误', '导出失败')

    def start_monitoring(self):
        """开始监控"""
        hosts = self.host_manager.get_all_hosts()
        if not hosts:
            QMessageBox.warning(self, '警告', '请先添加要监控的主机！')
            return

        # 启动被勾选的主机的监控
        checked_hosts = self.table_widget.get_checked_hosts()
        if not checked_hosts:
            QMessageBox.warning(self, '警告', '请至少勾选一个要监控的主机！')
            return

        for host in checked_hosts:
            self.start_host_monitoring(host)

        # 启动UI更新定时器
        self.update_timer.start(1000)  # 每秒更新一次

        # 更新按钮状态
        self.is_monitoring = True
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.statusBar.showMessage(f'正在监控 {len(checked_hosts)} 个主机...')

    def start_host_monitoring(self, host):
        """启动单个主机的监控"""
        if host not in self.ping_workers:
            worker = PingWorker(host, interval=1.0, timeout=3.0)
            worker.ping_result.connect(self.on_ping_result)
            worker.start()
            self.ping_workers[host] = worker

    def stop_host_monitoring(self, host):
        """停止单个主机的监控"""
        if host in self.ping_workers:
            self.ping_workers[host].stop()
            del self.ping_workers[host]

    def on_host_check_changed(self, host, checked):
        """主机勾选状态改变（从表格触发）"""
        # 同步更新图例按钮状态
        if host in self.legend_buttons:
            self.legend_buttons[host].setChecked(checked)

        if checked:
            # 勾选：显示曲线 + 启动监控
            self.chart_widget.show_curve(host)
            if self.is_monitoring:
                self.start_host_monitoring(host)
                self.statusBar.showMessage(f'已启动 {host} 的监控')
            else:
                self.statusBar.showMessage(f'已显示 {host} 的曲线')
        else:
            # 取消勾选：隐藏曲线 + 停止监控
            self.chart_widget.hide_curve(host)
            if self.is_monitoring:
                self.stop_host_monitoring(host)
                self.statusBar.showMessage(f'已停止 {host} 的监控并隐藏曲线')
            else:
                self.statusBar.showMessage(f'已隐藏 {host} 的曲线')

    def on_legend_clicked(self, host, is_visible):
        """
        图例被点击（二态控制）

        Args:
            host: 主机IP或域名
            is_visible: 曲线是否可见
        """
        # 同步更新表格勾选状态
        # 注意：这会触发check_state_changed信号，但由于曲线已经更新，不会造成问题
        self.table_widget.set_host_checked(host, is_visible)

        # 更新监控状态
        if is_visible:
            if self.is_monitoring:
                self.start_host_monitoring(host)
                self.statusBar.showMessage(f'已启动 {host} 的监控')
            else:
                self.statusBar.showMessage(f'已显示 {host} 的曲线')
        else:
            if self.is_monitoring:
                self.stop_host_monitoring(host)
                self.statusBar.showMessage(f'已停止 {host} 的监控')
            else:
                self.statusBar.showMessage(f'已隐藏 {host} 的曲线')

    def stop_monitoring(self):
        """停止监控"""
        # 停止所有工作线程
        for worker in self.ping_workers.values():
            worker.stop()
        self.ping_workers.clear()

        # 停止UI更新定时器
        self.update_timer.stop()

        # 更新按钮状态
        self.is_monitoring = False
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.statusBar.showMessage('已停止监控')

    def clear_all(self):
        """清空所有主机"""
        reply = QMessageBox.question(self, '确认',
                                     '确定要清空所有主机吗？',
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            # 停止监控
            if self.is_monitoring:
                self.stop_monitoring()

            # 清空所有数据
            self.host_manager.clear()
            self.data_store.clear()
            self.chart_widget.clear_all()
            self.table_widget.clear_all()

            self.update_stats()
            self.statusBar.showMessage('已清空所有主机')

    def on_ping_result(self, host, latency, status, ttl):
        """
        处理ping结果

        Args:
            host: 主机地址
            latency: 延迟（毫秒）
            status: 状态
            ttl: TTL值
        """
        # 更新数据存储
        self.data_store.update_data(host, latency, status, ttl)

    def update_ui(self):
        """更新UI显示"""
        # 更新图表
        for host in self.data_store.get_all_hosts():
            host_data = self.data_store.get_host_data(host)
            if host_data:
                times, latencies = host_data.get_chart_data()
                self.chart_widget.update_data(host, times, latencies)

        # 更新表格
        for stats in self.data_store.get_all_stats():
            self.table_widget.update_host_data(stats)

        # 更新统计
        self.update_stats()

    def update_stats(self):
        """更新统计面板"""
        all_stats = self.data_store.get_all_stats()
        total = len(all_stats)
        online = sum(1 for s in all_stats if s['status'] == 'online')
        offline = total - online

        self.total_hosts_label.setText(f'总主机数: {total}')
        self.online_hosts_label.setText(f'在线: {online}')
        self.offline_hosts_label.setText(f'离线: {offline}')

    def load_config(self):
        """加载配置"""
        if self.host_manager.load_config():
            # 加载主机到UI
            for host_info in self.host_manager.get_all_hosts():
                host = host_info['host']
                alias = host_info['alias']
                checked = host_info.get('checked', True)  # 默认勾选

                self.data_store.add_host(host, alias)
                color = self.chart_widget.add_host(host, alias)
                self.table_widget.add_host(host, alias)

                # 添加图例按钮
                self.add_legend_button(host, alias, color)

                # 恢复勾选状态
                self.table_widget.set_host_checked(host, checked)

                # 如果未勾选，隐藏曲线并更新按钮状态
                if not checked:
                    self.chart_widget.hide_curve(host)
                    if host in self.legend_buttons:
                        self.legend_buttons[host].setChecked(False)

            self.update_stats()
            self.statusBar.showMessage('配置已加载')

        # 加载窗口布局
        self.load_window_layout()

    def save_config(self):
        """保存配置（包括勾选状态和窗口布局）"""
        # 更新所有主机的勾选状态
        for host_info in self.host_manager.hosts:
            host = host_info['host']
            host_info['checked'] = self.table_widget.is_host_checked(host)

        # 保存主机配置
        self.host_manager.save_config()

        # 保存窗口布局（分割器位置）
        self.save_window_layout()

    def save_window_layout(self):
        """保存窗口布局（分割器位置）"""
        try:
            import json
            layout_file = 'window_layout.json'
            layout_data = {
                'splitter_sizes': self.splitter.sizes()
            }
            with open(layout_file, 'w', encoding='utf-8') as f:
                json.dump(layout_data, f)
        except Exception as e:
            print(f"保存窗口布局失败: {e}")

    def load_window_layout(self):
        """加载窗口布局（分割器位置）"""
        try:
            import json
            import os
            layout_file = 'window_layout.json'
            if os.path.exists(layout_file):
                with open(layout_file, 'r', encoding='utf-8') as f:
                    layout_data = json.load(f)
                    sizes = layout_data.get('splitter_sizes')
                    if sizes:
                        self.splitter.setSizes(sizes)
        except Exception as e:
            print(f"加载窗口布局失败: {e}")

    def load_history(self):
        """加载历史数据"""
        if self.history_manager.load_history(self.data_store):
            # 更新UI显示历史数据
            self.update_ui()
            self.statusBar.showMessage('历史数据已加载')

    def save_history(self):
        """保存历史数据"""
        self.history_manager.save_history(self.data_store)

    def closeEvent(self, event):
        """窗口关闭事件"""
        # 停止监控
        if self.is_monitoring:
            self.stop_monitoring()

        # 保存配置和历史数据
        self.save_config()
        self.save_history()

        event.accept()
