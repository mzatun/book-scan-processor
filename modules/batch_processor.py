# 批量处理模块

import os
import time
import threading
from typing import Dict, List, Optional, Callable, Any
from pathlib import Path

from modules.page_detector import PageDetector
from modules.geometry_corrector import GeometryCorrector
from modules.image_enhancer import ImageEnhancer
from modules.ocr_engine import OCREngine
from utils.file_utils import FileUtils
from utils.logger import Logger


class BatchProcessor:
    """批量处理管理模块"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化批量处理器
        
        Args:
            config: 处理配置
        """
        self.config = config
        self.logger = Logger.get_logger("BatchProcessor")
        
        # 初始化各个处理模块
        processing_config = config.get('processing', {})
        
        page_detection = processing_config.get('page_detection', {})
        self.page_detector = PageDetector(
            sensitivity=page_detection.get('sensitivity', 0.7),
            min_area=page_detection.get('min_area', 1000)
        )
        
        geometry_correction = processing_config.get('geometry_correction', {})
        self.geometry_corrector = GeometryCorrector(
            angle_threshold=geometry_correction.get('angle_threshold', 0.5),
            max_rotation=geometry_correction.get('max_rotation_angle', 45)
        )
        
        image_enhancement = processing_config.get('image_enhancement', {})
        denoise = image_enhancement.get('denoise', {})
        sharpen = image_enhancement.get('sharpen', {})
        contrast = image_enhancement.get('contrast', {})
        binarize = image_enhancement.get('binarize', {})
        
        self.image_enhancer = ImageEnhancer(
            upscale_factor=image_enhancement.get('upscale_factor', 2),
            denoise_enabled=denoise.get('enabled', True),
            denoise_method=denoise.get('method', 'gaussian'),
            denoise_strength=denoise.get('strength', 0.5),
            sharpen_enabled=sharpen.get('enabled', True),
            sharpen_amount=sharpen.get('amount', 1.5),
            sharpen_radius=sharpen.get('radius', 1.0),
            contrast_enabled=contrast.get('enabled', True),
            contrast_method=contrast.get('method', 'clahe'),
            clip_limit=contrast.get('clip_limit', 2.0),
            binarize_enabled=binarize.get('enabled', False),
            binarize_method=binarize.get('method', 'otsu')
        )
        
        ocr_config = config.get('ocr', {})
        self.ocr_engine = OCREngine(ocr_config)
        
        # 批量处理配置
        batch_config = config.get('batch', {})
        self.max_concurrent = batch_config.get('max_concurrent', 4)
        self.retry_count = batch_config.get('retry_count', 3)
        self.retry_delay = batch_config.get('retry_delay', 1.0)
        self.skip_on_error = batch_config.get('skip_on_error', True)
        
        # 处理状态
        self._is_processing = False
        self._should_cancel = False
        self._completed_count = 0
        self._failed_count = 0
        self._total_count = 0
        self._current_file = None
        self._results = []
        
        # 回调函数
        self._progress_callback = None
        self._file_complete_callback = None
        self._error_callback = None
    
    def set_callbacks(
        self,
        progress_callback: Optional[Callable[[int, int, str], None]] = None,
        file_complete_callback: Optional[Callable[[str, bool], None]] = None,
        error_callback: Optional[Callable[[str, str], None]] = None
    ) -> None:
        """
        设置回调函数
        
        Args:
            progress_callback: 进度回调函数 (completed, total, current_file)
            file_complete_callback: 文件完成回调函数 (file_path, success)
            error_callback: 错误回调函数 (file_path, error_message)
        """
        self._progress_callback = progress_callback
        self._file_complete_callback = file_complete_callback
        self._error_callback = error_callback
    
    def process_folder(self, folder_path: str) -> Dict[str, Any]:
        """
        处理文件夹中的所有图片
        
        Args:
            folder_path: 文件夹路径
            
        Returns:
            处理结果统计
        """
        if self._is_processing:
            return {'success': False, 'error': '已有处理任务正在进行'}
        
        self._is_processing = True
        self._should_cancel = False
        self._completed_count = 0
        self._failed_count = 0
        self._results = []
        
        start_time = time.time()
        
        try:
            # 获取所有图片文件
            image_files = FileUtils.list_images_in_directory(folder_path)
            self._total_count = len(image_files)
            
            if self._total_count == 0:
                return {'success': False, 'error': '未找到图片文件'}
            
            self.logger.info(f"开始处理文件夹: {folder_path}，共 {self._total_count} 张图片")
            
            # 获取输出配置
            output_config = self.config.get('processing', {}).get('output', {})
            output_format = output_config.get('format', 'png')
            output_quality = output_config.get('quality', 95)
            naming_pattern = output_config.get('naming_pattern', '{original_name}_processed')
            
            # 处理每张图片
            for image_path in image_files:
                if self._should_cancel:
                    self.logger.info("用户取消处理")
                    break
                
                self._current_file = image_path
                result = self._process_single_image(
                    image_path,
                    output_format,
                    output_quality,
                    naming_pattern
                )
                
                self._results.append(result)
                
                # 调用完成回调
                if self._file_complete_callback:
                    self._file_complete_callback(image_path, result['success'])
            
            # 计算处理时间
            total_time = time.time() - start_time
            
            # 生成处理报告
            report = self._generate_report(total_time)
            
            self.logger.info(f"处理完成: 成功 {self._completed_count} 张，失败 {self._failed_count} 张，总耗时 {total_time:.2f} 秒")
            
            return report
        
        except Exception as e:
            self.logger.exception(f"处理文件夹失败: {str(e)}")
            return {'success': False, 'error': str(e)}
        
        finally:
            self._is_processing = False
            self._current_file = None
    
    def process_single(self, image_path: str, output_path: Optional[str] = None) -> Dict[str, Any]:
        """
        处理单张图片
        
        Args:
            image_path: 图片路径
            output_path: 输出路径（可选）
            
        Returns:
            处理结果
        """
        start_time = time.time()
        
        # 获取输出配置
        output_config = self.config.get('processing', {}).get('output', {})
        output_format = output_config.get('format', 'png')
        output_quality = output_config.get('quality', 95)
        naming_pattern = output_config.get('naming_pattern', '{original_name}_processed')
        
        # 如果未指定输出路径，生成默认路径
        if output_path is None:
            output_path = FileUtils.create_output_filename(
                image_path,
                naming_pattern,
                output_format
            )
        
        result = self._process_single_image(
            image_path,
            output_format,
            output_quality,
            naming_pattern,
            output_path
        )
        
        result['processing_time'] = time.time() - start_time
        
        return result
    
    def _process_single_image(
        self,
        image_path: str,
        output_format: str,
        output_quality: int,
        naming_pattern: str,
        output_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        处理单张图片（内部方法）
        
        Args:
            image_path: 图片路径
            output_format: 输出格式
            output_quality: 输出质量
            naming_pattern: 命名模式
            output_path: 输出路径（可选）
            
        Returns:
            处理结果
        """
        result = {
            'image_path': image_path,
            'success': False,
            'error': None,
            'processing_time': 0,
            'ocr_result': None
        }
        
        start_time = time.time()
        
        try:
            # 读取图像
            image = FileUtils.load_image(image_path) if hasattr(FileUtils, 'load_image') else None
            if image is None:
                import cv2
                image = cv2.imread(image_path)
            
            if image is None:
                result['error'] = '无法读取图像文件'
                return result
            
            self.logger.debug(f"处理图片: {image_path}")
            
            # 1. 书页检测与裁剪
            cropped_image, bbox = self.page_detector.detect_page_region(image)
            if cropped_image is None:
                # 如果检测失败，使用原图
                cropped_image = image
                self.logger.warning(f"书页检测失败，使用原图: {image_path}")
            
            # 2. 几何校正
            corrected_image, skew_angle = self.geometry_corrector.auto_correct_skew(cropped_image)
            if corrected_image is None:
                corrected_image = cropped_image
                skew_angle = 0.0
            
            result['skew_angle'] = skew_angle
            
            # 3. 图像增强
            enhanced_image = self.image_enhancer.enhance(corrected_image)
            
            # 4. OCR识别（如果配置了）
            ocr_config = self.config.get('ocr', {})
            if ocr_config.get('api_key') or ocr_config.get('api_secret'):
                # 对增强后的图像进行OCR识别
                ocr_result = self.ocr_engine.recognize(enhanced_image)
                result['ocr_result'] = ocr_result
            
            # 5. 保存结果
            if output_path is None:
                output_path = FileUtils.create_output_filename(
                    image_path,
                    naming_pattern,
                    output_format
                )
            
            # 确保输出目录存在
            output_dir = os.path.dirname(output_path)
            if output_dir:
                FileUtils.ensure_directory_exists(output_dir)
            
            # 保存图像
            import cv2
            success = cv2.imwrite(output_path, enhanced_image)
            
            if success:
                result['success'] = True
                result['output_path'] = output_path
                self._completed_count += 1
                self.logger.debug(f"图片处理成功: {image_path} -> {output_path}")
            else:
                result['error'] = '保存图像失败'
                self._failed_count += 1
            
            # 调用进度回调
            if self._progress_callback:
                self._progress_callback(self._completed_count + self._failed_count, self._total_count, image_path)
            
            return result
        
        except Exception as e:
            result['error'] = str(e)
            self._failed_count += 1
            self.logger.exception(f"处理图片失败: {image_path}")
            
            if self._error_callback:
                self._error_callback(image_path, str(e))
            
            return result
        
        finally:
            result['processing_time'] = time.time() - start_time
    
    def _generate_report(self, total_time: float) -> Dict[str, Any]:
        """
        生成处理报告
        
        Args:
            total_time: 总处理时间
            
        Returns:
            处理报告
        """
        return {
            'success': True,
            'total_count': self._total_count,
            'completed_count': self._completed_count,
            'failed_count': self._failed_count,
            'skipped_count': self._total_count - self._completed_count - self._failed_count,
            'total_time': total_time,
            'average_time': total_time / self._total_count if self._total_count > 0 else 0,
            'success_rate': (self._completed_count / self._total_count * 100) if self._total_count > 0 else 0,
            'results': self._results
        }
    
    def cancel_processing(self) -> None:
        """取消当前处理"""
        self._should_cancel = True
        self.logger.info("用户请求取消处理")
    
    def get_progress(self) -> tuple:
        """
        获取处理进度
        
        Returns:
            Tuple[completed, total]: 已完成数和总数
        """
        return self._completed_count + self._failed_count, self._total_count
    
    def is_processing(self) -> bool:
        """检查是否正在处理"""
        return self._is_processing
    
    def get_current_file(self) -> Optional[str]:
        """获取当前正在处理的文件"""
        return self._current_file