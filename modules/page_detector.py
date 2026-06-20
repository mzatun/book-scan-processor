# 书页区域检测模块

import cv2
import numpy as np
from typing import Tuple, List, Optional


class PageDetector:
    """书页区域检测模块"""
    
    def __init__(self, sensitivity: float = 0.7, min_area: int = 1000):
        """
        初始化书页检测器
        
        Args:
            sensitivity: 检测灵敏度 (0-1)
            min_area: 最小面积阈值（像素）
        """
        self.sensitivity = sensitivity
        self.min_area = min_area
    
    def detect_page_region(self, image: np.ndarray) -> Tuple[Optional[np.ndarray], Optional[List[int]]]:
        """
        检测书页区域
        
        Args:
            image: 输入图像 (BGR格式)
            
        Returns:
            Tuple[cropped_image, bbox]: 裁剪后的图像和边界框 [x, y, w, h]
        """
        if image is None:
            return None, None
        
        # 转换为灰度图
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # 应用高斯模糊减少噪声
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # 边缘检测
        edges = self._detect_edges(blurred)
        
        # 查找轮廓
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return None, None
        
        # 找到最大的轮廓（应该是书页）
        page_contour = self._find_largest_contour(contours)
        
        if page_contour is None:
            return None, None
        
        # 获取边界框
        x, y, w, h = cv2.boundingRect(page_contour)
        
        # 验证边界框
        if not self._validate_bbox(image.shape, x, y, w, h):
            return None, None
        
        # 裁剪图像
        cropped = image[y:y+h, x:x+w]
        
        return cropped, [x, y, w, h]
    
    def _detect_edges(self, gray_image: np.ndarray) -> np.ndarray:
        """
        边缘检测
        
        Args:
            gray_image: 灰度图像
            
        Returns:
            边缘图像
        """
        # 根据灵敏度调整阈值
        low_threshold = int(50 * (1 - self.sensitivity))
        high_threshold = int(150 * (1 - self.sensitivity))
        
        # Canny边缘检测
        edges = cv2.Canny(gray_image, low_threshold, high_threshold)
        
        # 形态学操作，连接边缘
        kernel = np.ones((3, 3), np.uint8)
        edges = cv2.dilate(edges, kernel, iterations=2)
        edges = cv2.erode(edges, kernel, iterations=1)
        
        return edges
    
    def _find_largest_contour(self, contours: List[np.ndarray]) -> Optional[np.ndarray]:
        """
        找到最大的有效轮廓
        
        Args:
            contours: 轮廓列表
            
        Returns:
            最大的有效轮廓
        """
        if not contours:
            return None
        
        # 按面积排序，从大到小
        sorted_contours = sorted(contours, key=cv2.contourArea, reverse=True)
        
        for contour in sorted_contours:
            # 检查轮廓面积
            area = cv2.contourArea(contour)
            if area < self.min_area:
                continue
            
            # 检查轮廓是否接近矩形
            if self._is_rectangular(contour):
                return contour
        
        # 如果没有找到接近矩形的轮廓，返回最大的
        return sorted_contours[0] if sorted_contours else None
    
    def _is_rectangular(self, contour: np.ndarray, tolerance: float = 0.1) -> bool:
        """
        检查轮廓是否接近矩形
        
        Args:
            contour: 轮廓
            tolerance: 容差
            
        Returns:
            是否接近矩形
        """
        # 获取轮廓周长
        perimeter = cv2.arcLength(contour, True)
        
        # 近似多边形
        approx = cv2.approxPolyDP(contour, 0.02 * perimeter, True)
        
        # 矩形应该有4个顶点
        if len(approx) != 4:
            return False
        
        # 检查角度是否接近90度
        angles = self._calculate_angles(approx)
        for angle in angles:
            if abs(angle - 90) > tolerance * 90:
                return False
        
        return True
    
    def _calculate_angles(self, polygon: np.ndarray) -> List[float]:
        """
        计算多边形的角度
        
        Args:
            polygon: 多边形顶点
            
        Returns:
            角度列表
        """
        angles = []
        points = polygon.reshape(-1, 2)
        
        for i in range(len(points)):
            p1 = points[i]
            p2 = points[(i + 1) % len(points)]
            p3 = points[(i + 2) % len(points)]
            
            # 计算向量
            v1 = p1 - p2
            v2 = p3 - p2
            
            # 计算角度
            cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
            cos_angle = np.clip(cos_angle, -1.0, 1.0)
            angle = np.degrees(np.arccos(cos_angle))
            
            angles.append(angle)
        
        return angles
    
    def _validate_bbox(
        self,
        image_shape: Tuple[int, ...],
        x: int,
        y: int,
        w: int,
        h: int
    ) -> bool:
        """
        验证边界框是否有效
        
        Args:
            image_shape: 图像形状
            x, y, w, h: 边界框参数
            
        Returns:
            是否有效
        """
        img_h, img_w = image_shape[:2]
        
        # 检查边界框是否在图像范围内
        if x < 0 or y < 0 or x + w > img_w or y + h > img_h:
            return False
        
        # 检查宽度和高度是否有效
        if w <= 0 or h <= 0:
            return False
        
        # 检查面积是否足够
        if w * h < self.min_area:
            return False
        
        return True
    
    def adjust_detection(
        self,
        image: np.ndarray,
        bbox: List[int]
    ) -> Optional[np.ndarray]:
        """
        手动调整检测区域
        
        Args:
            image: 原始图像
            bbox: 调整后的边界框 [x, y, w, h]
            
        Returns:
            裁剪后的图像
        """
        if image is None or len(bbox) != 4:
            return None
        
        x, y, w, h = bbox
        
        # 验证边界框
        if not self._validate_bbox(image.shape, x, y, w, h):
            return None
        
        # 裁剪图像
        return image[y:y+h, x:x+w]
    
    def detect_with_contour_approximation(
        self,
        image: np.ndarray
    ) -> Tuple[Optional[np.ndarray], Optional[np.ndarray]]:
        """
        使用轮廓近似检测书页（返回透视变换后的图像）
        
        Args:
            image: 输入图像
            
        Returns:
            Tuple[warped_image, contour]: 透视变换后的图像和轮廓
        """
        if image is None:
            return None, None
        
        # 转换为灰度图
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # 应用高斯模糊
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # 边缘检测
        edges = self._detect_edges(blurred)
        
        # 查找轮廓
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return None, None
        
        # 找到最大的轮廓
        page_contour = self._find_largest_contour(contours)
        
        if page_contour is None:
            return None, None
        
        # 透视变换
        warped = self._four_point_transform(image, page_contour)
        
        return warped, page_contour
    
    def _four_point_transform(
        self,
        image: np.ndarray,
        contour: np.ndarray
    ) -> np.ndarray:
        """
        四点透视变换
        
        Args:
            image: 输入图像
            contour: 轮廓
            
        Returns:
            透视变换后的图像
        """
        # 获取轮廓的矩形
        rect = cv2.minAreaRect(contour)
        box = cv2.boxPoints(rect)
        box = np.intp(box)
        
        # 排序点：左上、右上、右下、左下
        rect = self._order_points(box)
        
        # 计算新图像的宽度和高度
        width_a = np.linalg.norm(rect[2] - rect[3])
        width_b = np.linalg.norm(rect[1] - rect[0])
        max_width = max(int(width_a), int(width_b))
        
        height_a = np.linalg.norm(rect[1] - rect[2])
        height_b = np.linalg.norm(rect[0] - rect[3])
        max_height = max(int(height_a), int(height_b))
        
        # 构建目标点
        dst = np.array([
            [0, 0],
            [max_width - 1, 0],
            [max_width - 1, max_height - 1],
            [0, max_height - 1]
        ], dtype="float32")
        
        # 计算透视变换矩阵
        M = cv2.getPerspectiveTransform(rect.astype(np.float32), dst)
        
        # 应用透视变换
        warped = cv2.warpPerspective(image, M, (max_width, max_height))
        
        return warped
    
    def _order_points(self, points: np.ndarray) -> np.ndarray:
        """
        排序四个点：左上、右上、右下、左下
        
        Args:
            points: 四个点的坐标
            
        Returns:
            排序后的点
        """
        rect = np.zeros((4, 2), dtype="float32")
        
        # 左上角点的x+y最小
        s = points.sum(axis=1)
        rect[0] = points[np.argmin(s)]
        
        # 右下角点的x+y最大
        rect[2] = points[np.argmax(s)]
        
        # 右上角点的y-x最小
        diff = np.diff(points, axis=1)
        rect[1] = points[np.argmin(diff)]
        
        # 左下角点的y-x最大
        rect[3] = points[np.argmax(diff)]
        
        return rect