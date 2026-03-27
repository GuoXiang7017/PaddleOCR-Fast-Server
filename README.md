# 🚀 PaddleOCR Fast Server (v1.0)

**告别 20s 冷启动！毫秒级响应的本地 OCR 服务**

> 基于 FastAPI + PaddleOCR 构建的常驻内存服务。解决 PaddleOCR 首次加载慢、资源占用高的痛点，专为高并发、低延迟场景设计。

---

## 📊 核心性能对比

| 指标 | 传统模式 (官方) | **本项目 (优化后)** |
| :--- | :--- | :--- |
| **首次加载** | 20-35 秒 | **1-2 秒** 🚀 |
| **后续识别** | 500ms+ | **300-400ms** ⚡ |
| **内存占用** | 波动大 | **常驻 ~100MB** 💾 |
| **稳定性** | 需手动维护 | **自动健康检查** 🔒 |

---

## 🛠️ 快速开始

### 1. 环境准备

```bash
# 克隆项目
git clone https://github.com/GuoXiang7017/PaddleOCR-Fast-Server.git
cd PaddleOCR-Fast-Server

# 安装依赖
pip install -r requirements.txt
```

### 2. 启动服务

```bash
# 启动 (默认监听 127.0.0.1:8765)
python src/ocr-server.py
```

### 3. 发起请求

```bash
# 健康检查
curl http://127.0.0.1:8765/health

# OCR 识别 (文件路径)
curl -X POST "http://127.0.0.1:8765/ocr" \
  -H "Content-Type: application/json" \
  -d '{"image_path": "/path/to/image.jpg"}'

# OCR 识别 (Base64)
curl -X POST "http://127.0.0.1:8765/ocr" \
  -H "Content-Type: application/json" \
  -d '{"image_base64": "iVBORw0KGgoAAAANS..."}'
```

---

## 📝 API 文档

| 端点 | 方法 | 描述 |
|------|------|------|
| `/health` | GET | 健康检查，确认服务状态 |
| `/ocr` | POST | 执行 OCR 识别 (支持 path/base64) |
| `/switch-lang` | POST | 动态切换语言模型 |

---

## 📂 项目结构

```
PaddleOCR-Fast-Server/
├── src/
│   └── ocr-server.py      # 核心 FastAPI 服务
├── scripts/
│   ├── health-check.sh    # macOS 健康检查脚本
│   └── cleanup-inbound.sh # 图片清理脚本
├── config/
│   └── example.plist      # launchd 配置示例
├── requirements.txt       # Python 依赖
└── README.md              # 说明文档
```

---

## 🖥️ macOS 服务配置 (可选)

将配置复制到系统目录：

```bash
cp config/example.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/example.plist
```

---

## 🛡️ 许可证

本项目采用 MIT 许可证。

PaddleOCR 模型版权归百度所有。

---

## ⚠️ 注意事项

- 首次启动需要 1-2 秒加载模型
- 后续识别在 300-500ms 内完成
- 服务崩溃时 health-check.sh 会自动重启
- 建议配合 launchd 实现开机自启

---

**如果对你有帮助，欢迎 ⭐ Star！**
