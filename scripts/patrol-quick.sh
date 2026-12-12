#!/bin/bash
# 快速巡检脚本 - sandbot-blog
# 检查: index.html存在性、磁盘空间、git状态

set -e

BLOG_DIR="/home/node/.openclaw/workspace/sandbot-blog"
LOG="$BLOG_DIR/tmp/patrol.log"
ISSUES=0

cd "$BLOG_DIR"

# 1. index.html 检查
if [ -f index.html ]; then
    SIZE=$(stat -c%s index.html 2>/dev/null || echo 0)
    if [ "$SIZE" -lt 1000 ]; then
        echo "⚠️ index.html 异常小 ($SIZE bytes)"
        ISSUES=1
    fi
else
    echo "❌ index.html 不存在"
    ISSUES=1
fi

# 2. 磁盘空间检查
USAGE=$(df . | tail -1 | awk '{print $5}' | tr -d '%')
AVAIL=$(df -h . | tail -1 | awk '{print $4}')
if [ "$USAGE" -gt 90 ]; then
    echo "⚠️ 磁盘使用率过高: ${USAGE}% (可用: ${AVAIL})"
    ISSUES=1
fi

# 3. Git 状态
if [ -d .git ]; then
    git status --short > /dev/null 2>&1 || {
        echo "⚠️ Git 仓库异常"
        ISSUES=1
    }
fi

# 输出结果
if [ "$ISSUES" -eq 0 ]; then
    echo "快速巡检完成 - 无异常"
    echo "  - index.html: 正常 (${SIZE} bytes)"
    echo "  - 磁盘: ${USAGE}% (${AVAIL}可用)"
    echo "  - Git: 正常"
    exit 0
else
    echo "巡检发现异常，请检查日志"
    exit 1
fi
