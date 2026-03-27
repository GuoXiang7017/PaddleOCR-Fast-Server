#!/bin/bash
# PaddleOCR 健康检查脚本
# 自动监控服务状态，异常时自动重启

OCR_URL="http://127.0.0.1:8765/health"
MAX_FAILURES=3
FAILURES=0
LOG_FILE="~/.openclaw/workspace-demandanalyst/logs/health-check.log"

mkdir -p "$(dirname "$LOG_FILE")"

echo "[$(date '+%Y-%m-%d %H:%M:%S')] 健康检查脚本启动" >> "$LOG_FILE"

while true; do
    if curl -s -f "$OCR_URL" > /dev/null 2>&1; then
        if [ $((FAILURES % 10)) -eq 0 ]; then
            echo "[$(date '+%Y-%m-%d %H:%M:%S')] 服务正常" >> "$LOG_FILE"
        fi
        FAILURES=0
    else
        FAILURES=$((FAILURES + 1))
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] 服务异常 (失败 $FAILURES/$MAX_FAILURES)" >> "$LOG_FILE"
        
        if [ $FAILURES -ge $MAX_FAILURES ]; then
            echo "[$(date '+%Y-%m-%d %H:%M:%S')] 重启服务..." >> "$LOG_FILE"
            launchctl stop ai.openclaw-ocr-server 2>/dev/null
            sleep 3
            launchctl start ai.openclaw-ocr-server 2>/dev/null
            FAILURES=0
            echo "[$(date '+%Y-%m-%d %H:%M:%S')] 重启完成" >> "$LOG_FILE"
        fi
    fi
    sleep 30
done