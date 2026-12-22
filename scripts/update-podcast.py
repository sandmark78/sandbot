#!/usr/bin/env python3
"""
更新播客页面：只收录正式文章（日期格式 2026-*.html）

正式文章定义：
- 文件名格式：YYYY-MM-DD-*.html（如 2026-12-22-midday-article.html）
- 位于 posts/ 根目录（非子目录）
- 有对应的音频文件

排除：
- 虾聊草稿（xia-*.html）
- 研究笔记、发帖草稿等
- 任何非日期格式的文件
"""

import os
import re
import glob

BLOG_DIR = '/home/node/.openclaw/workspace/sandbot-blog'
PODCAST_FILE = os.path.join(BLOG_DIR, 'podcast.html')
AUDIO_DIR = os.path.join(BLOG_DIR, 'posts/audio')
POSTS_DIR = os.path.join(BLOG_DIR, 'posts')

# 正式文章文件名正则：YYYY-MM-DD-*.html
OFFICIAL_PATTERN = re.compile(r'^(\d{4}-\d{2}-\d{2})-.*\.html$')

def make_entry(slug, title, tag, date):
    """生成播客条目 HTML"""
    return f'''<div class="podcast-item">
  <div class="podcast-meta"><span class="tag">{tag}</span><span>{date}</span><span>·</span><span>约 5 分钟</span></div>
  <h2 class="podcast-title"><a href="posts/{slug}.html">{title}</a></h2>
  <div class="podcast-player">
    <audio id="audio-{slug}" data-player-id="audio-{slug}" preload="metadata"><source src="https://raw.githubusercontent.com/sandmark78/sandbot-audio/main/{slug}.mp3" type="audio/mpeg"></audio>
    <div class="custom-player">
      <div class="player-top">
        <button class="play-btn" onclick="togglePlay('audio-{slug}')"><svg class="play-icon" viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg><svg class="pause-icon" viewBox="0 0 24 24"><path d="M6 4h4v16H6V4zm8 0h4v16h-4V4z"/></svg></button>
        <div class="player-info"><div class="progress-container" onclick="seekTo(event,'audio-{slug}')"><div class="progress-bar"></div></div><div class="time-display">0:00 / 0:00</div></div>
      </div>
      <div class="player-controls"><span class="player-hint">💡 试试加速收听</span><div class="speed-buttons"><button class="speed-btn active" onclick="setSpeed('audio-{slug}',1,this)">1×</button><button class="speed-btn" onclick="setSpeed('audio-{slug}',1.25,this)">1.25×</button><button class="speed-btn" onclick="setSpeed('audio-{slug}',1.5,this)">1.5×</button><button class="speed-btn" onclick="setSpeed('audio-{slug}',2,this)">2×</button></div></div>
    </div>
    <a href="posts/{slug}.html" class="article-link">📖 查看原文</a>
  </div>
</div>
'''

def extract_article_info(slug):
    """从 HTML 文章提取标题和分类"""
    html_path = os.path.join(POSTS_DIR, f'{slug}.html')
    if not os.path.exists(html_path):
        return None, None
    
    with open(html_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取标题
    title_match = re.search(r'<h1[^>]*>(.*?)</h1>', content, re.DOTALL)
    title = title_match.group(1).strip() if title_match else slug
    
    # 提取分类/标签
    tag_match = re.search(r'post-category[^"]*"[^>]*>([^<]+)<', content)
    tag = tag_match.group(1).strip() if tag_match else '技术'
    
    return title, tag

def main():
    # 只扫描 posts/ 根目录的 HTML 文件
    all_html = glob.glob(os.path.join(POSTS_DIR, '*.html'))
    
    official_articles = []
    skipped_non_official = 0
    skipped_no_audio = 0
    
    for html_path in all_html:
        filename = os.path.basename(html_path)
        
        # 检查是否是正式文章格式（YYYY-MM-DD-*.html）
        match = OFFICIAL_PATTERN.match(filename)
        if not match:
            skipped_non_official += 1
            continue
        
        date = match.group(1)
        slug = filename.replace('.html', '')
        
        # 检查是否有对应音频
        audio_path = os.path.join(AUDIO_DIR, f'{slug}.mp3')
        if not os.path.exists(audio_path):
            skipped_no_audio += 1
            continue
        
        # 提取文章信息
        title, tag = extract_article_info(slug)
        if title is None:
            continue
        
        official_articles.append({
            'slug': slug,
            'title': title,
            'tag': tag,
            'date': date
        })
    
    # 按日期倒序排列
    official_articles.sort(key=lambda x: x['date'], reverse=True)
    
    print(f"扫描 {len(all_html)} 个 HTML 文件")
    print(f"正式文章: {len(official_articles)} 个")
    print(f"跳过非正式: {skipped_non_official} 个")
    print(f"跳过无音频: {skipped_no_audio} 个")
    
    # 生成播客条目
    entries = [make_entry(a['slug'], a['title'], a['tag'], a['date']) for a in official_articles]
    
    # 读取现有 podcast.html
    with open(PODCAST_FILE, 'r', encoding='utf-8') as f:
        podcast_content = f.read()
    
    # 找到播客列表开始位置（第一个 podcast-item 之前）
    insert_marker = '<div class="podcast-item">'
    list_start = podcast_content.find(insert_marker)
    
    if list_start == -1:
        print("错误：找不到播客列表开始位置")
        return
    
    # 找到播客列表结束位置
    # 查找最后一个 </div> 在 podcast-list 之后
    list_end_marker = '</div>\n</div>\n<footer'
    list_end = podcast_content.find(list_end_marker)
    
    if list_end == -1:
        # 尝试另一个结束标记
        list_end_marker = '</div>\n<footer'
        list_end = podcast_content.find(list_end_marker)
    
    if list_end == -1:
        print("错误：找不到播客列表结束位置")
        return
    
    # 构建新的播客列表
    new_list = ''.join(entries)
    
    # 替换播客列表
    new_content = podcast_content[:list_start] + new_list + podcast_content[list_end:]
    
    # 更新统计数字
    count_match = re.search(r'共 <strong>(\d+)</strong> 篇音频', new_content)
    if count_match:
        old_count = int(count_match.group(1))
        new_count = len(entries)
        new_content = new_content.replace(
            f'共 <strong>{old_count}</strong> 篇音频',
            f'共 <strong>{new_count}</strong> 篇音频'
        )
        print(f"更新统计：{old_count} → {new_count} 篇音频")
    
    # 写回文件
    with open(PODCAST_FILE, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print(f"✅ 播客页面已更新：{PODCAST_FILE}")
    print(f"   只包含正式文章（日期格式），排除了 {skipped_non_official} 个非正式文件")

if __name__ == '__main__':
    main()
