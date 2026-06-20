#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模块导入测试
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """测试模块导入"""
    print("测试模块导入...")
    
    try:
        from models.data_models import OCRConfig, ProcessingConfig, ProcessingResult
        print("[OK] models.data_models")
    except Exception as e:
        print(f"[ERROR] models.data_models: {e}")
    
    try:
        from utils.file_utils import FileUtils
        print("[OK] utils.file_utils")
    except Exception as e:
        print(f"[ERROR] utils.file_utils: {e}")
    
    try:
        from utils.image_utils import ImageUtils
        print("[OK] utils.image_utils")
    except Exception as e:
        print(f"[ERROR] utils.image_utils: {e}")
    
    try:
        from utils.logger import Logger
        print("[OK] utils.logger")
    except Exception as e:
        print(f"[ERROR] utils.logger: {e}")
    
    try:
        from modules.page_detector import PageDetector
        print("[OK] modules.page_detector")
    except Exception as e:
        print(f"[ERROR] modules.page_detector: {e}")
    
    try:
        from modules.geometry_corrector import GeometryCorrector
        print("[OK] modules.geometry_corrector")
    except Exception as e:
        print(f"[ERROR] modules.geometry_corrector: {e}")
    
    try:
        from modules.image_enhancer import ImageEnhancer
        print("[OK] modules.image_enhancer")
    except Exception as e:
        print(f"[ERROR] modules.image_enhancer: {e}")
    
    try:
        from modules.ocr_engine import OCREngine
        print("[OK] modules.ocr_engine")
    except Exception as e:
        print(f"[ERROR] modules.ocr_engine: {e}")
    
    try:
        from modules.batch_processor import BatchProcessor
        print("[OK] modules.batch_processor")
    except Exception as e:
        print(f"[ERROR] modules.batch_processor: {e}")
    
    try:
        from ui.main_window import MainWindow
        print("[OK] ui.main_window")
    except Exception as e:
        print(f"[ERROR] ui.main_window: {e}")
    
    try:
        from ui.config_dialog import ConfigDialog
        print("[OK] ui.config_dialog")
    except Exception as e:
        print(f"[ERROR] ui.config_dialog: {e}")
    
    try:
        from ui.preview_widget import PreviewWidget
        print("[OK] ui.preview_widget")
    except Exception as e:
        print(f"[ERROR] ui.preview_widget: {e}")
    
    print("\n测试完成！")

if __name__ == "__main__":
    test_imports()