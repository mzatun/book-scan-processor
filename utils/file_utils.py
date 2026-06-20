# 文件操作工具类

import os
import shutil
from pathlib import Path
from typing import List, Optional, Tuple
from datetime import datetime


class FileUtils:
    """文件操作工具类"""
    
    # 支持的图片格式
    SUPPORTED_IMAGE_FORMATS = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.webp'}
    
    @staticmethod
    def get_file_extension(file_path: str) -> str:
        """获取文件扩展名（小写）"""
        return Path(file_path).suffix.lower()
    
    @staticmethod
    def is_supported_image(file_path: str) -> bool:
        """检查是否为支持的图片格式"""
        return FileUtils.get_file_extension(file_path) in FileUtils.SUPPORTED_IMAGE_FORMATS
    
    @staticmethod
    def get_filename_without_extension(file_path: str) -> str:
        """获取不带扩展名的文件名"""
        return Path(file_path).stem
    
    @staticmethod
    def get_filename_with_extension(file_path: str) -> str:
        """获取带扩展名的文件名"""
        return Path(file_path).name
    
    @staticmethod
    def get_parent_directory(file_path: str) -> str:
        """获取父目录路径"""
        return str(Path(file_path).parent)
    
    @staticmethod
    def list_images_in_directory(directory: str, recursive: bool = False) -> List[str]:
        """
        列出目录中的所有图片文件
        
        Args:
            directory: 目录路径
            recursive: 是否递归搜索子目录
            
        Returns:
            图片文件路径列表
        """
        directory = Path(directory)
        if not directory.exists():
            return []
        
        image_files = []
        
        if recursive:
            for ext in FileUtils.SUPPORTED_IMAGE_FORMATS:
                image_files.extend(directory.rglob(f"*{ext}"))
                image_files.extend(directory.rglob(f"*{ext.upper()}"))
        else:
            for ext in FileUtils.SUPPORTED_IMAGE_FORMATS:
                image_files.extend(directory.glob(f"*{ext}"))
                image_files.extend(directory.glob(f"*{ext.upper()}"))
        
        # 去重并排序
        image_files = sorted(set(str(f) for f in image_files))
        return image_files
    
    @staticmethod
    def create_output_filename(
        original_path: str,
        pattern: str = "{original_name}_processed",
        output_format: str = "png"
    ) -> str:
        """
        创建输出文件名
        
        Args:
            original_path: 原始文件路径
            pattern: 命名模式
            output_format: 输出格式
            
        Returns:
            输出文件名
        """
        original_name = FileUtils.get_filename_without_extension(original_path)
        parent_dir = FileUtils.get_parent_directory(original_path)
        
        # 应用命名模式
        new_name = pattern.format(original_name=original_name)
        
        # 添加时间戳（可选）
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        new_name = new_name.replace("{timestamp}", timestamp)
        
        # 添加扩展名
        output_path = os.path.join(parent_dir, f"{new_name}.{output_format}")
        
        # 处理文件名冲突
        counter = 1
        while os.path.exists(output_path):
            output_path = os.path.join(parent_dir, f"{new_name}_{counter}.{output_format}")
            counter += 1
        
        return output_path
    
    @staticmethod
    def ensure_directory_exists(directory: str) -> bool:
        """
        确保目录存在，不存在则创建
        
        Args:
            directory: 目录路径
            
        Returns:
            是否成功创建或已存在
        """
        try:
            Path(directory).mkdir(parents=True, exist_ok=True)
            return True
        except Exception:
            return False
    
    @staticmethod
    def get_file_size(file_path: str) -> int:
        """获取文件大小（字节）"""
        try:
            return os.path.getsize(file_path)
        except OSError:
            return 0
    
    @staticmethod
    def format_file_size(size_bytes: int) -> str:
        """格式化文件大小显示"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.2f} TB"
    
    @staticmethod
    def copy_file(src: str, dst: str, overwrite: bool = False) -> bool:
        """
        复制文件
        
        Args:
            src: 源文件路径
            dst: 目标文件路径
            overwrite: 是否覆盖已存在的文件
            
        Returns:
            是否复制成功
        """
        try:
            if not overwrite and os.path.exists(dst):
                return False
            
            # 确保目标目录存在
            dst_dir = os.path.dirname(dst)
            if dst_dir:
                FileUtils.ensure_directory_exists(dst_dir)
            
            shutil.copy2(src, dst)
            return True
        except Exception:
            return False
    
    @staticmethod
    def move_file(src: str, dst: str, overwrite: bool = False) -> bool:
        """
        移动文件
        
        Args:
            src: 源文件路径
            dst: 目标文件路径
            overwrite: 是否覆盖已存在的文件
            
        Returns:
            是否移动成功
        """
        try:
            if not overwrite and os.path.exists(dst):
                return False
            
            # 确保目标目录存在
            dst_dir = os.path.dirname(dst)
            if dst_dir:
                FileUtils.ensure_directory_exists(dst_dir)
            
            shutil.move(src, dst)
            return True
        except Exception:
            return False
    
    @staticmethod
    def delete_file(file_path: str) -> bool:
        """删除文件"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except Exception:
            return False
    
    @staticmethod
    def get_relative_path(file_path: str, base_path: str) -> str:
        """获取相对路径"""
        try:
            return os.path.relpath(file_path, base_path)
        except ValueError:
            return file_path