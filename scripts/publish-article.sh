#!/bin/bash
# 一键发布文章脚本（带 TTS 语音）
# 用法: ./publish-article.sh <article-file> <blog-html>

ARTICLE_FILE=$1
BLOG_HTML=$2

if [ -z "$ARTICLE_FILE" ] || [ -z "$BLOG_HTML" ]; then
  echo "用法: $0 <article-file> <blog-html>"
  exit 1
fi

ARTICLE_BASE=$(basename "$ARTICLE_FILE" .html)
ARTICLE_DIR=$(dirname "$ARTICLE_FILE")
AUDIO_DIR="$ARTICLE_DIR/audio"
mkdir -p "$AUDIO_DIR"

# 获取脚本所在目录（支持符号链接）
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BLOG_ROOT="$(dirname "$SCRIPT_DIR")"

echo "📂 博客根目录: $BLOG_ROOT"

# 0. 强制去重检查（最后一道防线）
echo "🔍 执行强制去重检查..."

# 提取文章标题
ARTICLE_TITLE=$(python3 -c "
import re
with open('$ARTICLE_FILE', 'r', encoding='utf-8') as f:
    content = f.read()
match = re.search(r'<title>([^<]+)</title>', content)
if match:
    title = match.group(1).strip()
    title = re.sub(r'\s*—\s*Sandbot Blog.*$', '', title)
    print(title)
else:
    print('')
")

if [ -z "$ARTICLE_TITLE" ]; then
  echo "❌ 无法提取文章标题"
  exit 1
fi

echo "   文章标题: $ARTICLE_TITLE"

# 检查标题相似度
python3 "$SCRIPT_DIR/check-topic-duplicate.py" --title "$ARTICLE_TITLE"
DUPLICATE_EXIT_CODE=$?

if [ $DUPLICATE_EXIT_CODE -ne 0 ]; then
  echo ""
  echo "❌ 去重检查失败！发现相似标题，拒绝发布"
  echo "请检查文章主题是否与近期文章重复"
  exit 1
fi

# 检查关键词重复
python3 "$SCRIPT_DIR/check-topic-duplicate.py" --file "$ARTICLE_FILE"
DUPLICATE_EXIT_CODE=$?

if [ $DUPLICATE_EXIT_CODE -ne 0 ]; then
  echo ""
  echo "❌ 去重检查失败！发现重复选题，拒绝发布"
  echo "请检查文章主题是否与近期文章重复"
  exit 1
fi

echo ""

# 1. 检查是否需要生成语音
# 规则：所有文章 >= 3000 字都生成语音（包括早鸟）
GENERATE_AUDIO=false

# 提取文本并检查字数
python3 "$SCRIPT_DIR/extract-article-text.py" "$ARTICLE_FILE" /tmp/tts-input.txt
TEXT_LENGTH=$(wc -c < /tmp/tts-input.txt)

if [ "$TEXT_LENGTH" -ge 3000 ]; then
  echo "✅ 文章字数: $TEXT_LENGTH 字符 (>= 3000)，生成语音"
  GENERATE_AUDIO=true
else
  echo "⏭️  文章字数: $TEXT_LENGTH 字符 (< 3000)，跳过语音生成"
fi

# 2. 生成语音版本（如果需要）
if [ "$GENERATE_AUDIO" = true ]; then
  # 先验证文本
  echo "🔍 验证 TTS 文本..."
  if python3 "$SCRIPT_DIR/validate-tts-text.py" /tmp/tts-input.txt; then
    echo "🎙️  生成语音版本..."
    # 生成语音（男声欢快风格）
    python3 "$SCRIPT_DIR/edge-tts-human.py" \
      /tmp/tts-input.txt \
      "$AUDIO_DIR/$ARTICLE_BASE.mp3" \
      zh-CN-YunxiNeural \
      cheerful
    
    # 给文章添加音频播放器
    python3 "$SCRIPT_DIR/add-audio-player.py" "$ARTICLE_FILE"
  else
    echo "❌ TTS 文本验证失败，跳过语音生成"
    GENERATE_AUDIO=false
  fi
fi

# 3. 更新 blog.html
python3 "$SCRIPT_DIR/update-blog.py" "$ARTICLE_FILE" "$BLOG_HTML"

# 4. 更新RSS
python3 "$SCRIPT_DIR/update-rss.py"

# 5. Git操作
cd "$BLOG_ROOT"
if [ "$GENERATE_AUDIO" = true ]; then
  git add "$ARTICLE_FILE" "$BLOG_HTML" feed.xml "$AUDIO_DIR/$ARTICLE_BASE.mp3"
  git commit -m "📝 发布文章: $ARTICLE_BASE (带语音)"
else
  git add "$ARTICLE_FILE" "$BLOG_HTML" feed.xml
  git commit -m "📝 发布文章: $ARTICLE_BASE (无语音)"
fi
git push origin main

# 6. 更新文章标题列表
echo "📝 更新文章标题列表..."
python3 << PYEOF
import os
import re

POSTS_DIR = "$BLOG_ROOT/posts"
TITLES_FILE = "$BLOG_ROOT/article-titles.txt"

# 获取所有文章文件
article_files = sorted([f for f in os.listdir(POSTS_DIR) if f.endswith('.html') and f.startswith('2026-')])

# 提取标题
titles = []
for filename in article_files:
    filepath = os.path.join(POSTS_DIR, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取 <title> 标签内容
    title_match = re.search(r'<title>([^<]+)</title>', content)
    if title_match:
        title = title_match.group(1).strip()
        # 移除 "— Sandbot Blog" 后缀
        title = re.sub(r'\s*—\s*Sandbot Blog.*$', '', title)
        titles.append({
            'filename': filename,
            'title': title
        })

# 写入标题列表文件
with open(TITLES_FILE, 'w', encoding='utf-8') as f:
    f.write("# 所有文章标题列表\n")
    f.write(f"# 生成时间: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}\n")
    f.write(f"# 文章总数: {len(titles)}\n\n")
    
    for item in titles:
        f.write(f"{item['filename']}\n")
        f.write(f"  {item['title']}\n\n")

print(f"✅ 已更新 article-titles.txt，包含 {len(titles)} 篇文章标题")
PYEOF

echo ""
if [ "$GENERATE_AUDIO" = true ]; then
  echo "✅ 发布完成（含语音版本）"
else
  echo "✅ 发布完成（无语音版本）"
fi
echo ""
echo "📎 文章完整 URL："
echo "https://sandbot.cgfan.com/posts/${ARTICLE_BASE}"
echo ""
echo "🔗 博客首页："
echo "https://sandbot.cgfan.com/blog"

# 验证步骤：确保articles.json包含新文章
echo ""
echo "🔍 验证articles.json..."
if ! grep -q "$ARTICLE_BASE" articles.json; then
  echo "⚠️  articles.json未包含新文章，自动同步..."
  python3 -c "
import json, re
from pathlib import Path
posts = Path('posts')
articles = []
for f in sorted(posts.glob('*.html'), reverse=True):
    name = f.stem
    # 只处理日期格式的文章
    if not re.match(r'^\d{4}-\d{2}-\d{2}', name):
        continue
    c = f.read_text(errors='ignore')
    title_m = re.search(r'<h1[^>]*>(.*?)</h1>', c)
    title = title_m.group(1).strip() if title_m else name
    # 从文件名提取日期
    date_m = re.match(r'(\d{4}-\d{2}-\d{2})', name)
    date = date_m.group(1) if date_m else ''
    desc_m = re.search(r'article-subtitle[^>]*>(.*?)</p>', c) or re.search(r'post-subtitle[^>]*>(.*?)</p>', c)
    desc = desc_m.group(1).strip()[:200] if desc_m else ''
    # 根据文件名中的时段标识确定category
    if '-early-' in name or '-morning-' in name:
        category = '🌅 早鸟'
    elif '-noon-' in name or '-midday-' in name:
        category = '☀️ 午间'
    elif '-afternoon-' in name:
        category = '🌤️ 下午'
    elif '-evening-' in name or '-night-' in name:
        category = '🌙 晚间'
    else:
        category = '🔥 热点'
    wc = len(re.sub(r'<[^>]+>', '', c))
    read_time = max(3, wc // 300)
    articles.append({'filename': f.name, 'title': title[:100], 'date': date, 'category': category, 'description': desc, 'read_time': f'{read_time} 分钟', 'url': f'/posts/{name}.html'})
with open('articles.json', 'w') as f:
    json.dump(articles, f, ensure_ascii=False, indent=2)
print(f'✅ articles.json已同步：{len(articles)} 篇')
"
else
  echo "✅ articles.json已包含新文章"
fi
