# 图像增强模块

import cv2
import numpy as np
from typing import Optional, Tuple


class ImageEnhancer:
    """图像增强模块"""
    
    def __init__(
        self,
        upscale_factor: int = 2,
        denoise_enabled: bool = True,
        denoise_method: str = 'gaussian',
        denoise_strength: float = 0.5,
        sharpen_enabled: bool = True,
        sharpen_amount: float = 1.5,
        sharpen_radius: float = 1.0,
        contrast_enabled: bool = True,
        contrast_method: str = 'clahe',
        clip_limit: float = 2.0,
        binarize_enabled: bool = False,
        binarize_method: str = 'otsu'
    ):
        """
        初始化图像增强器
        
        Args:
            upscale_factor: 放大倍数 (2-4)
            denoise_enabled: 是否启用降噪
            denoise_method: 降噪方法 ('gaussian', 'bilateral', 'nlm')
            denoise_strength: 降噪强度
            sharpen_enabled: 是否启用锐化
            sharpen_amount: 锐化强度
            sharpen_radius: 锐化半径
            contrast_enabled: 是否启用对比度增强
            contrast_method: 对比度增强方法 ('clahe', 'histogram')
            clip_limit: CLAHE的clip_limit
            binarize_enabled: 是否启用二值化
            binarize_method: 二值化方法 ('otsu', 'adaptive')
        """
        self.upscale_factor = max(2, min(4, upscale_factor))
        self.denoise_enabled = denoise_enabled
        self.denoise_method = denoise_method
        self.denoise_strength = denoise_strength
        self.sharpen_enabled = sharpen_enabled
        self.sharpen_amount = sharpen_amount
        self.sharpen_radius = sharpen_radius
        self.contrast_enabled = contrast_enabled
        self.contrast_method = contrast_method
        self.clip_limit = clip_limit
        self.binarize_enabled = binarize_enabled
        self.binarize_method = binarize_method
    
    def upscale(self, image: np.ndarray, scale: Optional[int] = None) -> np.ndarray:
        """
        提升分辨率
        
        Args:
            image: 输入图像
            scale: 放大倍数
            
        Returns:
            放大后的图像
        """
        if image is None:
            return None
        
        if scale is None:
            scale = self.upscale_factor
        
        scale = max(2, min(4, scale))
        
        h, w = image.shape[:2]
        new_w = w * scale
        new_h = h * scale
        
        # 使用双三次插值
        upscaled = cv2.resize(
            image,
            (new_w, new_h),
            interpolation=cv2.INTER_CUBIC
        )
        
        return upscaled
    
    def denoise(self, image: np.ndarray, method: Optional[str] = None) -> np.ndarray:
        """
        降噪处理
        
        Args:
            image: 输入图像
            method: 降噪方法
            
        Returns:
            降噪后的图像
        """
        if image is None:
            return None
        
        if not self.denoise_enabled:
            return image
        
        if method is None:
            method = self.denoise_method
        
        # 根据降噪强度调整参数
        strength = self.denoise_strength
        
        if method == 'gaussian':
            # 高斯滤波
            kernel_size = int(3 + strength * 4)  # 3-7
            if kernel_size % 2 == 0:
                kernel_size += 1
            return cv2.GaussianBlur(image, (kernel_size, kernel_size), 0)
        
        elif method == 'bilateral':
            # 双边滤波
            d = int(5 + strength * 10)  # 5-15
            sigma_color = 50 + strength * 150  # 50-200
            sigma_space = 50 + strength * 150  # 50-200
            return cv2.bilateralFilter(image, d, sigma_color, sigma_space)
        
        elif method == 'nlm':
            # 非局部均值去噪
            h = int(5 + strength * 15)  # 5-20
            return cv2.fastNlMeansDenoisingColored(
                image, None, h, h, 7, 21
            ) if len(image.shape) == 3 else cv2.fastNlMeansDenoising(
                image, None, h, 7, 21
            )
        
        else:
            return image
    
    def sharpen(self, image: np.ndarray, amount: Optional[float] = None) -> np.ndarray:
        """
        锐化处理
        
        Args:
            image: 输入图像
            amount: 锐化强度
            
        Returns:
            锐化后的图像
        """
        if image is None:
            return None
        
        if not self.sharpen_enabled:
            return image
        
        if amount is None:
            amount = self.sharpen_amount
        
        # USM锐化
        # 首先进行高斯模糊
        radius = self.sharpen_radius
        if radius % 2 == 0:
            radius += 1
        blurred = cv2.GaussianBlur(image, (radius, radius), 0)
        
        # 计算锐化掩码
        sharpened = cv2.addWeighted(image, 1.0 + amount, blurred, -amount, 0)
        
        # 确保像素值在有效范围内
        sharpened = np.clip(sharpened, 0, 255).astype(np.uint8)
        
        return sharpened
    
    def enhance_contrast(self, image: np.ndarray) -> np.ndarray:
        """
        对比度增强
        
        Args:
            image: 输入图像
            
        Returns:
            增强后的图像
        """
        if image is None:
            return None
        
        if not self.contrast_enabled:
            return image
        
        if self.contrast_method == 'clahe':
            # 使用CLAHE自适应直方图均衡化
            clahe = cv2.createCLAHE(
                clipLimit=self.clip_limit,
                tileGridSize=(8, 8)
            )
            
            if len(image.shape) == 3:
                # 转换到LAB色彩空间，只对L通道进行处理
                lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
                l, a, b = cv2.split(lab)
                l_clahe = clahe.apply(l)
                lab_clahe = cv2.merge([l_clahe, a, b])
                return cv2.cvtColor(lab_clahe, cv2.COLOR_LAB2BGR)
            else:
                return clahe.apply(image)
        
        elif self.contrast_method == 'histogram':
            # 直方图均衡化
            if len(image.shape) == 3:
                # 转换到YUV色彩空间
                yuv = cv2.cvtColor(image, cv2.COLOR_BGR2YUV)
                y, u, v = cv2.split(yuv)
                y_eq = cv2.equalizeHist(y)
                yuv_eq = cv2.merge([y_eq, u, v])
                return cv2.cvtColor(yuv_eq, cv2.COLOR_YUV2BGR)
            else:
                return cv2.equalizeHist(image)
        
        else:
            return image
    
    def binarize(self, image: np.ndarray) -> np.ndarray:
        """
        二值化处理
        
        Args:
            image: 输入图像
            
        Returns:
            二值化图像
        """
        if image is None:
            return None
        
        if not self.binarize_enabled:
            return image
        
        # 转换为灰度图
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        if self.binarize_method == 'otsu':
            # Otsu二值化
            _, binary = cv2.threshold(
                gray, 0, 255,
                cv2.THRESH_BINARY + cv2.THRESH_OTSU
            )
        
        elif self.binarize_method == 'adaptive':
            # 自适应阈值二值化
            binary = cv2.adaptiveThreshold(
                gray, 255,
                cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY,
                11, 2
            )
        
        else:
            binary = gray
        
        # 如果原图是彩色图，转换回彩色
        if len(image.shape) == 3:
            return cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR)
        
        return binary
    
    def enhance(
        self,
        image: np.ndarray,
        upscale: bool = True,
        denoise: bool = True,
        sharpen: bool = True,
        contrast: bool = True,
        binarize: bool = False
    ) -> np.ndarray:
        """
        执行完整的图像增强流程
        
        Args:
            image: 输入图像
            upscale: 是否进行超分辨率
            denoise: 是否进行降噪
            sharpen: 是否进行锐化
            contrast: 是否进行对比度增强
            binarize: 是否进行二值化
            
        Returns:
            增强后的图像
        """
        if image is None:
            return None
        
        result = image.copy()
        
        # 1. 超分辨率
        if upscale:
            result = self.upscale(result)
        
        # 2. 降噪
        if denoise:
            result = self.denoise(result)
        
        # 3. 对比度增强
        if contrast:
            result = self.enhance_contrast(result)
        
        # 4. 锐化
        if sharpen:
            result = self.sharpen(result)
        
        # 5. 二值化
        if binarize:
            result = self.binarize(result)
        
        return result
    
    def get_enhancement_info(self, original: np.ndarray, enhanced: np.ndarray) -> dict:
        """
        获取增强信息
        
        Args:
            original: 原始图像
            enhanced: 增强后的图像
            
        Returns:
            增强信息字典
        """
        if original is None or enhanced is None:
            return {}
        
        orig_h, orig_w = original.shape[:2]
        enh_h, enh_w = enhanced.shape[:2]
        
        return {
            'original_size': (orig_w, orig_h),
            'enhanced_size': (enh_w, enh_h),
            'scale_factor': enh_w / orig_w if orig_w > 0 else 1,
            'size_increase': f"{((enh_w * enh_h) / (orig_w * orig_h) - 1) * 100:.1f}%" if orig_w * orig_h > 0 else "0%"
        }