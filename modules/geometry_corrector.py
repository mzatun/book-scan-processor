# 几何校正模块

import cv2
import numpy as np
from typing import Tuple, List, Optional


class GeometryCorrector:
    """几何校正模块"""
    
    def __init__(self, angle_threshold: float = 0.5, max_rotation: int = 45):
        """
        初始化几何校正器
        
        Args:
            angle_threshold: 角度阈值（小于此角度不校正）
            max_rotation: 最大旋转角度
        """
        self.angle_threshold = angle_threshold
        self.max_rotation = max_rotation
    
    def detect_skew_angle(self, image: np.ndarray) -> float:
        """
        检测倾斜角度
        
        Args:
            image: 输入图像
            
        Returns:
            倾斜角度（度），正数表示顺时针，负数表示逆时针
        """
        if image is None:
            return 0.0
        
        # 转换为灰度图
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        
        # 应用二值化
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        # 使用Hough变换检测直线
        lines = cv2.HoughLinesP(
            binary,
            rho=1,
            theta=np.pi / 180,
            threshold=100,
            minLineLength=100,
            maxLineGap=10
        )
        
        if lines is None:
            return 0.0
        
        # 计算所有直线的角度
        angles = []
        for line in lines:
            x1, y1, x2, y2 = line[0]
            angle = np.degrees(np.arctan2(y2 - y1, x2 - x1))
            angles.append(angle)
        
        if not angles:
            return 0.0
        
        # 过滤掉接近水平或垂直的线
        filtered_angles = []
        for angle in angles:
            # 只保留接近水平的线（±30度）
            if abs(angle) < 30 or abs(angle - 180) < 30 or abs(angle + 180) < 30:
                filtered_angles.append(angle)
        
        if not filtered_angles:
            filtered_angles = angles
        
        # 计算中位数角度（更稳健）
        median_angle = np.median(filtered_angles)
        
        # 调整角度到[-90, 90]范围
        if median_angle > 90:
            median_angle -= 180
        elif median_angle < -90:
            median_angle += 180
        
        return median_angle
    
    def detect_skew_angle_minarearect(self, image: np.ndarray) -> float:
        """
        使用最小外接矩形检测倾斜角度
        
        Args:
            image: 输入图像
            
        Returns:
            倾斜角度（度）
        """
        if image is None:
            return 0.0
        
        # 转换为灰度图
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        
        # 应用二值化
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        # 查找轮廓
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return 0.0
        
        # 找到最大的轮廓
        largest_contour = max(contours, key=cv2.contourArea)
        
        # 获取最小外接矩形
        rect = cv2.minAreaRect(largest_contour)
        
        # rect[2] 是旋转角度
        angle = rect[2]
        
        # 调整角度
        if angle < -45:
            angle = 90 + angle
        
        return angle
    
    def rotate_image(
        self,
        image: np.ndarray,
        angle: float,
        auto_correct: bool = True
    ) -> np.ndarray:
        """
        旋转图像纠正倾斜
        
        Args:
            image: 输入图像
            angle: 旋转角度
            auto_correct: 是否自动校正（True表示校正倾斜）
            
        Returns:
            旋转后的图像
        """
        if image is None:
            return None
        
        # 如果是自动校正，取反角度
        if auto_correct:
            angle = -angle
        
        # 检查角度是否在阈值内
        if abs(angle) < self.angle_threshold:
            return image
        
        # 限制最大旋转角度
        angle = max(-self.max_rotation, min(self.max_rotation, angle))
        
        # 获取图像中心
        h, w = image.shape[:2]
        center = (w // 2, h // 2)
        
        # 获取旋转矩阵
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        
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
            borderValue=(255, 255, 255)
        )
        
        return rotated
    
    def perspective_correct(
        self,
        image: np.ndarray,
        src_points: Optional[List[List[int]]] = None
    ) -> np.ndarray:
        """
        透视变换校正
        
        Args:
            image: 输入图像
            src_points: 源点坐标 [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
                       顺序：左上、右上、右下、左下
            
        Returns:
            校正后的图像
        """
        if image is None:
            return None
        
        h, w = image.shape[:2]
        
        if src_points is None:
            # 自动检测透视变换点
            src_points = self._detect_perspective_points(image)
        
        if src_points is None or len(src_points) != 4:
            return image
        
        # 转换为numpy数组
        src = np.array(src_points, dtype=np.float32)
        
        # 计算目标矩形的宽度和高度
        width_top = np.linalg.norm(src[1] - src[0])
        width_bottom = np.linalg.norm(src[2] - src[3])
        max_width = max(int(width_top), int(width_bottom))
        
        height_left = np.linalg.norm(src[3] - src[0])
        height_right = np.linalg.norm(src[2] - src[1])
        max_height = max(int(height_left), int(height_right))
        
        # 构建目标点
        dst = np.array([
            [0, 0],
            [max_width - 1, 0],
            [max_width - 1, max_height - 1],
            [0, max_height - 1]
        ], dtype=np.float32)
        
        # 计算透视变换矩阵
        M = cv2.getPerspectiveTransform(src, dst)
        
        # 应用透视变换
        warped = cv2.warpPerspective(image, M, (max_width, max_height))
        
        return warped
    
    def _detect_perspective_points(self, image: np.ndarray) -> Optional[List[List[int]]]:
        """
        自动检测透视变换点
        
        Args:
            image: 输入图像
            
        Returns:
            四个角点坐标
        """
        # 转换为灰度图
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        
        # 应用高斯模糊
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # 边缘检测
        edges = cv2.Canny(blurred, 50, 150)
        
        # 形态学操作
        kernel = np.ones((3, 3), np.uint8)
        edges = cv2.dilate(edges, kernel, iterations=2)
        edges = cv2.erode(edges, kernel, iterations=1)
        
        # 查找轮廓
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return None
        
        # 找到最大的轮廓
        largest_contour = max(contours, key=cv2.contourArea)
        
        # 近似多边形
        epsilon = 0.02 * cv2.arcLength(largest_contour, True)
        approx = cv2.approxPolyDP(largest_contour, epsilon, True)
        
        # 如果近似结果有4个点，直接返回
        if len(approx) == 4:
            return approx.reshape(-1, 2).tolist()
        
        # 否则使用最小外接矩形
        rect = cv2.minAreaRect(largest_contour)
        box = cv2.boxPoints(rect)
        box = np.intp(box)
        
        # 排序点
        ordered_points = self._order_points(box)
        
        return ordered_points.tolist()
    
    def _order_points(self, points: np.ndarray) -> np.ndarray:
        """
        排序四个点：左上、右上、右下、左下
        
        Args:
            points: 四个点的坐标
            
        Returns:
            排序后的点
        """
        rect = np.zeros((4, 2), dtype=np.float32)
        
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
    
    def auto_correct_skew(self, image: np.ndarray) -> Tuple[np.ndarray, float]:
        """
        自动校正倾斜
        
        Args:
            image: 输入图像
            
        Returns:
            Tuple[corrected_image, skew_angle]: 校正后的图像和检测到的倾斜角度
        """
        if image is None:
            return None, 0.0
        
        # 检测倾斜角度
        skew_angle = self.detect_skew_angle(image)
        
        # 校正倾斜
        corrected = self.rotate_image(image, skew_angle, auto_correct=True)
        
        return corrected, skew_angle