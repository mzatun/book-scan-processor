# 配置对话框

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget,
    QLabel, QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox,
    QCheckBox, QPushButton, QGroupBox, QFormLayout,
    QMessageBox, QTextEdit, QSlider, QWidget
)
from PyQt6.QtCore import Qt
from typing import Dict, Any, Optional


class ConfigDialog(QDialog):
    """配置对话框"""
    
    def __init__(self, parent=None, config_type: str = "ocr", config: Optional[Dict] = None):
        """
        初始化配置对话框
        
        Args:
            parent: 父窗口
            config_type: 配置类型 ('ocr' 或 'processing')
            config: 当前配置
        """
        super().__init__(parent)
        self.config_type = config_type
        self.config = config or {}
        
        self._init_ui()
        self._load_config()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle(f"{'OCR' if self.config_type == 'ocr' else '处理参数'}配置")
        self.setMinimumSize(500, 400)
        
        layout = QVBoxLayout(self)
        
        # 创建标签页
        self.tab_widget = QTabWidget()
        
        if self.config_type == "ocr":
            self._create_ocr_tab()
        else:
            self._create_processing_tab()
        
        layout.addWidget(self.tab_widget)
        
        # 按钮
        btn_layout = QHBoxLayout()
        
        self.save_btn = QPushButton("保存")
        self.save_btn.clicked.connect(self.accept)
        btn_layout.addWidget(self.save_btn)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)
        
        self.reset_btn = QPushButton("恢复默认")
        self.reset_btn.clicked.connect(self._reset_config)
        btn_layout.addWidget(self.reset_btn)
        
        layout.addLayout(btn_layout)
    
    def _create_ocr_tab(self):
        """创建OCR配置标签页"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # 基本设置组
        basic_group = QGroupBox("基本设置")
        basic_layout = QFormLayout()
        
        # OCR服务类型
        self.service_combo = QComboBox()
        self.service_combo.addItems(["百度OCR", "腾讯OCR", "阿里云OCR", "自定义API"])
        self.service_combo.currentIndexChanged.connect(self._on_service_changed)
        basic_layout.addRow("OCR服务:", self.service_combo)
        
        # API地址
        self.api_url_edit = QLineEdit()
        self.api_url_edit.setPlaceholderText("请输入API地址")
        basic_layout.addRow("API地址:", self.api_url_edit)
        
        # API密钥
        self.api_key_edit = QLineEdit()
        self.api_key_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.api_key_edit.setPlaceholderText("请输入API密钥")
        basic_layout.addRow("API密钥:", self.api_key_edit)
        
        # API密钥ID
        self.api_secret_edit = QLineEdit()
        self.api_secret_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.api_secret_edit.setPlaceholderText("请输入密钥ID（如需要）")
        basic_layout.addRow("密钥ID:", self.api_secret_edit)
        
        basic_group.setLayout(basic_layout)
        layout.addWidget(basic_group)
        
        # 高级设置组
        advanced_group = QGroupBox("高级设置")
        advanced_layout = QFormLayout()
        
        # 语言选择
        self.language_combo = QComboBox()
        self.language_combo.addItems(["中英文混合", "中文", "英文", "日文", "韩文"])
        advanced_layout.addRow("识别语言:", self.language_combo)
        
        # 检测方向
        self.detect_direction_check = QCheckBox("启用")
        self.detect_direction_check.setChecked(True)
        advanced_layout.addRow("方向检测:", self.detect_direction_check)
        
        # 段落检测
        self.paragraph_check = QCheckBox("启用")
        advanced_layout.addRow("段落检测:", self.paragraph_check)
        
        # 概率输出
        self.probability_check = QCheckBox("启用")
        advanced_layout.addRow("概率输出:", self.probability_check)
        
        advanced_group.setLayout(advanced_layout)
        layout.addWidget(advanced_group)
        
        # 测试连接按钮
        self.test_btn = QPushButton("测试连接")
        self.test_btn.clicked.connect(self._test_connection)
        layout.addWidget(self.test_btn)
        
        # 结果显示
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setMaximumHeight(80)
        layout.addWidget(self.result_text)
        
        self.tab_widget.addTab(tab, "OCR配置")
    
    def _create_processing_tab(self):
        """创建处理参数配置标签页"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # 书页检测组
        detection_group = QGroupBox("书页检测")
        detection_layout = QFormLayout()
        
        # 灵敏度
        self.sensitivity_slider = QSlider(Qt.Orientation.Horizontal)
        self.sensitivity_slider.setRange(0, 100)
        self.sensitivity_slider.setValue(70)
        self.sensitivity_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.sensitivity_slider.setTickInterval(10)
        sensitivity_layout = QHBoxLayout()
        sensitivity_layout.addWidget(self.sensitivity_slider)
        self.sensitivity_label = QLabel("70%")
        self.sensitivity_slider.valueChanged.connect(
            lambda v: self.sensitivity_label.setText(f"{v}%")
        )
        sensitivity_layout.addWidget(self.sensitivity_label)
        detection_layout.addRow("灵敏度:", sensitivity_layout)
        
        # 最小面积
        self.min_area_spin = QSpinBox()
        self.min_area_spin.setRange(100, 100000)
        self.min_area_spin.setValue(1000)
        self.min_area_spin.setSuffix(" 像素")
        detection_layout.addRow("最小面积:", self.min_area_spin)
        
        detection_group.setLayout(detection_layout)
        layout.addWidget(detection_group)
        
        # 几何校正组
        correction_group = QGroupBox("几何校正")
        correction_layout = QFormLayout()
        
        # 角度阈值
        self.angle_threshold_spin = QDoubleSpinBox()
        self.angle_threshold_spin.setRange(0.1, 10.0)
        self.angle_threshold_spin.setValue(0.5)
        self.angle_threshold_spin.setSuffix(" 度")
        self.angle_threshold_spin.setSingleStep(0.1)
        correction_layout.addRow("角度阈值:", self.angle_threshold_spin)
        
        # 校正方法
        self.correction_method_combo = QComboBox()
        self.correction_method_combo.addItems(["自动", "Hough变换", "最小外接矩形"])
        correction_layout.addRow("校正方法:", self.correction_method_combo)
        
        correction_group.setLayout(correction_layout)
        layout.addWidget(correction_group)
        
        # 图像增强组
        enhancement_group = QGroupBox("图像增强")
        enhancement_layout = QFormLayout()
        
        # 放大倍数
        self.upscale_combo = QComboBox()
        self.upscale_combo.addItems(["2倍", "3倍", "4倍"])
        enhancement_layout.addRow("放大倍数:", self.upscale_combo)
        
        # 降噪设置
        self.denoise_check = QCheckBox("启用降噪")
        self.denoise_check.setChecked(True)
        enhancement_layout.addRow("", self.denoise_check)
        
        self.denoise_method_combo = QComboBox()
        self.denoise_method_combo.addItems(["高斯滤波", "双边滤波", "非局部均值"])
        enhancement_layout.addRow("降噪方法:", self.denoise_method_combo)
        
        # 降噪强度
        self.denoise_strength_slider = QSlider(Qt.Orientation.Horizontal)
        self.denoise_strength_slider.setRange(0, 100)
        self.denoise_strength_slider.setValue(50)
        denoise_layout = QHBoxLayout()
        denoise_layout.addWidget(self.denoise_strength_slider)
        self.denoise_strength_label = QLabel("50%")
        self.denoise_strength_slider.valueChanged.connect(
            lambda v: self.denoise_strength_label.setText(f"{v}%")
        )
        denoise_layout.addWidget(self.denoise_strength_label)
        enhancement_layout.addRow("降噪强度:", denoise_layout)
        
        # 锐化设置
        self.sharpen_check = QCheckBox("启用锐化")
        self.sharpen_check.setChecked(True)
        enhancement_layout.addRow("", self.sharpen_check)
        
        # 锐化强度
        self.sharpen_amount_spin = QDoubleSpinBox()
        self.sharpen_amount_spin.setRange(0.1, 5.0)
        self.sharpen_amount_spin.setValue(1.5)
        self.sharpen_amount_spin.setSingleStep(0.1)
        enhancement_layout.addRow("锐化强度:", self.sharpen_amount_spin)
        
        # 对比度增强
        self.contrast_check = QCheckBox("启用对比度增强")
        self.contrast_check.setChecked(True)
        enhancement_layout.addRow("", self.contrast_check)
        
        self.contrast_method_combo = QComboBox()
        self.contrast_method_combo.addItems(["CLAHE", "直方图均衡化"])
        enhancement_layout.addRow("对比度方法:", self.contrast_method_combo)
        
        enhancement_group.setLayout(enhancement_layout)
        layout.addWidget(enhancement_group)
        
        # 输出设置组
        output_group = QGroupBox("输出设置")
        output_layout = QFormLayout()
        
        # 输出格式
        self.output_format_combo = QComboBox()
        self.output_format_combo.addItems(["PNG", "JPEG", "TIFF"])
        output_layout.addRow("输出格式:", self.output_format_combo)
        
        # 输出质量
        self.output_quality_spin = QSpinBox()
        self.output_quality_spin.setRange(1, 100)
        self.output_quality_spin.setValue(95)
        self.output_quality_spin.setSuffix("%")
        output_layout.addRow("输出质量:", self.output_quality_spin)
        
        output_group.setLayout(output_layout)
        layout.addWidget(output_group)
        
        self.tab_widget.addTab(tab, "处理参数")
    
    def _load_config(self):
        """加载配置"""
        if self.config_type == "ocr":
            self._load_ocr_config()
        else:
            self._load_processing_config()
    
    def _load_ocr_config(self):
        """加载OCR配置"""
        # 服务类型
        service_type = self.config.get('service_type', 'baidu')
        service_map = {'baidu': 0, 'tencent': 1, 'aliyun': 2, 'custom': 3}
        self.service_combo.setCurrentIndex(service_map.get(service_type, 0))
        
        # API地址
        self.api_url_edit.setText(self.config.get('api_url', ''))
        
        # API密钥
        self.api_key_edit.setText(self.config.get('api_key', ''))
        
        # API密钥ID
        self.api_secret_edit.setText(self.config.get('api_secret', ''))
        
        # 高级参数
        extra_params = self.config.get('extra_params', {})
        
        # 语言
        language_map = {'CHN_ENG': 0, 'CHN': 1, 'ENG': 2, 'JAP': 3, 'KOR': 4}
        language = extra_params.get('language', 'CHN_ENG')
        self.language_combo.setCurrentIndex(language_map.get(language, 0))
        
        # 方向检测
        self.detect_direction_check.setChecked(
            extra_params.get('detect_direction', 'true') == 'true'
        )
        
        # 段落检测
        self.paragraph_check.setChecked(
            extra_params.get('paragraph', 'false') == 'true'
        )
        
        # 概率输出
        self.probability_check.setChecked(
            extra_params.get('probability', 'false') == 'true'
        )
    
    def _load_processing_config(self):
        """加载处理参数配置"""
        # 书页检测
        page_detection = self.config.get('page_detection', {})
        self.sensitivity_slider.setValue(int(page_detection.get('sensitivity', 0.7) * 100))
        self.min_area_spin.setValue(page_detection.get('min_area', 1000))
        
        # 几何校正
        geometry_correction = self.config.get('geometry_correction', {})
        self.angle_threshold_spin.setValue(geometry_correction.get('angle_threshold', 0.5))
        
        method_map = {'auto': 0, 'hough': 1, 'minrect': 2}
        method = geometry_correction.get('method', 'auto')
        self.correction_method_combo.setCurrentIndex(method_map.get(method, 0))
        
        # 图像增强
        image_enhancement = self.config.get('image_enhancement', {})
        self.upscale_combo.setCurrentIndex(image_enhancement.get('upscale_factor', 2) - 2)
        
        denoise = image_enhancement.get('denoise', {})
        self.denoise_check.setChecked(denoise.get('enabled', True))
        denoise_method_map = {'gaussian': 0, 'bilateral': 1, 'nlm': 2}
        self.denoise_method_combo.setCurrentIndex(
            denoise_method_map.get(denoise.get('method', 'gaussian'), 0)
        )
        self.denoise_strength_slider.setValue(int(denoise.get('strength', 0.5) * 100))
        
        sharpen = image_enhancement.get('sharpen', {})
        self.sharpen_check.setChecked(sharpen.get('enabled', True))
        self.sharpen_amount_spin.setValue(sharpen.get('amount', 1.5))
        
        contrast = image_enhancement.get('contrast', {})
        self.contrast_check.setChecked(contrast.get('enabled', True))
        contrast_method_map = {'clahe': 0, 'histogram': 1}
        self.contrast_method_combo.setCurrentIndex(
            contrast_method_map.get(contrast.get('method', 'clahe'), 0)
        )
        
        # 输出设置
        output = self.config.get('output', {})
        format_map = {'png': 0, 'jpg': 1, 'jpeg': 1, 'tiff': 2}
        self.output_format_combo.setCurrentIndex(
            format_map.get(output.get('format', 'png'), 0)
        )
        self.output_quality_spin.setValue(output.get('quality', 95))
    
    def _on_service_changed(self, index):
        """服务类型改变"""
        service_types = ['baidu', 'tencent', 'aliyun', 'custom']
        service_type = service_types[index]
        
        # 根据服务类型设置默认URL
        default_urls = {
            'baidu': 'https://aip.baidubce.com/rpc/2.0/ocr/v1/accurate_basic',
            'tencent': 'https://ocr.tencentcloudapi.com/',
            'aliyun': 'https://ocr-api.cn-hangzhou.aliyuncs.com/',
            'custom': ''
        }
        
        self.api_url_edit.setText(default_urls.get(service_type, ''))
    
    def _test_connection(self):
        """测试连接"""
        self.result_text.setText("正在测试连接...")
        
        # 这里可以添加实际的连接测试逻辑
        # 目前只是模拟
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(1000, lambda: self.result_text.setText("连接测试完成"))
    
    def _reset_config(self):
        """重置配置"""
        reply = QMessageBox.question(
            self,
            "确认重置",
            "确定要恢复默认配置吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # 重置为默认值
            self.config = {}
            self._load_config()
            QMessageBox.information(self, "提示", "已恢复默认配置")
    
    def get_config(self) -> Dict[str, Any]:
        """获取配置"""
        if self.config_type == "ocr":
            return self._get_ocr_config()
        else:
            return self._get_processing_config()
    
    def _get_ocr_config(self) -> Dict[str, Any]:
        """获取OCR配置"""
        service_types = ['baidu', 'tencent', 'aliyun', 'custom']
        
        # 语言映射
        language_map = {0: 'CHN_ENG', 1: 'CHN', 2: 'ENG', 3: 'JAP', 4: 'KOR'}
        
        return {
            'service_type': service_types[self.service_combo.currentIndex()],
            'api_url': self.api_url_edit.text(),
            'api_key': self.api_key_edit.text(),
            'api_secret': self.api_secret_edit.text(),
            'extra_params': {
                'language': language_map.get(self.language_combo.currentIndex(), 'CHN_ENG'),
                'detect_direction': 'true' if self.detect_direction_check.isChecked() else 'false',
                'paragraph': 'true' if self.paragraph_check.isChecked() else 'false',
                'probability': 'true' if self.probability_check.isChecked() else 'false'
            }
        }
    
    def _get_processing_config(self) -> Dict[str, Any]:
        """获取处理参数配置"""
        # 方法映射
        method_map = {0: 'auto', 1: 'hough', 2: 'minrect'}
        denoise_method_map = {0: 'gaussian', 1: 'bilateral', 2: 'nlm'}
        contrast_method_map = {0: 'clahe', 1: 'histogram'}
        format_map = {0: 'png', 1: 'jpg', 2: 'tiff'}
        
        return {
            'page_detection': {
                'sensitivity': self.sensitivity_slider.value() / 100,
                'min_area': self.min_area_spin.value()
            },
            'geometry_correction': {
                'angle_threshold': self.angle_threshold_spin.value(),
                'method': method_map.get(self.correction_method_combo.currentIndex(), 'auto')
            },
            'image_enhancement': {
                'upscale_factor': self.upscale_combo.currentIndex() + 2,
                'denoise': {
                    'enabled': self.denoise_check.isChecked(),
                    'method': denoise_method_map.get(self.denoise_method_combo.currentIndex(), 'gaussian'),
                    'strength': self.denoise_strength_slider.value() / 100
                },
                'sharpen': {
                    'enabled': self.sharpen_check.isChecked(),
                    'amount': self.sharpen_amount_spin.value()
                },
                'contrast': {
                    'enabled': self.contrast_check.isChecked(),
                    'method': contrast_method_map.get(self.contrast_method_combo.currentIndex(), 'clahe')
                }
            },
            'output': {
                'format': format_map.get(self.output_format_combo.currentIndex(), 'png'),
                'quality': self.output_quality_spin.value()
            }
        }