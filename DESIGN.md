# 书籍扫描图像智能处理工具 - 软件设计文档

## 1. 项目概述

### 1.1 项目背景
本项目旨在开发一个本地运行的AI工具，用于自动处理书籍扫描图片。该工具能够自动识别书页区域，裁剪多余背景，纠正倾斜角度，提升图像分辨率，进行降噪锐化处理，并集成可配置的OCR大模型进行文字识别。

### 1.2 目标用户
- 图书馆数字化工作人员
- 学术研究人员
- 个人书籍收藏者
- 出版社编辑人员

### 1.3 核心价值
- **自动化处理**：减少人工干预，提高处理效率
- **高质量输出**：提升扫描图像质量，便于后续阅读和存档
- **灵活配置**：用户可自定义OCR模型，适应不同需求
- **批量处理**：支持大量图片的批量处理

---

## 2. 需求分析

### 2.1 功能需求

#### 2.1.1 书页区域识别与裁剪
- **FR-001**: 自动检测图像中的书页区域
- **FR-002**: 裁剪书页周围的多余背景（包括桌面、阴影等）
- **FR-003**: 支持多种书籍类型（平装、精装、杂志等）
- **FR-004**: 提供手动调整检测区域的功能

#### 2.1.2 几何校正
- **FR-005**: 自动检测书页倾斜角度
- **FR-006**: 旋转图像纠正倾斜（支持任意角度）
- **FR-007**: 支持透视变换校正（处理弯曲页面）
- **FR-008**: 提供手动校正功能

#### 2.1.3 图像增强
- **FR-009**: 分辨率提升（2-4倍放大）
- **FR-010**: 降噪处理（去除扫描噪点）
- **FR-011**: 锐化处理（增强文字清晰度）
- **FR-012**: 对比度增强（提高文字可读性）
- **FR-013**: 二值化处理（黑白文档优化）

#### 2.1.4 OCR识别
- **FR-014**: 集成用户配置的OCR大模型API
- **FR-015**: 支持多种OCR服务（百度OCR、腾讯OCR、自定义API等）
- **FR-016**: 提供OCR配置界面（API地址、密钥、参数等）
- **FR-017**: 支持OCR结果导出（TXT、JSON格式）

#### 2.1.5 批量处理
- **FR-018**: 支持文件夹批量导入
- **FR-019**: 支持多格式图片（JPG、PNG、BMP、TIFF）
- **FR-020**: 实时显示处理进度
- **FR-021**: 支持处理中断和恢复

### 2.2 非功能需求

#### 2.2.1 性能需求
- **NFR-001**: 单张图片处理时间不超过3秒（不含OCR）
- **NFR-002**: 支持同时处理至少100张图片
- **NFR-003**: 内存占用不超过2GB

#### 2.2.2 可用性需求
- **NFR-004**: 界面直观易用，学习成本低
- **NFR-005**: 提供详细的帮助文档
- **NFR-006**: 支持多语言界面（中英文）

#### 2.2.3 可靠性需求
- **NFR-007**: 处理失败时自动重试3次
- **NFR-008**: 支持处理日志记录
- **NFR-009**: 异常情况给出明确错误提示

---

## 3. 系统架构设计

### 3.1 架构风格
采用**分层架构**设计，分为表现层、业务逻辑层、数据访问层。

```
┌─────────────────────────────────────┐
│           表现层 (PyQt6 UI)          │
├─────────────────────────────────────┤
│         业务逻辑层 (Modules)         │
├─────────────────────────────────────┤
│         数据访问层 (Utils)           │
├─────────────────────────────────────┤
│         外部服务 (OCR API)           │
└─────────────────────────────────────┘
```

### 3.2 模块划分

#### 3.2.1 表现层 (UI)
- **MainWindow**: 主窗口，包含菜单栏、工具栏、状态栏
- **ConfigDialog**: 配置对话框，用于OCR模型和处理参数配置
- **PreviewWidget**: 图像预览组件，显示处理前后对比

#### 3.2.2 业务逻辑层 (Modules)
- **PageDetector**: 书页区域检测模块
- **GeometryCorrector**: 几何校正模块
- **ImageEnhancer**: 图像增强模块
- **OCREngine**: OCR引擎模块
- **BatchProcessor**: 批量处理管理模块

#### 3.2.3 数据访问层 (Utils)
- **FileUtils**: 文件操作工具
- **ImageUtils**: 图像处理工具函数
- **Logger**: 日志工具

### 3.3 数据流设计

```
输入图片 → 书页检测 → 几何校正 → 图像增强 → OCR识别 → 输出结果
    ↓           ↓          ↓          ↓          ↓         ↓
  预览显示   区域裁剪   旋转纠偏   超分降噪   文字识别   保存文件
```

---

## 4. 模块详细设计

### 4.1 书页区域检测模块 (PageDetector)

#### 功能描述
自动检测图像中的书页区域，区分书页和背景。

#### 算法选择
1. **边缘检测**: 使用Canny边缘检测找到书页边界
2. **轮廓检测**: 使用OpenCV轮廓检测找到最大矩形区域
3. **颜色分割**: 基于颜色差异分离书页和背景
4. **形态学操作**: 使用膨胀腐蚀优化检测结果

#### 核心接口
```python
class PageDetector:
    def detect_page_region(self, image: np.ndarray) -> Tuple[np.ndarray, List[int]]:
        """
        检测书页区域
        
        Args:
            image: 输入图像 (BGR格式)
            
        Returns:
            Tuple[cropped_image, bbox]: 裁剪后的图像和边界框 [x, y, w, h]
        """
        pass
    
    def adjust_detection(self, image: np.ndarray, bbox: List[int]) -> np.ndarray:
        """
        手动调整检测区域
        
        Args:
            image: 原始图像
            bbox: 调整后的边界框
            
        Returns:
            裁剪后的图像
        """
        pass
```

### 4.2 几何校正模块 (GeometryCorrector)

#### 功能描述
检测并纠正书页的倾斜角度，进行旋转校正。

#### 算法选择
1. **Hough变换**: 使用霍夫变换检测直线，计算倾斜角度
2. **最小外接矩形**: 使用最小外接矩形拟合书页边缘
3. **透视变换**: 处理透视变形的页面

#### 核心接口
```python
class GeometryCorrector:
    def detect_skew_angle(self, image: np.ndarray) -> float:
        """
        检测倾斜角度
        
        Args:
            image: 输入图像
            
        Returns:
            倾斜角度（度）
        """
        pass
    
    def rotate_image(self, image: np.ndarray, angle: float) -> np.ndarray:
        """
        旋转图像纠正倾斜
        
        Args:
            image: 输入图像
            angle: 旋转角度
            
        Returns:
            旋转后的图像
        """
        pass
    
    def perspective_correct(self, image: np.ndarray, 
                           src_points: List[List[int]]) -> np.ndarray:
        """
        透视变换校正
        
        Args:
            image: 输入图像
            src_points: 源点坐标
            
        Returns:
            校正后的图像
        """
        pass
```

### 4.3 图像增强模块 (ImageEnhancer)

#### 功能描述
提升图像分辨率，进行降噪、锐化等增强处理。

#### 算法选择
1. **超分辨率**: 使用双三次插值或深度学习超分模型
2. **降噪**: 使用高斯滤波、双边滤波、非局部均值去噪
3. **锐化**: 使用USM锐化、拉普拉斯算子
4. **对比度增强**: 使用CLAHE自适应直方图均衡化

#### 核心接口
```python
class ImageEnhancer:
    def upscale(self, image: np.ndarray, scale: int = 2) -> np.ndarray:
        """
        提升分辨率
        
        Args:
            image: 输入图像
            scale: 放大倍数 (2-4)
            
        Returns:
            放大后的图像
        """
        pass
    
    def denoise(self, image: np.ndarray, method: str = 'gaussian') -> np.ndarray:
        """
        降噪处理
        
        Args:
            image: 输入图像
            method: 降噪方法 ('gaussian', 'bilateral', 'nlm')
            
        Returns:
            降噪后的图像
        """
        pass
    
    def sharpen(self, image: np.ndarray, amount: float = 1.5) -> np.ndarray:
        """
        锐化处理
        
        Args:
            image: 输入图像
            amount: 锐化强度
            
        Returns:
            锐化后的图像
        """
        pass
    
    def enhance_contrast(self, image: np.ndarray) -> np.ndarray:
        """
        对比度增强
        
        Args:
            image: 输入图像
            
        Returns:
            增强后的图像
        """
        pass
    
    def binarize(self, image: np.ndarray) -> np.ndarray:
        """
        二值化处理
        
        Args:
            image: 输入图像
            
        Returns:
            二值化图像
        """
        pass
```

### 4.4 OCR引擎模块 (OCREngine)

#### 功能描述
集成用户配置的OCR大模型API，进行文字识别。

#### 支持的OCR服务
1. **百度OCR**: 通用文字识别、高精度版
2. **腾讯OCR**: 通用印刷体识别
3. **阿里云OCR**: 文字识别
4. **自定义API**: 用户自定义OCR服务接口

#### 核心接口
```python
class OCREngine:
    def __init__(self, config: Dict):
        """
        初始化OCR引擎
        
        Args:
            config: OCR配置信息
        """
        pass
    
    def recognize(self, image: np.ndarray) -> Dict:
        """
        识别图像中的文字
        
        Args:
            image: 输入图像
            
        Returns:
            Dict: 识别结果，包含文字内容、位置、置信度等
        """
        pass
    
    def batch_recognize(self, images: List[np.ndarray]) -> List[Dict]:
        """
        批量识别
        
        Args:
            images: 图像列表
            
        Returns:
            识别结果列表
        """
        pass
    
    def update_config(self, config: Dict) -> bool:
        """
        更新配置
        
        Args:
            config: 新的配置信息
            
        Returns:
            是否更新成功
        """
        pass
```

### 4.5 批量处理模块 (BatchProcessor)

#### 功能描述
管理批量处理流程，提供进度跟踪和错误处理。

#### 核心接口
```python
class BatchProcessor:
    def __init__(self, config: Dict):
        """
        初始化批量处理器
        
        Args:
            config: 处理配置
        """
        pass
    
    def process_folder(self, folder_path: str) -> Dict:
        """
        处理文件夹中的所有图片
        
        Args:
            folder_path: 文件夹路径
            
        Returns:
            Dict: 处理结果统计
        """
        pass
    
    def process_single(self, image_path: str) -> Dict:
        """
        处理单张图片
        
        Args:
            image_path: 图片路径
            
        Returns:
            Dict: 处理结果
        """
        pass
    
    def cancel_processing(self) -> None:
        """
        取消当前处理
        """
        pass
    
    def get_progress(self) -> Tuple[int, int]:
        """
        获取处理进度
        
        Returns:
            Tuple[completed, total]: 已完成数和总数
        """
        pass
```

---

## 5. 配置界面设计

### 5.1 OCR模型配置界面

#### 配置项
1. **OCR服务选择**: 下拉框选择OCR服务类型
2. **API地址**: 文本框输入API端点
3. **API密钥**: 密码框输入密钥
4. **API密钥ID**: 文本框输入密钥ID（部分服务需要）
5. **请求参数**: JSON编辑器配置额外参数
6. **测试连接**: 按钮测试API连通性

#### 界面布局
```
┌─────────────────────────────────────────┐
│              OCR配置                    │
├─────────────────────────────────────────┤
│ OCR服务:  [百度OCR ▼]                   │
│ API地址:  [https://aip.baidubce.com]    │
│ API密钥:  [••••••••••••••••]            │
│ 密钥ID:   [API Key]                     │
│                                         │
│ 高级参数:                               │
│ {                                       │
│   "language": "CHN_ENG",               │
│   "detect_direction": true              │
│ }                                       │
│                                         │
│ [测试连接]  [保存配置]  [取消]          │
└─────────────────────────────────────────┘
```

### 5.2 图像处理参数配置界面

#### 配置项
1. **书页检测**: 灵敏度、最小面积、边缘检测参数
2. **几何校正**: 角度阈值、校正方法
3. **图像增强**: 放大倍数、降噪强度、锐化强度
4. **输出设置**: 输出格式、质量、文件命名规则

#### 界面布局
```
┌─────────────────────────────────────────┐
│              处理参数配置                │
├─────────────────────────────────────────┤
│ 书页检测:                               │
│   灵敏度: [────●────] 70%              │
│   最小面积: [1000] 像素                 │
│                                         │
│ 几何校正:                               │
│   角度阈值: [0.5] 度                    │
│   校正方法: [自动 ▼]                    │
│                                         │
│ 图像增强:                               │
│   放大倍数: [2x ▼]                      │
│   降噪强度: [────●────] 50%            │
│   锐化强度: [────●────] 60%            │
│                                         │
│ 输出设置:                               │
│   输出格式: [PNG ▼]                     │
│   质量: [95] %                          │
│                                         │
│ [恢复默认]  [保存配置]  [取消]          │
└─────────────────────────────────────────┘
```

---

## 6. 数据模型设计

### 6.1 配置数据模型

```python
@dataclass
class OCRConfig:
    """OCR配置"""
    service_type: str  # 服务类型
    api_url: str       # API地址
    api_key: str       # API密钥
    api_secret: str    # API密钥ID
    extra_params: Dict  # 额外参数
    
@dataclass
class ProcessingConfig:
    """处理参数配置"""
    # 书页检测参数
    detection_sensitivity: float  # 灵敏度
    min_area: int                 # 最小面积
    
    # 几何校正参数
    angle_threshold: float        # 角度阈值
    correction_method: str        # 校正方法
    
    # 图像增强参数
    upscale_factor: int           # 放大倍数
    denoise_strength: float       # 降噪强度
    sharpen_amount: float         # 锐化强度
    
    # 输出参数
    output_format: str            # 输出格式
    output_quality: int           # 输出质量
```

### 6.2 处理结果数据模型

```python
@dataclass
class ProcessingResult:
    """处理结果"""
    image_path: str           # 图片路径
    success: bool             # 是否成功
    original_size: Tuple[int, int]  # 原始尺寸
    processed_size: Tuple[int, int]  # 处理后尺寸
    skew_angle: float         # 检测到的倾斜角度
    ocr_result: Optional[Dict]  # OCR识别结果
    processing_time: float    # 处理时间
    error_message: Optional[str]  # 错误信息
```

---

## 7. 错误处理设计

### 7.1 错误类型
1. **文件错误**: 文件不存在、格式不支持、权限不足
2. **处理错误**: 检测失败、校正失败、增强失败
3. **OCR错误**: API调用失败、认证失败、服务不可用
4. **系统错误**: 内存不足、磁盘空间不足

### 7.2 错误处理策略
1. **自动重试**: 对于临时性错误，自动重试3次
2. **降级处理**: 当某一步骤失败时，跳过该步骤继续处理
3. **错误记录**: 记录详细错误日志，便于排查
4. **用户提示**: 给出清晰的错误提示和解决建议

---

## 8. 测试策略

### 8.1 单元测试
- 测试各模块的独立功能
- 使用pytest框架
- 覆盖核心算法逻辑

### 8.2 集成测试
- 测试模块间的协作
- 测试完整处理流程
- 测试异常处理机制

### 8.3 性能测试
- 测试大批量处理性能
- 测试内存使用情况
- 测试响应时间

### 8.4 测试数据
- 准备多种类型的扫描图片
- 包含不同倾斜角度、不同背景的样本
- 包含OCR识别的标准答案

---

## 9. 部署方案

### 9.1 环境要求
- Python 3.9+
- Windows 10+ / macOS 10.14+ / Linux
- 内存: 4GB+ (推荐8GB)
- 磁盘空间: 1GB+

### 9.2 安装方式
1. **源码安装**: 下载源码，安装依赖
2. **打包分发**: 使用PyInstaller打包为可执行文件
3. **安装包**: 制作Windows安装程序

### 9.3 更新机制
- 支持在线检查更新
- 支持增量更新
- 保留用户配置

---

## 10. 项目计划

### 10.1 开发阶段
1. **第一阶段 (1周)**: 基础框架搭建，UI界面开发
2. **第二阶段 (2周)**: 核心算法实现，书页检测、几何校正
3. **第三阶段 (2周)**: 图像增强功能，OCR集成
4. **第四阶段 (1周)**: 批量处理，配置界面
5. **第五阶段 (1周)**: 测试优化，文档编写

### 10.2 里程碑
- **M1**: 完成基础UI框架
- **M2**: 完成图像处理核心功能
- **M3**: 完成OCR集成和配置界面
- **M4**: 完成批量处理和测试
- **M5**: 发布v1.0版本