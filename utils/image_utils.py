# 图像处理工具函数

import cv2
import numpy as np
from typing import Tuple, List, Optional


class ImageUtils:
    """图像处理工具类"""
    
    @staticmethod
    def load_image(file_path: str) -> Optional[np.ndarray]:
        """
        加载图像
        
        Args:
            file_path: 图像文件路径
            
        Returns:
            图像数组（BGR格式），失败返回None
        """
        try:
            image = cv2.imread(file_path)
            return image
        except Exception:
            return None
    
    @staticmethod
    def save_image(image: np.ndarray, file_path: str, quality: int = 95) -> bool:
        """
        保存图像
        
        Args:
            image: 图像数组
            file_path: 保存路径
            quality: 图像质量 (0-100)
            
        Returns:
            是否保存成功
        """
        try:
            # 根据文件扩展名设置编码参数
            ext = file_path.lower().split('.')[-1]
            if ext in ['jpg', 'jpeg']:
                params = [cv2.IMWRITE_JPEG_QUALITY, quality]
            elif ext == 'png':
                params = [cv2.IMWRITE_PNG_COMPRESSION, max(0, min(9, 10 - quality // 10))]
            else:
                params = []
            
            return cv2.imwrite(file_path, image, params)
        except Exception:
            return False
    
    @staticmethod
    def resize_image(
        image: np.ndarray,
        width: Optional[int] = None,
        height: Optional[int] = None,
        scale: Optional[float] = None,
        interpolation: int = cv2.INTER_LINEAR
    ) -> np.ndarray:
        """
        调整图像大小
        
        Args:
            image: 输入图像
            width: 目标宽度
            height: 目标高度
            scale: 缩放比例
            interpolation: 插值方法
            
        Returns:
            调整后的图像
        """
        if image is None:
            return None
        
        h, w = image.shape[:2]
        
        if scale is not None:
            width = int(w * scale)
            height = int(h * scale)
        elif width is not None and height is None:
            height = int(h * width / w)
        elif height is not None and width is None:
            width = int(w * height / h)
        
        if width is None or height is None:
            return image
        
        return cv2.resize(image, (width, height), interpolation=interpolation)
    
    @staticmethod
    def convert_to_grayscale(image: np.ndarray) -> np.ndarray:
        """
        转换为灰度图像
        
        Args:
            image: 输入图像
            
        Returns:
            灰度图像
        """
        if image is None:
            return None
        
        if len(image.shape) == 2:
            return image
        
        return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    @staticmethod
    def convert_to_bgr(image: np.ndarray) -> np.ndarray:
        """
        转换为BGR格式
        
        Args:
            image: 输入图像
            
        Returns:
            BGR格式图像
        """
        if image is None:
            return None
        
        if len(image.shape) == 2:
            return cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        
        if len(image.shape) == 3:
            if image.shape[2] == 4:
                return cv2.cvtColor(image, cv2.COLOR_BGRA2BGR)
            elif image.shape[2] == 3:
                return image
        
        return image
    
    @staticmethod
    def get_image_info(image: np.ndarray) -> dict:
        """
        获取图像信息
        
        Args:
            image: 输入图像
            
        Returns:
            图像信息字典
        """
        if image is None:
            return {}
        
        h, w = image.shape[:2]
        channels = image.shape[2] if len(image.shape) == 3 else 1
        
        return {
            'width': w,
            'height': h,
            'channels': channels,
            'dtype': str(image.dtype),
            'size': image.nbytes,
            'shape': image.shape
        }
    
    @staticmethod
    def crop_image(
        image: np.ndarray,
        x: int,
        y: int,
        width: int,
        height: int
    ) -> np.ndarray:
        """
        裁剪图像
        
        Args:
            image: 输入图像
            x: 左上角x坐标
            y: 左上角y坐标
            width: 裁剪宽度
            height: 裁剪高度
            
        Returns:
            裁剪后的图像
        """
        if image is None:
            return None
        
        h, w = image.shape[:2]
        
        # 边界检查
        x = max(0, min(x, w))
        y = max(0, min(y, h))
        width = min(width, w - x)
        height = min(height, h - y)
        
        return image[y:y+height, x:x+width]
    
    @staticmethod
    def rotate_image(
        image: np.ndarray,
        angle: float,
        center: Optional[Tuple[int, int]] = None,
        scale: float = 1.0,
        border_value: Tuple[int, int, int] = (255, 255, 255)
    ) -> np.ndarray:
        """
        旋转图像
        
        Args:
            image: 输入图像
            angle: 旋转角度（逆时针为正）
            center: 旋转中心点
            scale: 缩放比例
            border_value: 边界填充颜色
            
        Returns:
            旋转后的图像
        """
        if image is None:
            return None
        
        h, w = image.shape[:2]
        
        if center is None:
            center = (w // 2, h // 2)
        
        # 获取旋转矩阵
        M = cv2.getRotationMatrix2D(center, angle, scale)
        
        # 计算旋转后的图像尺寸
        cos = abs(M[0, 0])
        sin = abs(M[0, 1])
        new_w = int(h * sin + w * cos)
        new_h = int(h * cos + w * sin)
        
        # 调整旋转矩阵
        M[0, 2] += (new_w - w) / 2
        M[1, 2] += (new_h - h) / 2
        
        # 执行旋转
        rotated = cv2.warpAffine(
            image, M, (new_w, new_h),
            borderValue=border_value
        )
        
        return rotated
    
    @staticmethod
    def flip_image(image: np.ndarray, flip_code: int = 1) -> np.ndarray:
        """
        翻转图像
        
        Args:
            image: 输入图像
            flip_code: 翻转方式 (0: 垂直, 1: 水平, -1: 水平+垂直)
            
        Returns:
            翻转后的图像
        """
        if image is None:
            return None
        
        return cv2.flip(image, flip_code)
    
    @staticmethod
    def normalize_image(
        image: np.ndarray,
        min_val: float = 0.0,
        max_val: float = 255.0
    ) -> np.ndarray:
        """
        归一化图像
        
        Args:
            image: 输入图像
            min_val: 最小值
            max_val: 最大值
            
        Returns:
            归一化后的图像
        """
        if image is None:
            return None
        
        # 转换为浮点数
        img_float = image.astype(np.float32)
        
        # 归一化到0-1
        img_min = img_float.min()
        img_max = img_float.max()
        
        if img_max - img_min == 0:
            return image
        
        normalized = (img_float - img_min) / (img_max - img_min)
        
        # 缩放到目标范围
        normalized = normalized * (max_val - min_val) + min_val
        
        # 转换回原始数据类型
        if image.dtype == np.uint8:
            return normalized.astype(np.uint8)
        else:
            return normalized.astype(image.dtype)