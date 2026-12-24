#!/bin/bash
# 自主探索循环 - 发现脚本
# 由 cron 调度任务调用，执行巡检并生成发现报告
# 输出: tmp/discovery-report.json

set -e

BLOG_DIR="/home/node/.openclaw/workspace/sandbot-blog"
REPORT="$BLOG_DIR/tmp/discovery-report.json"
TIMESTAMP=$(date -u '+%Y-%m-%dT%H:%M:%SZ')

cd "$BLOG_DIR"

# 确保目录存在
mkdir -p tmp/patrol-evidence tmp/incidents

# 运行主巡检脚本
bash scripts/patrol.sh 2>&1 || true

# 收集发现
ISSUES=0
FINDINGS="[]"

# 检查1: patrol.sh 是否存在
if [ ! -f scripts/patrol.sh ]; then
    ISSUES=$((ISSUES + 1))
fi

# 检查2: articles.json 与 posts/ 一致性
ARTICLE_COUNT=$(python3 -c "import json; print(len(json.load(open('articles.json'))))" 2>/dev/null || echo 0)
POST_COUNT=$(find posts/ -maxdepth 1 -name '*.html' 2>/dev/null | wc -l)
DIFF=$((POST_COUNT - ARTICLE_COUNT))
if [ "$DIFF" -gt 2 ] || [ "$DIFF" -lt -2 ]; then
    ISSUES=$((ISSUES + 1))
fi

# 检查3: feed.xml 质量
EMPTY_DESC=$(grep -c '<description></description>' feed.xml 2>/dev/null) || EMPTY_DESC=0
if [ "$EMPTY_DESC" -gt 0 ]; then
    ISSUES=$((ISSUES + 1))
fi

# 检查4: 磁盘使用率
USAGE=$(df . | tail -1 | awk '{print $5}' | tr -d '%')
if [ "$USAGE" -gt 85 ]; then
    ISSUES=$((ISSUES + 1))
fi

# 检查5: Git 未提交
UNCOMMITTED=$(git status --short 2>/dev/null | wc -l)

# 生成报告
cat > "$REPORT" << EOF
{
  "timestamp": "$TIMESTAMP",
  "issues_found": $ISSUES,
  "checks": {
    "patrol_script": $([ -f scripts/patrol.sh ] && echo '"ok"' || echo '"missing"'),
    "articles_consistency": {"articles_json": $ARTICLE_COUNT, "posts_html": $POST_COUNT, "diff": $DIFF},
    "feed_empty_descriptions": $EMPTY_DESC,
    "disk_usage_percent": $USAGE,
    "git_uncommitted": $UNCOMMITTED
  },
  "severity": $([ "$ISSUES" -eq 0 ] && echo '"none"' || ([ "$ISSUES" -le 1 ] && echo '"low"' || echo '"medium"'))
}
EOF

echo "发现报告已生成: $REPORT"
cat "$REPORT"
