# 图像预览组件

from PyQt6.QtWidgets import QLabel, QWidget, QVBoxLayout, QHBoxLayout
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QImage, QPixmap, QMouseEvent
import cv2
import numpy as np
from typing import Optional


class PreviewWidget(QWidget):
    """图像预览组件"""
    
    # 鼠标点击信号
    clicked = pyqtSignal(int, int)  # x, y
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
        self._image = None
        self._original_pixmap = None
        self._scale_factor = 1.0
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 图像显示标签
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setStyleSheet("background-color: #f0f0f0;")
        self.image_label.setMinimumSize(200, 200)
        layout.addWidget(self.image_label)
        
        # 信息标签
        self.info_label = QLabel("无图像")
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.info_label)
    
    def set_image(self, image: np.ndarray):
        """
        设置要显示的图像
        
        Args:
            image: OpenCV格式的图像 (BGR)
        """
        if image is None:
            self.clear()
            return
        
        self._image = image
        
        # 转换为Qt格式
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_image.shape
        bytes_per_line = ch * w
        
        qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
        self._original_pixmap = QPixmap.fromImage(qt_image)
        
        # 更新显示
        self._update_display()
        
        # 更新信息
        h, w = image.shape[:2]
        self.info_label.setText(f"尺寸: {w} x {h}")
    
    def set_pixmap(self, pixmap: QPixmap):
        """
        直接设置QPixmap
        
        Args:
            pixmap: QPixmap对象
        """
        self._original_pixmap = pixmap
        self._image = None
        self._update_display()
        
        if pixmap:
            self.info_label.setText(f"尺寸: {pixmap.width()} x {pixmap.height()}")
        else:
            self.info_label.setText("无图像")
    
    def clear(self):
        """清空图像"""
        self._image = None
        self._original_pixmap = None
        self.image_label.clear()
        self.image_label.setText("无图像")
        self.info_label.setText("无图像")
    
    def _update_display(self):
        """更新显示"""
        if self._original_pixmap is None:
            return
        
        # 获取标签大小
        label_size = self.image_label.size()
        
        # 计算缩放比例
        pixmap_size = self._original_pixmap.size()
        
        # 保持纵横比缩放
        scaled_pixmap = self._original_pixmap.scaled(
            label_size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        
        self.image_label.setPixmap(scaled_pixmap)
        
        # 计算实际缩放比例
        if pixmap_size.width() > 0 and pixmap_size.height() > 0:
            self._scale_factor = min(
                label_size.width() / pixmap_size.width(),
                label_size.height() / pixmap_size.height()
            )
    
    def resizeEvent(self, event):
        """窗口大小改变事件"""
        super().resizeEvent(event)
        self._update_display()
    
    def mousePressEvent(self, event: QMouseEvent):
        """鼠标点击事件"""
        if event.button() == Qt.MouseButton.LeftButton:
            # 计算图像坐标
            if self._original_pixmap and self._scale_factor > 0:
                x = int(event.position().x() / self._scale_factor)
                y = int(event.position().y() / self._scale_factor)
                self.clicked.emit(x, y)
    
    def get_image(self) -> Optional[np.ndarray]:
        """获取当前图像"""
        return self._image
    
    def get_image_at(self, x: int, y: int) -> Optional[tuple]:
        """
        获取指定位置的像素值
        
        Args:
            x: x坐标
            y: y坐标
            
        Returns:
            像素值 (B, G, R) 或 None
        """
        if self._image is None:
            return None
        
        h, w = self._image.shape[:2]
        if 0 <= x < w and 0 <= y < h:
            return tuple(self._image[y, x].tolist())
        return None
    
    def fit_to_window(self):
        """适应窗口大小"""
        self._update_display()
    
    def zoom_in(self, factor: float = 1.25):
        """放大"""
        if self._original_pixmap:
            new_size = QSize(
                int(self._original_pixmap.width() * factor),
                int(self._original_pixmap.height() * factor)
            )
            scaled_pixmap = self._original_pixmap.scaled(
                new_size,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.image_label.setPixmap(scaled_pixmap)
    
    def zoom_out(self, factor: float = 0.8):
        """缩小"""
        if self._original_pixmap:
            new_size = QSize(
                int(self._original_pixmap.width() * factor),
                int(self._original_pixmap.height() * factor)
            )
            scaled_pixmap = self._original_pixmap.scaled(
                new_size,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.image_label.setPixmap(scaled_pixmap)
    
    def zoom_to_fit(self):
        """缩放到适应"""
        self.fit_to_window()
    
    def get_scale_factor(self) -> float:
        """获取当前缩放比例"""
        return self._scale_factor