# 主窗口界面

import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFileDialog, QProgressBar,
    QMessageBox, QSplitter, QFrame, QGroupBox,
    QComboBox, QSpinBox, QCheckBox, QSlider,
    QTabWidget, QTextEdit, QStatusBar, QMenuBar,
    QMenu, QToolBar, QDockWidget
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QSize
from PyQt6.QtGui import QAction, QIcon, QPixmap, QImage
import cv2
import numpy as np

from ui.config_dialog import ConfigDialog
from ui.preview_widget import PreviewWidget
from modules.batch_processor import BatchProcessor
from utils.file_utils import FileUtils
from utils.logger import Logger


class ProcessingThread(QThread):
    """处理线程"""
    progress_updated = pyqtSignal(int, int, str)  # completed, total, current_file
    file_completed = pyqtSignal(str, bool)  # file_path, success
    error_occurred = pyqtSignal(str, str)  # file_path, error_message
    processing_finished = pyqtSignal(dict)  # result
    
    def __init__(self, processor: BatchProcessor, folder_path: str):
        super().__init__()
        self.processor = processor
        self.folder_path = folder_path
    
    def run(self):
        # 设置回调
        self.processor.set_callbacks(
            progress_callback=self._on_progress,
            file_complete_callback=self._on_file_complete,
            error_callback=self._on_error
        )
        
        # 开始处理
        result = self.processor.process_folder(self.folder_path)
        self.processing_finished.emit(result)
    
    def _on_progress(self, completed, total, current_file):
        self.progress_updated.emit(completed, total, current_file)
    
    def _on_file_complete(self, file_path, success):
        self.file_completed.emit(file_path, success)
    
    def _on_error(self, file_path, error_message):
        self.error_occurred.emit(file_path, error_message)


class MainWindow(QMainWindow):
    """主窗口"""
    
    def __init__(self):
        super().__init__()
        self.logger = Logger.get_logger("MainWindow")
        self.config = {}
        self.processor = None
        self.processing_thread = None
        self.current_folder = None
        
        self._init_ui()
        self._load_config()
    
    def _init_ui(self):
        """初始化UI"""
        # 窗口属性
        self.setWindowTitle("书籍扫描图像智能处理工具")
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)
        
        # 创建中心部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        
        # 创建分割器
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 左侧控制面板
        left_panel = self._create_control_panel()
        splitter.addWidget(left_panel)
        
        # 右侧预览区域
        right_panel = self._create_preview_panel()
        splitter.addWidget(right_panel)
        
        # 设置分割器比例
        splitter.setSizes([350, 850])
        
        main_layout.addWidget(splitter)
        
        # 创建状态栏
        self._create_status_bar()
        
        # 创建菜单栏
        self._create_menu_bar()
        
        # 创建工具栏
        self._create_tool_bar()
    
    def _create_control_panel(self) -> QFrame:
        """创建控制面板"""
        panel = QFrame()
        panel.setFrameShape(QFrame.Shape.StyledPanel)
        panel.setMaximumWidth(400)
        panel.setMinimumWidth(300)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # 文件选择组
        file_group = QGroupBox("文件选择")
        file_layout = QVBoxLayout()
        
        self.folder_label = QLabel("未选择文件夹")
        self.folder_label.setWordWrap(True)
        file_layout.addWidget(self.folder_label)
        
        btn_layout = QHBoxLayout()
        self.select_folder_btn = QPushButton("选择文件夹")
        self.select_folder_btn.clicked.connect(self._select_folder)
        btn_layout.addWidget(self.select_folder_btn)
        
        self.select_files_btn = QPushButton("选择文件")
        self.select_files_btn.clicked.connect(self._select_files)
        btn_layout.addWidget(self.select_files_btn)
        
        file_layout.addLayout(btn_layout)
        file_group.setLayout(file_layout)
        layout.addWidget(file_group)
        
        # 快速设置组
        quick_group = QGroupBox("快速设置")
        quick_layout = QVBoxLayout()
        
        # 放大倍数
        upscale_layout = QHBoxLayout()
        upscale_layout.addWidget(QLabel("放大倍数:"))
        self.upscale_combo = QComboBox()
        self.upscale_combo.addItems(["2倍", "3倍", "4倍"])
        self.upscale_combo.currentIndexChanged.connect(self._on_upscale_changed)
        upscale_layout.addWidget(self.upscale_combo)
        quick_layout.addLayout(upscale_layout)
        
        # 启用降噪
        self.denoise_check = QCheckBox("启用降噪")
        self.denoise_check.setChecked(True)
        quick_layout.addWidget(self.denoise_check)
        
        # 启用锐化
        self.sharpen_check = QCheckBox("启用锐化")
        self.sharpen_check.setChecked(True)
        quick_layout.addWidget(self.sharpen_check)
        
        # 启用对比度增强
        self.contrast_check = QCheckBox("启用对比度增强")
        self.contrast_check.setChecked(True)
        quick_layout.addWidget(self.contrast_check)
        
        # 启用OCR
        self.ocr_check = QCheckBox("启用OCR识别")
        quick_layout.addWidget(self.ocr_check)
        
        quick_group.setLayout(quick_layout)
        layout.addWidget(quick_group)
        
        # 处理按钮
        btn_group = QGroupBox("处理控制")
        btn_layout = QVBoxLayout()
        
        self.start_btn = QPushButton("开始处理")
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-weight: bold;
                padding: 10px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        self.start_btn.clicked.connect(self._start_processing)
        self.start_btn.setEnabled(False)
        btn_layout.addWidget(self.start_btn)
        
        self.cancel_btn = QPushButton("取消处理")
        self.cancel_btn.setEnabled(False)
        self.cancel_btn.clicked.connect(self._cancel_processing)
        btn_layout.addWidget(self.cancel_btn)
        
        btn_group.setLayout(btn_layout)
        layout.addWidget(btn_group)
        
        # 进度显示
        progress_group = QGroupBox("处理进度")
        progress_layout = QVBoxLayout()
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        progress_layout.addWidget(self.progress_bar)
        
        self.status_label = QLabel("就绪")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        progress_layout.addWidget(self.status_label)
        
        progress_group.setLayout(progress_layout)
        layout.addWidget(progress_group)
        
        # 添加弹性空间
        layout.addStretch()
        
        return panel
    
    def _create_preview_panel(self) -> QFrame:
        """创建预览面板"""
        panel = QFrame()
        panel.setFrameShape(QFrame.Shape.StyledPanel)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # 预览标签页
        self.preview_tabs = QTabWidget()
        
        # 原图预览
        self.original_preview = PreviewWidget()
        self.preview_tabs.addTab(self.original_preview, "原图")
        
        # 处理后预览
        self.processed_preview = PreviewWidget()
        self.preview_tabs.addTab(self.processed_preview, "处理后")
        
        # 对比预览
        self.compare_preview = PreviewWidget()
        self.preview_tabs.addTab(self.compare_preview, "对比")
        
        layout.addWidget(self.preview_tabs)
        
        # 日志输出
        log_group = QGroupBox("处理日志")
        log_layout = QVBoxLayout()
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(150)
        log_layout.addWidget(self.log_text)
        
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)
        
        return panel
    
    def _create_status_bar(self):
        """创建状态栏"""
        self.statusBar().showMessage("就绪")
        
        # 添加永久部件
        self.file_count_label = QLabel("文件数: 0")
        self.statusBar().addPermanentWidget(self.file_count_label)
        
        self.processed_label = QLabel("已处理: 0")
        self.statusBar().addPermanentWidget(self.processed_label)
    
    def _create_menu_bar(self):
        """创建菜单栏"""
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu("文件")
        
        open_folder_action = QAction("打开文件夹", self)
        open_folder_action.setShortcut("Ctrl+O")
        open_folder_action.triggered.connect(self._select_folder)
        file_menu.addAction(open_folder_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("退出", self)
        exit_action.setShortcut("Alt+F4")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 设置菜单
        settings_menu = menubar.addMenu("设置")
        
        ocr_config_action = QAction("OCR配置", self)
        ocr_config_action.triggered.connect(self._show_ocr_config)
        settings_menu.addAction(ocr_config_action)
        
        processing_config_action = QAction("处理参数配置", self)
        processing_config_action.triggered.connect(self._show_processing_config)
        settings_menu.addAction(processing_config_action)
        
        # 帮助菜单
        help_menu = menubar.addMenu("帮助")
        
        about_action = QAction("关于", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)
    
    def _create_tool_bar(self):
        """创建工具栏"""
        toolbar = QToolBar("工具栏")
        toolbar.setIconSize(QSize(24, 24))
        self.addToolBar(toolbar)
        
        # 添加工具栏按钮
        open_action = QAction("打开", self)
        open_action.triggered.connect(self._select_folder)
        toolbar.addAction(open_action)
        
        toolbar.addSeparator()
        
        config_action = QAction("配置", self)
        config_action.triggered.connect(self._show_ocr_config)
        toolbar.addAction(config_action)
        
        toolbar.addSeparator()
        
        start_action = QAction("开始", self)
        start_action.triggered.connect(self._start_processing)
        toolbar.addAction(start_action)
        
        cancel_action = QAction("取消", self)
        cancel_action.triggered.connect(self._cancel_processing)
        toolbar.addAction(cancel_action)
    
    def _load_config(self):
        """加载配置"""
        try:
            import json
            config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'default_config.json')
            if os.path.exists(config_path):
                with open(config_path, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
                self.logger.info("配置加载成功")
        except Exception as e:
            self.logger.error(f"加载配置失败: {str(e)}")
            self.config = {}
    
    def _on_upscale_changed(self, index):
        """放大倍数改变"""
        pass
    
    def _select_folder(self):
        """选择文件夹"""
        folder_path = QFileDialog.getExistingDirectory(
            self,
            "选择包含扫描图片的文件夹",
            "",
            QFileDialog.Option.ShowDirsOnly
        )
        
        if folder_path:
            self.current_folder = folder_path
            self.folder_label.setText(f"已选择: {folder_path}")
            
            # 列出图片文件
            image_files = FileUtils.list_images_in_directory(folder_path)
            self.file_count_label.setText(f"文件数: {len(image_files)}")
            
            # 启用开始按钮
            self.start_btn.setEnabled(len(image_files) > 0)
            
            # 显示第一张图片
            if image_files:
                self._show_preview(image_files[0], self.original_preview)
            
            self.statusBar().showMessage(f"已加载 {len(image_files)} 张图片")
            self.logger.info(f"选择文件夹: {folder_path}，共 {len(image_files)} 张图片")
    
    def _select_files(self):
        """选择文件"""
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "选择图片文件",
            "",
            "图片文件 (*.jpg *.jpeg *.png *.bmp *.tiff *.tif);;所有文件 (*)"
        )
        
        if files:
            self.current_folder = os.path.dirname(files[0])
            self.folder_label.setText(f"已选择 {len(files)} 个文件")
            
            # 更新文件计数
            self.file_count_label.setText(f"文件数: {len(files)}")
            
            # 启用开始按钮
            self.start_btn.setEnabled(True)
            
            # 显示第一张图片
            if files:
                self._show_preview(files[0], self.original_preview)
            
            self.statusBar().showMessage(f"已选择 {len(files)} 张图片")
            self.logger.info(f"选择文件: {len(files)} 个")
    
    def _show_preview(self, image_path: str, preview_widget: PreviewWidget):
        """显示图像预览"""
        try:
            image = cv2.imread(image_path)
            if image is not None:
                preview_widget.set_image(image)
        except Exception as e:
            self.logger.error(f"显示预览失败: {str(e)}")
    
    def _start_processing(self):
        """开始处理"""
        if not self.current_folder:
            QMessageBox.warning(self, "警告", "请先选择文件夹")
            return
        
        # 更新配置
        self._update_config_from_ui()
        
        # 创建处理器
        self.processor = BatchProcessor(self.config)
        
        # 创建处理线程
        self.processing_thread = ProcessingThread(self.processor, self.current_folder)
        self.processing_thread.progress_updated.connect(self._on_progress_updated)
        self.processing_thread.file_completed.connect(self._on_file_completed)
        self.processing_thread.error_occurred.connect(self._on_error_occurred)
        self.processing_thread.processing_finished.connect(self._on_processing_finished)
        
        # 更新UI状态
        self.start_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self.progress_bar.setValue(0)
        self.status_label.setText("正在处理...")
        
        # 启动处理线程
        self.processing_thread.start()
        
        self.logger.info("开始批量处理")
    
    def _cancel_processing(self):
        """取消处理"""
        if self.processor and self.processor.is_processing():
            self.processor.cancel_processing()
            self.cancel_btn.setEnabled(False)
            self.status_label.setText("正在取消...")
            self.logger.info("用户请求取消处理")
    
    def _update_config_from_ui(self):
        """从UI更新配置"""
        # 放大倍数
        upscale_index = self.upscale_combo.currentIndex()
        self.config.setdefault('processing', {}).setdefault('image_enhancement', {})['upscale_factor'] = upscale_index + 2
        
        # 降噪
        self.config.setdefault('processing', {}).setdefault('image_enhancement', {}).setdefault('denoise', {})['enabled'] = self.denoise_check.isChecked()
        
        # 锐化
        self.config.setdefault('processing', {}).setdefault('image_enhancement', {}).setdefault('sharpen', {})['enabled'] = self.sharpen_check.isChecked()
        
        # 对比度
        self.config.setdefault('processing', {}).setdefault('image_enhancement', {}).setdefault('contrast', {})['enabled'] = self.contrast_check.isChecked()
        
        # OCR
        if self.ocr_check.isChecked():
            self.config.setdefault('ocr', {})['enabled'] = True
        else:
            self.config.setdefault('ocr', {})['enabled'] = False
    
    def _on_progress_updated(self, completed, total, current_file):
        """处理进度更新"""
        progress = int((completed / total) * 100) if total > 0 else 0
        self.progress_bar.setValue(progress)
        self.processed_label.setText(f"已处理: {completed}/{total}")
        self.status_label.setText(f"处理中: {os.path.basename(current_file)}")
    
    def _on_file_completed(self, file_path, success):
        """文件处理完成"""
        status = "成功" if success else "失败"
        self.log_text.append(f"[{status}] {os.path.basename(file_path)}")
    
    def _on_error_occurred(self, file_path, error_message):
        """发生错误"""
        self.log_text.append(f"[错误] {os.path.basename(file_path)}: {error_message}")
    
    def _on_processing_finished(self, result):
        """处理完成"""
        # 恢复UI状态
        self.start_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        
        if result.get('success'):
            self.progress_bar.setValue(100)
            self.status_label.setText("处理完成")
            
            # 显示结果
            completed = result.get('completed_count', 0)
            failed = result.get('failed_count', 0)
            total_time = result.get('total_time', 0)
            
            message = f"处理完成！\n\n成功: {completed} 张\n失败: {failed} 张\n总耗时: {total_time:.2f} 秒"
            QMessageBox.information(self, "处理完成", message)
            
            self.log_text.append(f"\n处理完成: 成功 {completed} 张，失败 {failed} 张，耗时 {total_time:.2f} 秒")
        else:
            self.status_label.setText("处理失败")
            error_msg = result.get('error', '未知错误')
            QMessageBox.warning(self, "处理失败", f"处理失败: {error_msg}")
        
        self.logger.info(f"处理完成: {result}")
    
    def _show_ocr_config(self):
        """显示OCR配置对话框"""
        dialog = ConfigDialog(self, config_type="ocr")
        if dialog.exec():
            # 更新配置
            ocr_config = dialog.get_config()
            self.config['ocr'] = ocr_config
            self.logger.info("OCR配置已更新")
    
    def _show_processing_config(self):
        """显示处理参数配置对话框"""
        dialog = ConfigDialog(self, config_type="processing")
        if dialog.exec():
            # 更新配置
            processing_config = dialog.get_config()
            self.config['processing'] = processing_config
            self.logger.info("处理参数配置已更新")
    
    def _show_about(self):
        """显示关于对话框"""
        QMessageBox.about(
            self,
            "关于",
            "书籍扫描图像智能处理工具 v1.0\n\n"
            "功能：\n"
            "- 自动识别书页区域\n"
            "- 旋转纠偏\n"
            "- 图像增强（超分、降噪、锐化）\n"
            "- OCR文字识别\n\n"
            "技术栈：Python + PyQt6 + OpenCV"
        )
    
    def closeEvent(self, event):
        """窗口关闭事件"""
        if self.processor and self.processor.is_processing():
            reply = QMessageBox.question(
                self,
                "确认退出",
                "正在处理中，确定要退出吗？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.No:
                event.ignore()
                return
            
            self.processor.cancel_processing()
        
        event.accept()