#!/usr/bin/env python3
"""检查选题是否重复"""
import sys
import os
import json
from datetime import datetime, timedelta

def check_duplicate(title, days=30):
    """检查标题是否在最近N天内出现过"""
    posts_dir = "/home/node/.openclaw/workspace/sandbot-blog/posts"
    
    if not os.path.exists(posts_dir):
        return False, []
    
    cutoff_date = datetime.now() - timedelta(days=days)
    duplicates = []
    
    for filename in os.listdir(posts_dir):
        if not filename.endswith('.html'):
            continue
        
        filepath = os.path.join(posts_dir, filename)
        file_time = datetime.fromtimestamp(os.path.getmtime(filepath))
        
        if file_time < cutoff_date:
            continue
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # 提取标题
        import re
        title_match = re.search(r'<h1[^>]*>(.*?)</h1>', content)
        if title_match:
            existing_title = title_match.group(1)
            # 简单的相似度检查
            if title.lower() in existing_title.lower() or existing_title.lower() in title.lower():
                duplicates.append({
                    'file': filename,
                    'title': existing_title,
                    'date': file_time.strftime('%Y-%m-%d')
                })
    
    return len(duplicates) > 0, duplicates

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: python3 check-recent-duplicates.py <标题>")
        sys.exit(1)
    
    title = sys.argv[1]
    is_duplicate, duplicates = check_duplicate(title)
    
    if is_duplicate:
        print(f"⚠️ 发现重复选题:")
        for d in duplicates:
            print(f"  - {d['date']}: {d['title']} ({d['file']})")
        sys.exit(1)
    else:
        print(f"✅ 无重复: {title}")
        sys.exit(0)
