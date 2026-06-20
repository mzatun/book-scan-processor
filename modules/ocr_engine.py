# OCR引擎模块

import cv2
import numpy as np
import requests
import base64
import json
from typing import Dict, List, Optional, Any
from enum import Enum


class OCRServiceType(Enum):
    """OCR服务类型"""
    BAIDU = "baidu"
    TENCENT = "tencent"
    ALIYUN = "aliyun"
    CUSTOM = "custom"


class OCREngine:
    """OCR引擎模块"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化OCR引擎
        
        Args:
            config: OCR配置信息
        """
        self.config = config
        self.service_type = OCRServiceType(config.get('service_type', 'baidu'))
        self.api_url = config.get('api_url', '')
        self.api_key = config.get('api_key', '')
        self.api_secret = config.get('api_secret', '')
        self.extra_params = config.get('extra_params', {})
        self.access_token = None
    
    def update_config(self, config: Dict[str, Any]) -> bool:
        """
        更新配置
        
        Args:
            config: 新的配置信息
            
        Returns:
            是否更新成功
        """
        try:
            self.config = config
            self.service_type = OCRServiceType(config.get('service_type', 'baidu'))
            self.api_url = config.get('api_url', '')
            self.api_key = config.get('api_key', '')
            self.api_secret = config.get('api_secret', '')
            self.extra_params = config.get('extra_params', {})
            self.access_token = None  # 重置access_token
            return True
        except Exception:
            return False
    
    def test_connection(self) -> bool:
        """
        测试API连接
        
        Returns:
            是否连接成功
        """
        try:
            if self.service_type == OCRServiceType.BAIDU:
                return self._test_baidu_connection()
            elif self.service_type == OCRServiceType.TENCENT:
                return self._test_tencent_connection()
            elif self.service_type == OCRServiceType.ALIYUN:
                return self._test_aliyun_connection()
            elif self.service_type == OCRServiceType.CUSTOM:
                return self._test_custom_connection()
            return False
        except Exception:
            return False
    
    def recognize(self, image: np.ndarray) -> Dict[str, Any]:
        """
        识别图像中的文字
        
        Args:
            image: 输入图像
            
        Returns:
            识别结果
        """
        if image is None:
            return {'success': False, 'error': '输入图像为空'}
        
        try:
            # 图像预处理
            processed_image = self._preprocess_image(image)
            
            # 编码为base64
            image_base64 = self._encode_image(processed_image)
            
            # 调用OCR API
            if self.service_type == OCRServiceType.BAIDU:
                return self._recognize_baidu(image_base64)
            elif self.service_type == OCRServiceType.TENCENT:
                return self._recognize_tencent(image_base64)
            elif self.service_type == OCRServiceType.ALIYUN:
                return self._recognize_aliyun(image_base64)
            elif self.service_type == OCRServiceType.CUSTOM:
                return self._recognize_custom(image_base64)
            else:
                return {'success': False, 'error': f'不支持的OCR服务类型: {self.service_type}'}
        
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def batch_recognize(self, images: List[np.ndarray]) -> List[Dict[str, Any]]:
        """
        批量识别
        
        Args:
            images: 图像列表
            
        Returns:
            识别结果列表
        """
        results = []
        for image in images:
            result = self.recognize(image)
            results.append(result)
        return results
    
    def _preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        图像预处理
        
        Args:
            image: 输入图像
            
        Returns:
            预处理后的图像
        """
        # 如果图像太大，进行缩放
        max_size = 4096
        h, w = image.shape[:2]
        
        if max(h, w) > max_size:
            scale = max_size / max(h, w)
            new_w = int(w * scale)
            new_h = int(h * scale)
            image = cv2.resize(image, (new_w, new_h))
        
        return image
    
    def _encode_image(self, image: np.ndarray) -> str:
        """
        编码图像为base64
        
        Args:
            image: 输入图像
            
        Returns:
            base64编码字符串
        """
        _, buffer = cv2.imencode('.jpg', image, [cv2.IMWRITE_JPEG_QUALITY, 95])
        return base64.b64encode(buffer).decode('utf-8')
    
    # 百度OCR相关方法
    def _get_baidu_access_token(self) -> Optional[str]:
        """
        获取百度OCR access_token
        
        Returns:
            access_token
        """
        if self.access_token:
            return self.access_token
        
        token_url = "https://aip.baidubce.com/oauth/2.0/token"
        params = {
            'grant_type': 'client_credentials',
            'client_id': self.api_key,
            'client_secret': self.api_secret
        }
        
        response = requests.post(token_url, params=params, timeout=10)
        if response.status_code == 200:
            result = response.json()
            self.access_token = result.get('access_token')
            return self.access_token
        
        return None
    
    def _test_baidu_connection(self) -> bool:
        """测试百度OCR连接"""
        token = self._get_baidu_access_token()
        return token is not None
    
    def _recognize_baidu(self, image_base64: str) -> Dict[str, Any]:
        """
        百度OCR识别
        
        Args:
            image_base64: base64编码的图像
            
        Returns:
            识别结果
        """
        token = self._get_baidu_access_token()
        if not token:
            return {'success': False, 'error': '获取百度OCR access_token失败'}
        
        url = f"https://aip.baidubce.com/rest/2.0/ocr/v1/accurate_basic?access_token={token}"
        
        params = {
            'image': image_base64,
            'language_type': self.extra_params.get('language', 'CHN_ENG'),
            'detect_direction': self.extra_params.get('detect_direction', 'true'),
            'paragraph': self.extra_params.get('paragraph', 'false'),
            'probability': self.extra_params.get('probability', 'false')
        }
        
        headers = {'Content-Type': 'application/x-www-form-urlencoded'}
        
        response = requests.post(url, data=params, headers=headers, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            if 'words_result' in result:
                return {
                    'success': True,
                    'text': '\n'.join([item['words'] for item in result['words_result']]),
                    'details': result['words_result'],
                    'words_count': result.get('words_result_num', 0)
                }
            else:
                return {'success': False, 'error': result.get('error_msg', '识别失败')}
        else:
            return {'success': False, 'error': f'API请求失败: {response.status_code}'}
    
    # 腾讯OCR相关方法
    def _test_tencent_connection(self) -> bool:
        """测试腾讯OCR连接"""
        # 简单测试API可达性
        try:
            response = requests.options(self.api_url, timeout=5)
            return True
        except Exception:
            return False
    
    def _recognize_tencent(self, image_base64: str) -> Dict[str, Any]:
        """
        腾讯OCR识别
        
        Args:
            image_base64: base64编码的图像
            
        Returns:
            识别结果
        """
        # 腾讯OCR需要使用签名认证，这里简化处理
        # 实际使用时需要实现完整的签名算法
        return {
            'success': False,
            'error': '腾讯OCR需要配置SecretId和SecretKey，并实现签名算法'
        }
    
    # 阿里云OCR相关方法
    def _test_aliyun_connection(self) -> bool:
        """测试阿里云OCR连接"""
        try:
            response = requests.options(self.api_url, timeout=5)
            return True
        except Exception:
            return False
    
    def _recognize_aliyun(self, image_base64: str) -> Dict[str, Any]:
        """
        阿里云OCR识别
        
        Args:
            image_base64: base64编码的图像
            
        Returns:
            识别结果
        """
        return {
            'success': False,
            'error': '阿里云OCR需要配置AccessKeyId和AccessKeySecret'
        }
    
    # 自定义OCR相关方法
    def _test_custom_connection(self) -> bool:
        """测试自定义OCR连接"""
        try:
            response = requests.options(self.api_url, timeout=5)
            return True
        except Exception:
            return False
    
    def _recognize_custom(self, image_base64: str) -> Dict[str, Any]:
        """
        自定义OCR识别
        
        Args:
            image_base64: base64编码的图像
            
        Returns:
            识别结果
        """
        try:
            headers = {'Content-Type': 'application/json'}
            data = {
                'image': image_base64,
                **self.extra_params
            }
            
            # 添加API密钥
            if self.api_key:
                headers['Authorization'] = f'Bearer {self.api_key}'
            
            response = requests.post(
                self.api_url,
                json=data,
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                # 假设返回格式为 {'text': '...', 'details': [...]}
                return {
                    'success': True,
                    'text': result.get('text', ''),
                    'details': result.get('details', []),
                    'raw_response': result
                }
            else:
                return {'success': False, 'error': f'API请求失败: {response.status_code}'}
        
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def create_default_config() -> Dict[str, Any]:
        """创建默认配置"""
        return {
            'service_type': 'baidu',
            'api_url': 'https://aip.baidubce.com/rpc/2.0/ocr/v1/accurate_basic',
            'api_key': '',
            'api_secret': '',
            'extra_params': {
                'language': 'CHN_ENG',
                'detect_direction': 'true',
                'paragraph': 'false',
                'probability': 'false'
            }
        }