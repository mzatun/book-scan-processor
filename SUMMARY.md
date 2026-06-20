# 书籍扫描图像智能处理工具 - 开发方案总结

## 项目概述

本项目开发了一个本地运行的AI工具，用于自动处理书籍扫描图片。该工具基于Python + PyQt6开发，具备完整的图像处理和OCR识别功能。

## 核心功能

### 1. 书页区域识别与裁剪
- 自动检测图像中的书页区域
- 裁剪多余背景（桌面、阴影等）
- 支持手动调整检测区域

### 2. 几何校正
- 自动检测倾斜角度（Hough变换、最小外接矩形）
- 旋转纠偏（支持任意角度）
- 透视变换校正

### 3. 图像增强
- 分辨率提升（2-4倍超分辨率）
- 降噪处理（高斯滤波、双边滤波、非局部均值）
- 锐化处理（USM锐化）
- 对比度增强（CLAHE、直方图均衡化）
- 二值化处理

### 4. OCR识别
- 集成用户配置的大模型API
- 支持多种OCR服务（百度、腾讯、阿里云、自定义API）
- 提供配置界面

### 5. 批量处理
- 支持文件夹批量导入
- 实时进度显示
- 处理日志记录

## 技术架构

### 分层架构
```
表现层 (PyQt6 UI)
    ↓
业务逻辑层 (Modules)
    ↓
数据访问层 (Utils)
    ↓
外部服务 (OCR API)
```

### 模块划分
- **表现层**: MainWindow, ConfigDialog, PreviewWidget
- **业务逻辑层**: PageDetector, GeometryCorrector, ImageEnhancer, OCREngine, BatchProcessor
- **数据访问层**: FileUtils, ImageUtils, Logger

## 项目结构

```
book_scanner_tool/
├── main.py                      # 主程序入口
├── requirements.txt             # 依赖列表
├── README.md                    # 项目说明
├── DESIGN.md                    # 详细设计文档
├── 启动工具.bat                  # 启动脚本
├── config/
│   ├── default_config.json      # 默认配置
│   └── ocr_config.json          # OCR配置
├── models/
│   └── data_models.py           # 数据模型
├── modules/
│   ├── page_detector.py         # 书页检测
│   ├── geometry_corrector.py    # 几何校正
│   ├── image_enhancer.py        # 图像增强
│   ├── ocr_engine.py            # OCR引擎
│   └── batch_processor.py       # 批量处理
├── ui/
│   ├── main_window.py           # 主窗口
│   ├── config_dialog.py         # 配置对话框
│   └── preview_widget.py        # 预览组件
└── utils/
    ├── file_utils.py            # 文件工具
    ├── image_utils.py           # 图像工具
    └── logger.py                # 日志工具
```

## 技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| Python | 3.9+ | 主开发语言 |
| PyQt6 | 6.4+ | GUI图形界面 |
| OpenCV | 4.6+ | 图像处理 |
| Pillow | 9.3+ | 图像读写 |
| NumPy | 1.23+ | 数值计算 |
| requests | 2.28+ | API调用 |

## 配置界面

### OCR配置界面
- OCR服务选择（百度、腾讯、阿里云、自定义）
- API地址配置
- API密钥配置
- 高级参数设置
- 连接测试功能

### 处理参数配置界面
- 书页检测参数（灵敏度、最小面积）
- 几何校正参数（角度阈值、校正方法）
- 图像增强参数（放大倍数、降噪、锐化、对比度）
- 输出设置（格式、质量）

## 使用方法

### 1. 安装依赖
```bash
# 创建虚拟环境
python -m venv venv
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 启动程序
```bash
python main.py
```

### 3. 操作流程
1. 选择包含扫描图片的文件夹
2. 配置处理参数
3. 配置OCR（如需要）
4. 点击"开始处理"
5. 查看处理结果

## 开发计划

### 第一阶段（1周）
- 基础框架搭建
- UI界面开发

### 第二阶段（2周）
- 核心算法实现
- 书页检测、几何校正

### 第三阶段（2周）
- 图像增强功能
- OCR集成

### 第四阶段（1周）
- 批量处理
- 配置界面

### 第五阶段（1周）
- 测试优化
- 文档编写

## 测试策略

### 单元测试
- 测试各模块独立功能
- 覆盖核心算法逻辑

### 集成测试
- 测试模块间协作
- 测试完整处理流程

### 性能测试
- 测试大批量处理性能
- 测试内存使用情况

## 部署方案

### 环境要求
- Python 3.9+
- Windows 10+ / macOS 10.14+ / Linux
- 内存: 4GB+ (推荐8GB)

### 安装方式
1. 源码安装
2. 打包分发（PyInstaller）
3. 安装包（NSIS）

## 总结

本项目提供了一个完整的书籍扫描图像智能处理解决方案，具备以下特点：

1. **功能全面**: 覆盖书页检测、几何校正、图像增强、OCR识别等全流程
2. **架构清晰**: 分层架构设计，模块化开发，易于维护和扩展
3. **配置灵活**: 用户可自定义处理参数和OCR模型
4. **界面友好**: PyQt6开发的图形界面，操作直观
5. **可扩展性强**: 支持添加新的OCR服务和图像处理算法

该工具可以广泛应用于图书馆数字化、学术研究、个人收藏等场景，帮助用户高效处理书籍扫描图像。