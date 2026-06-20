# 数据模型定义

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Any
from enum import Enum


class OCRServiceType(Enum):
    """OCR服务类型枚举"""
    BAIDU = "baidu"
    TENCENT = "tencent"
    ALIYUN = "aliyun"
    CUSTOM = "custom"


class ProcessingStatus(Enum):
    """处理状态枚举"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class OCRConfig:
    """OCR配置数据模型"""
    service_type: OCRServiceType = OCRServiceType.BAIDU
    api_url: str = ""
    api_key: str = ""
    api_secret: str = ""
    extra_params: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "service_type": self.service_type.value,
            "api_url": self.api_url,
            "api_key": self.api_key,
            "api_secret": self.api_secret,
            "extra_params": self.extra_params
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'OCRConfig':
        """从字典创建"""
        return cls(
            service_type=OCRServiceType(data.get("service_type", "baidu")),
            api_url=data.get("api_url", ""),
            api_key=data.get("api_key", ""),
            api_secret=data.get("api_secret", ""),
            extra_params=data.get("extra_params", {})
        )


@dataclass
class ProcessingConfig:
    """处理参数配置数据模型"""
    # 书页检测参数
    detection_sensitivity: float = 0.7
    min_area: int = 1000
    low_threshold: int = 50
    high_threshold: int = 150
    
    # 几何校正参数
    angle_threshold: float = 0.5
    correction_method: str = "auto"
    max_rotation_angle: int = 45
    
    # 图像增强参数
    upscale_factor: int = 2
    denoise_enabled: bool = True
    denoise_method: str = "gaussian"
    denoise_strength: float = 0.5
    sharpen_enabled: bool = True
    sharpen_amount: float = 1.5
    sharpen_radius: float = 1.0
    contrast_enabled: bool = True
    contrast_method: str = "clahe"
    clip_limit: float = 2.0
    binarize_enabled: bool = False
    binarize_method: str = "otsu"
    
    # 输出参数
    output_format: str = "png"
    output_quality: int = 95
    naming_pattern: str = "{original_name}_processed"
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "page_detection": {
                "sensitivity": self.detection_sensitivity,
                "min_area": self.min_area,
                "edge_detection": {
                    "low_threshold": self.low_threshold,
                    "high_threshold": self.high_threshold
                }
            },
            "geometry_correction": {
                "angle_threshold": self.angle_threshold,
                "method": self.correction_method,
                "max_rotation_angle": self.max_rotation_angle
            },
            "image_enhancement": {
                "upscale_factor": self.upscale_factor,
                "denoise": {
                    "enabled": self.denoise_enabled,
                    "method": self.denoise_method,
                    "strength": self.denoise_strength
                },
                "sharpen": {
                    "enabled": self.sharpen_enabled,
                    "amount": self.sharpen_amount,
                    "radius": self.sharpen_radius
                },
                "contrast": {
                    "enabled": self.contrast_enabled,
                    "method": self.contrast_method,
                    "clip_limit": self.clip_limit
                },
                "binarize": {
                    "enabled": self.binarize_enabled,
                    "method": self.binarize_method
                }
            },
            "output": {
                "format": self.output_format,
                "quality": self.output_quality,
                "naming_pattern": self.naming_pattern
            }
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'ProcessingConfig':
        """从字典创建"""
        config = cls()
        
        # 书页检测参数
        page_detection = data.get("page_detection", {})
        config.detection_sensitivity = page_detection.get("sensitivity", 0.7)
        config.min_area = page_detection.get("min_area", 1000)
        edge_detection = page_detection.get("edge_detection", {})
        config.low_threshold = edge_detection.get("low_threshold", 50)
        config.high_threshold = edge_detection.get("high_threshold", 150)
        
        # 几何校正参数
        geometry_correction = data.get("geometry_correction", {})
        config.angle_threshold = geometry_correction.get("angle_threshold", 0.5)
        config.correction_method = geometry_correction.get("method", "auto")
        config.max_rotation_angle = geometry_correction.get("max_rotation_angle", 45)
        
        # 图像增强参数
        image_enhancement = data.get("image_enhancement", {})
        config.upscale_factor = image_enhancement.get("upscale_factor", 2)
        denoise = image_enhancement.get("denoise", {})
        config.denoise_enabled = denoise.get("enabled", True)
        config.denoise_method = denoise.get("method", "gaussian")
        config.denoise_strength = denoise.get("strength", 0.5)
        sharpen = image_enhancement.get("sharpen", {})
        config.sharpen_enabled = sharpen.get("enabled", True)
        config.sharpen_amount = sharpen.get("amount", 1.5)
        config.sharpen_radius = sharpen.get("radius", 1.0)
        contrast = image_enhancement.get("contrast", {})
        config.contrast_enabled = contrast.get("enabled", True)
        config.contrast_method = contrast.get("method", "clahe")
        config.clip_limit = contrast.get("clip_limit", 2.0)
        binarize = image_enhancement.get("binarize", {})
        config.binarize_enabled = binarize.get("enabled", False)
        config.binarize_method = binarize.get("method", "otsu")
        
        # 输出参数
        output = data.get("output", {})
        config.output_format = output.get("format", "png")
        config.output_quality = output.get("quality", 95)
        config.naming_pattern = output.get("naming_pattern", "{original_name}_processed")
        
        return config


@dataclass
class ProcessingResult:
    """处理结果数据模型"""
    image_path: str = ""
    success: bool = False
    original_size: Tuple[int, int] = (0, 0)
    processed_size: Tuple[int, int] = (0, 0)
    skew_angle: float = 0.0
    ocr_result: Optional[Dict] = None
    processing_time: float = 0.0
    error_message: Optional[str] = None
    status: ProcessingStatus = ProcessingStatus.PENDING
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "image_path": self.image_path,
            "success": self.success,
            "original_size": self.original_size,
            "processed_size": self.processed_size,
            "skew_angle": self.skew_angle,
            "ocr_result": self.ocr_result,
            "processing_time": self.processing_time,
            "error_message": self.error_message,
            "status": self.status.value
        }


@dataclass
class BatchResult:
    """批量处理结果数据模型"""
    total_count: int = 0
    completed_count: int = 0
    failed_count: int = 0
    skipped_count: int = 0
    results: List[ProcessingResult] = field(default_factory=list)
    total_processing_time: float = 0.0
    average_processing_time: float = 0.0
    
    @property
    def success_rate(self) -> float:
        """计算成功率"""
        if self.total_count == 0:
            return 0.0
        return (self.completed_count / self.total_count) * 100
    
    def add_result(self, result: ProcessingResult) -> None:
        """添加处理结果"""
        self.results.append(result)
        if result.success:
            self.completed_count += 1
        else:
            self.failed_count += 1
        
        # 更新统计信息
        self.total_count = len(self.results)
        if self.total_count > 0:
            self.total_processing_time = sum(r.processing_time for r in self.results)
            self.average_processing_time = self.total_processing_time / self.total_count
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "total_count": self.total_count,
            "completed_count": self.completed_count,
            "failed_count": self.failed_count,
            "skipped_count": self.skipped_count,
            "results": [r.to_dict() for r in self.results],
            "total_processing_time": self.total_processing_time,
            "average_processing_time": self.average_processing_time,
            "success_rate": self.success_rate
        }