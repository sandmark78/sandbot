#!/usr/bin/env python3
"""
更新播客页面：扫描所有有音频的文章，重新生成 podcast.html

用法：python3 scripts/update-podcast.py
"""

import os
import re
import glob

BLOG_DIR = '/home/node/.openclaw/workspace/sandbot-blog'
PODCAST_FILE = os.path.join(BLOG_DIR, 'podcast.html')
AUDIO_DIR = '/home/node/.openclaw/workspace/sandbot-audio'
POSTS_DIR = os.path.join(BLOG_DIR, 'posts')

# 播客条目模板
def make_entry(slug, title, tag, date):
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
    # 获取所有有音频的文章
    audio_files = sorted(glob.glob(os.path.join(AUDIO_DIR, '*.mp3')), reverse=True)
    
    entries = []
    skipped = 0
    
    for audio_path in audio_files:
        slug = os.path.basename(audio_path).replace('.mp3', '')
        date = slug[:10]  # 2026-12-21
        
        title, tag = extract_article_info(slug)
        if title is None:
            skipped += 1
            continue
        
        entry = make_entry(slug, title, tag, date)
        entries.append(entry)
    
    print(f"找到 {len(audio_files)} 个音频文件")
    print(f"生成 {len(entries)} 个播客条目")
    print(f"跳过 {skipped} 个 (HTML 不存在)")
    
    # 读取现有 podcast.html
    with open(PODCAST_FILE, 'r', encoding='utf-8') as f:
        podcast_content = f.read()
    
    # 找到播客列表开始位置（第一个 podcast-item 之前）
    insert_marker = '<div class="podcast-item">'
    list_start = podcast_content.find(insert_marker)
    
    if list_start == -1:
        print("错误：找不到播客列表开始位置")
        return
    
    # 找到播客列表结束位置（最后一个 podcast-item 的 </div> before site-footer）
    # 兼容空行 variations
    import re as _re
    footer_match = _re.search(r'</div>\s*\n\s*<footer class="site-footer">', podcast_content)
    if footer_match:
        # list_end 指向最后一个 </div> 的结尾
        list_end = footer_match.start() + len('</div>')
    else:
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

if __name__ == '__main__':
    main()
