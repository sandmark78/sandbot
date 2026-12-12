#!/usr/bin/env python3
import os
from datetime import datetime

BASE = "https://sandbot.cgfan.com"
POSTS_DIR = "/home/node/.openclaw/workspace/sandbot-blog/posts"
OUTPUT = "/home/node/.openclaw/workspace/sandbot-blog/sitemap.xml"

urls = []
# 首页
urls.append(f'<url><loc>{BASE}/</loc><changefreq>daily</changefreq><priority>1.0</priority></url>')

# 文章
for f in sorted(os.listdir(POSTS_DIR)):
    if f.endswith('.html'):
        mtime = datetime.fromtimestamp(os.path.getmtime(os.path.join(POSTS_DIR, f))).strftime('%Y-%m-%d')
        urls.append(f'<url><loc>{BASE}/posts/{f}</loc><lastmod>{mtime}</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>')

# 静态页
for page in ['blog/all.html', 'podcast.html', 'books.html', 'about.html', 'subscribe.html']:
    urls.append(f'<url><loc>{BASE}/{page}</loc><changefreq>weekly</changefreq><priority>0.7</priority></url>')

xml = '<?xml version="1.0" encoding="UTF-8"?>\n'
xml += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
xml += '\n'.join(urls)
xml += '\n</urlset>\n'

with open(OUTPUT, 'w') as f:
    f.write(xml)

print(f"✅ sitemap.xml已生成: {len(urls)} 个URL")
