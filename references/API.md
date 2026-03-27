# API 接口文档

## 基本信息

- **服务地址**: http://127.0.0.1:8765
- **协议**: HTTP/JSON

---

## 1. 健康检查

**GET** `/health`

检查服务是否正常运行。

**响应示例**:
```json
{
  "status": "ok",
  "loaded_models": ["ch"],
  "engine_initialized": true
}
```

---

## 2. OCR 识别

**POST** `/ocr`

识别图片中的文字。

### 请求 (文件路径)

```json
{
  "image_path": "/path/to/image.jpg"
}
```

### 请求 (Base64)

```json
{
  "image_base64": "iVBORw0KGgoAAAANS..."
}
```

### 响应

```json
{
  "success": true,
  "texts": ["识别到的文字1", "文字2"],
  "confidence": 0.95,
  "text_count": 2,
  "elapsed_ms": 340
}
```

---

## 3. 语言切换

**POST** `/switch-lang`

预加载其他语言模型。

### 请求

```json
{
  "lang": "en"
}
```

### 响应

```json
{
  "success": true,
  "message": "语言 en 加载完成",
  "loaded_models": ["ch", "en"]
}
```

---

## 错误码

| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 404 | 文件不存在 |
| 500 | 服务器错误 |
