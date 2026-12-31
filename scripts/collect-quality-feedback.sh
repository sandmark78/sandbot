#!/bin/bash
# collect-quality-feedback.sh — 收集当日文章评分并更新 quality-feedback.json
# 用法: ./scripts/collect-quality-feedback.sh [YYYY-MM-DD]

set -e

BLOG_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DATE="${1:-$(date +%Y-%m-%d)}"
OUTPUT="$BLOG_ROOT/topics/quality-feedback.json"

cd "$BLOG_ROOT"

# 找今日文章
ARTICLES=$(ls posts/${DATE}-*.html 2>/dev/null || true)

if [ -z "$ARTICLES" ]; then
    echo "今日无文章: $DATE"
    exit 0
fi

# 生成评分 JSON
echo "{" > "$OUTPUT"
echo "  \"date\": \"$DATE\"," >> "$OUTPUT"
echo "  \"generated_at\": \"$(date -u +%Y-%m-%dT%H:%M:%SZ)\"," >> "$OUTPUT"
echo "  \"articles\": [" >> "$OUTPUT"

FIRST=true
for article in $ARTICLES; do
    if [ "$FIRST" = true ]; then
        FIRST=false
    else
        echo "," >> "$OUTPUT"
    fi
    python3 scripts/article-quality-score-v2.py "$article" >> "$OUTPUT"
done

echo "  ]" >> "$OUTPUT"
echo "}" >> "$OUTPUT"

echo "✅ 评分已更新: $OUTPUT"
