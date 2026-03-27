#!/bin/bash
# 清理 inbound 目录中 15 天前的图片
# 每天执行一次

INBOUND_DIR="~/.openclaw/media/inbound"
DAYS=15
LOG_FILE="~/.openclaw/workspace-demandanalyst/logs/cleanup.log"

echo "[$(date '+%Y-%m-%d %H:%M:%S')] 开始清理 $DAYS 天前的 inbound 图片..." >> "$LOG_FILE"

# 计算 15 天前的时间戳
CUTOFF_DATE=$(date -v-${DAYS}d '+%Y-%m-%d')

# 统计要删除的文件数量
COUNT=$(find "$INBOUND_DIR" -type f -mtime +${DAYS}d 2>/dev/null | wc -l)

if [ "$COUNT" -gt 0 ]; then
    # 删除 15 天前的文件
    find "$INBOUND_DIR" -type f -mtime +${DAYS}d -delete 2>/dev/null
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] 已清理 $COUNT 个文件" >> "$LOG_FILE"
else
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] 无需清理" >> "$LOG_FILE"
fi