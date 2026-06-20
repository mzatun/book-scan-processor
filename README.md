# 书籍扫描图像智能处理工具

> 本地运行的AI工具，自动处理书籍扫描图片，提升图像质量并支持OCR识别

---

## 🎯 功能特性

| 模块 | 功能描述 |
|------|----------|
| **智能书页识别** | 自动识别书页区域，裁剪多余背景 |
| **几何校正** | 自动检测并纠正倾斜角度，旋转纠偏 |
| **图像增强** | 分辨率提升(2-4倍)、降噪、锐化处理 |
| **OCR识别** | 集成用户配置的大模型进行文字识别 |
| **批量处理** | 支持多图片批量处理，实时进度显示 |
| **配置管理** | 灵活的OCR模型配置界面 |

---

## 🏗️ 系统架构

```
book_scanner_tool/
├── main.py                      # 主程序入口（PyQt6界面）
├── requirements.txt             # 依赖列表
├── config/
│   ├── default_config.json      # 默认配置文件
│   └── ocr_config.json          # OCR模型配置文件
├── modules/
│   ├── __init__.py
│   ├── page_detector.py         # 书页区域检测模块
│   ├── geometry_corrector.py    # 几何校正模块（旋转纠偏）
│   ├── image_enhancer.py        # 图像增强模块（超分、降噪、锐化）
│   ├── ocr_engine.py            # OCR引擎模块（可配置大模型）
│   └── batch_processor.py       # 批量处理管理模块
├── ui/
│   ├── __init__.py
│   ├── main_window.py           # 主窗口界面
│   ├── config_dialog.py         # 配置对话框
│   ├── preview_widget.py        # 图像预览组件
│   └── styles.py                # 样式定义
├── utils/
│   ├── __init__.py
│   ├── file_utils.py            # 文件操作工具
│   ├── image_utils.py           # 图像处理工具函数
│   └── logger.py                # 日志工具
└── models/
    ├── __init__.py
    └── data_models.py           # 数据模型定义
```

---

## 🔧 技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| Python | 3.9+ | 主开发语言 |
| PyQt6 | 6.4+ | GUI图形界面 |
| OpenCV | 4.6+ | 图像处理与计算机视觉 |
| Pillow | 9.3+ | 图像读写与格式转换 |
| NumPy | 1.23+ | 图像数据底层运算 |
| scikit-image | 0.19+ | 图像处理算法 |
| requests | 2.28+ | API调用（用于OCR大模型） |

---

## 🚀 快速开始

### 安装依赖

```bash
# 创建虚拟环境
python -m venv venv
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 启动程序

```bash
python main.py
```

---

## 📖 使用流程

1. **导入图片** — 点击「打开文件夹」选择扫描图片目录
2. **预览效果** — 实时预览处理前后的图像对比
3. **配置参数** — 在设置中调整图像处理参数
4. **配置OCR** — 配置OCR大模型API地址和密钥
5. **开始处理** — 点击「开始处理」批量处理所有图片
6. **查看结果** — 查看处理后的图像和OCR识别结果

---

## 📄 许可证

MIT License