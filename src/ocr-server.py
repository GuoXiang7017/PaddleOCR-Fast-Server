#!/usr/bin/env python3
"""
PaddleOCR 常驻服务 - FastAPI 实现
监听 127.0.0.1:8765
启动时加载中英双语模型，后续请求复用
"""

import os
import sys
import time
import signal
import threading
import uuid
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from paddleocr import PaddleOCR
import numpy as np

# 全局 OCR 引擎（懒加载）
_ocr_engine = None
_loaded_langs = set()
_lock = threading.Lock()


def get_ocr_engine(lang: str = "ch"):
    """获取或初始化 OCR 引擎（线程安全）"""
    global _ocr_engine, _loaded_langs
    
    with _lock:
        if _ocr_engine is None:
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 初始化 PaddleOCR (lang={lang})...")
            start = time.time()
            
            # 使用 PP-OCRv5_server 模型
            _ocr_engine = PaddleOCR(
                lang=lang,
            )
            
            elapsed = time.time() - start
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] PaddleOCR 初始化完成，耗时 {elapsed:.2f}s")
            _loaded_langs.add(lang)
        
        return _ocr_engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理 - 启动时预热"""
    # 启动时加载默认语言模型（中文）
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] OCR 服务启动，预加载模型...")
    get_ocr_engine("ch")
    
    # 同时预加载英文模型（如果需要）
    # 为了支持中英双语，可以设置 lang='ch' 并启用 multi-language 支持
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 服务就绪，等待请求...")
    
    yield
    
    # 关闭时清理
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] OCR 服务关闭")


app = FastAPI(
    title="PaddleOCR Server",
    version="1.0.0",
    lifespan=lifespan
)


from typing import Optional

class OCRRequest(BaseModel):
    """OCR 请求模型 - 支持路径或 Base64"""
    image_path: Optional[str] = None
    image_base64: Optional[str] = None
    lang: str = "ch"

    def validate_source(self):
        """验证输入来源"""
        if self.image_path and self.image_base64:
            raise ValueError("只能指定 image_path 或 image_base64，不能同时")
        if not self.image_path and not self.image_base64:
            raise ValueError("必须指定 image_path 或 image_base64")


class SwitchLangRequest(BaseModel):
    """语言切换请求"""
    lang: str


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "ok",
        "loaded_models": list(_loaded_langs),
        "engine_initialized": _ocr_engine is not None
    }


import uuid

@app.post("/ocr")
async def recognize_text(request: OCRRequest):
    """OCR 识别 - 支持文件路径或 Base64"""
    # 验证输入
    request.validate_source()
    
    temp_path = None
    
    # 处理图片来源
    if request.image_base64:
        # Base64 解码
        import base64
        import io
        from PIL import Image
        from PIL import ImageFile
        
        # 允许加载截断的图片
        ImageFile.LOAD_TRUNCATED_IMAGES = True
        
        img_data = base64.b64decode(request.image_base64)
        image = Image.open(io.BytesIO(img_data))
        
        # 转换为 RGB（兼容 CMYK、RGBA 等模式）
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # 生成唯一临时文件
        temp_path = f"/tmp/ocr_{uuid.uuid4().hex}.png"
        image.save(temp_path)
        image_path = temp_path
    else:
        image_path = request.image_path
        # 验证文件存在
        if not os.path.exists(image_path):
            raise HTTPException(status_code=404, detail=f"图片文件不存在: {image_path}")
    
    try:
        start_time = time.time()
        
        # 确保 OCR 引擎已初始化
        ocr = get_ocr_engine(request.lang)
        
        # 执行识别
        result = ocr.ocr(image_path)
        
        elapsed = time.time() - start_time
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 识别完成，耗时 {elapsed*1000:.0f}ms")
        
        # 解析结果
        texts = []
        confidences = []
        
        if result and len(result) > 0:
            # 新版 PaddleOCR 返回格式
            ocr_data = result[0]
            if 'rec_texts' in ocr_data:
                texts = ocr_data.get('rec_texts', [])
                confidences = ocr_data.get('rec_scores', [])
            elif result[0]:  # 兼容旧版格式
                for line in result[0]:
                    if line:
                        text = line[1][0]
                        confidence = line[1][1]
                        texts.append(text)
                        confidences.append(confidence)
        
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
        
        return {
            "success": True,
            "texts": texts,
            "confidence": round(avg_confidence, 2),
            "text_count": len(texts),
            "elapsed_ms": round(elapsed * 1000, 0)
        }
        
    except Exception as e:
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] OCR 识别失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        # 清理临时文件
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except Exception:
                pass


@app.post("/switch-lang")
async def switch_language(request: SwitchLangRequest):
    """切换语言模型（预加载）"""
    lang = request.lang
    
    if lang in _loaded_langs:
        return {"success": True, "message": f"语言 {lang} 已加载"}
    
    # 预加载新语言
    get_ocr_engine(lang)
    
    return {
        "success": True,
        "message": f"语言 {lang} 加载完成",
        "loaded_models": list(_loaded_langs)
    }


if __name__ == "__main__":
    import uvicorn
    
    # 信号处理：优雅退出
    def signal_handler(sig, frame):
        print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] 收到退出信号，正在关闭...")
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # 启动服务
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 启动 OCR 服务在 127.0.0.1:8765...")
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8765,
        log_level="info"
    )