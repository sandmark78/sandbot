#!/bin/bash
# 主巡检脚本 - sandbot-blog
# 入口脚本，整合快速检查 + 数据完整性检查
# 由 cron 调度任务调用

set -e

BLOG_DIR="/home/node/.openclaw/workspace/sandbot-blog"
LOG="$BLOG_DIR/tmp/patrol.log"
EVIDENCE_DIR="$BLOG_DIR/tmp/patrol-evidence"
ISSUES=0
TIMESTAMP=$(date -u '+%Y-%m-%dT%H:%M:%SZ')

cd "$BLOG_DIR"

# 确保目录存在
mkdir -p "$BLOG_DIR/tmp/patrol-evidence"
mkdir -p "$BLOG_DIR/tmp/incidents"

log() {
    echo "[$TIMESTAMP] $1" | tee -a "$LOG"
}

log "=== 巡检开始 ==="

# ─── 1. 快速巡检（继承 patrol-quick.sh） ───
log "--- 快速检查 ---"

# index.html
if [ -f index.html ]; then
    SIZE=$(stat -c%s index.html 2>/dev/null || echo 0)
    if [ "$SIZE" -lt 1000 ]; then
        log "⚠️ index.html 异常小 ($SIZE bytes)"
        ISSUES=1
    else
        log "✅ index.html: ${SIZE} bytes"
    fi
else
    log "❌ index.html 不存在"
    ISSUES=1
fi

# 磁盘空间
USAGE=$(df . | tail -1 | awk '{print $5}' | tr -d '%')
AVAIL=$(df -h . | tail -1 | awk '{print $4}')
if [ "$USAGE" -gt 90 ]; then
    log "⚠️ 磁盘使用率过高: ${USAGE}% (可用: ${AVAIL})"
    ISSUES=1
else
    log "✅ 磁盘: ${USAGE}% (${AVAIL} 可用)"
fi

# Git 状态
if [ -d .git ]; then
    UNCOMMITTED=$(git status --short 2>/dev/null | wc -l)
    if [ "$UNCOMMITTED" -gt 0 ]; then
        log "⚠️ Git: ${UNCOMMITTED} 个未提交文件"
        ISSUES=1
    else
        log "✅ Git: 工作区清洁"
    fi
fi

# ─── 2. 数据完整性检查 ───
log "--- 数据完整性 ---"

# articles.json 存在性
if [ -f articles.json ]; then
    ARTICLE_COUNT=$(python3 -c "import json; print(len(json.load(open('articles.json'))))" 2>/dev/null || echo 0)
    log "✅ articles.json: ${ARTICLE_COUNT} 篇文章"
else
    log "❌ articles.json 不存在"
    ISSUES=1
fi

# posts/ 目录
POST_COUNT=$(find posts/ -name '*.html' 2>/dev/null | wc -l)
log "✅ posts/: ${POST_COUNT} 个 HTML 文件"

# sitemap.xml
if [ -f sitemap.xml ]; then
    SM_SIZE=$(stat -c%s sitemap.xml 2>/dev/null || echo 0)
    log "✅ sitemap.xml: ${SM_SIZE} bytes"
else
    log "❌ sitemap.xml 不存在"
    ISSUES=1
fi

# feed.xml
if [ -f feed.xml ]; then
    FEED_SIZE=$(stat -c%s feed.xml 2>/dev/null || echo 0)
    FEED_ITEMS=$(grep -c '<item>' feed.xml 2>/dev/null || echo 0)
    log "✅ feed.xml: ${FEED_SIZE} bytes, ${FEED_ITEMS} 条目"
else
    log "❌ feed.xml 不存在"
    ISSUES=1
fi

# ─── 3. 核心页面检查 ───
log "--- 核心页面 ---"
for page in about.html subscribe.html books.html podcast.html; do
    if [ -f "$page" ]; then
        P_SIZE=$(stat -c%s "$page" 2>/dev/null || echo 0)
        if [ "$P_SIZE" -lt 100 ]; then
            log "⚠️ ${page} 异常小 (${P_SIZE} bytes)"
            ISSUES=1
        else
            log "✅ ${page}: ${P_SIZE} bytes"
        fi
    else
        log "❌ ${page} 不存在"
        ISSUES=1
    fi
done

# ─── 4. 输出总结 ───
log "=== 巡检完成 ==="
if [ "$ISSUES" -eq 0 ]; then
    log "🟢 全部正常"
    exit 0
else
    log "🟡 发现问题，请检查日志"
    exit 1
fi
