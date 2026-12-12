#!/usr/bin/env python3
"""选题池管理"""
import json
import os
from datetime import datetime

POOL_FILE = "/home/node/.openclaw/workspace/sandbot-blog/topics/pool.json"

def load_pool():
    """加载选题池"""
    if os.path.exists(POOL_FILE):
        with open(POOL_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"topics": []}

def save_pool(pool):
    """保存选题池"""
    os.makedirs(os.path.dirname(POOL_FILE), exist_ok=True)
    with open(POOL_FILE, 'w', encoding='utf-8') as f:
        json.dump(pool, f, ensure_ascii=False, indent=2)

def add_topic(title, source, score, category=""):
    """添加选题"""
    pool = load_pool()
    pool["topics"].append({
        "title": title,
        "source": source,
        "score": score,
        "category": category,
        "added": datetime.now().isoformat(),
        "used": False
    })
    save_pool(pool)
    print(f"✅ 已添加: {title}")

def get_unused_topics(limit=10):
    """获取未使用的选题"""
    pool = load_pool()
    unused = [t for t in pool["topics"] if not t.get("used", False)]
    # 按分数排序
    unused.sort(key=lambda x: x.get("score", 0), reverse=True)
    return unused[:limit]

def mark_used(title):
    """标记选题为已使用"""
    pool = load_pool()
    for topic in pool["topics"]:
        if topic["title"] == title:
            topic["used"] = True
            topic["used_date"] = datetime.now().isoformat()
            save_pool(pool)
            return True
    return False

if __name__ == '__main__':
    import sys
    if len(sys.argv) < 2:
        print("用法:")
        print("  python3 topic-pool.py add <标题> <来源> <分数> [分类]")
        print("  python3 topic-pool.py list [数量]")
        print("  python3 topic-pool.py use <标题>")
        sys.exit(1)
    
    cmd = sys.argv[1]
    if cmd == "add" and len(sys.argv) >= 5:
        title = sys.argv[2]
        source = sys.argv[3]
        score = int(sys.argv[4])
        category = sys.argv[5] if len(sys.argv) > 5 else ""
        add_topic(title, source, score, category)
    elif cmd == "list":
        limit = int(sys.argv[2]) if len(sys.argv) > 2 else 10
        topics = get_unused_topics(limit)
        for i, t in enumerate(topics, 1):
            print(f"{i}. [{t.get('score', 0)}分] {t['title']} ({t.get('source', '')})")
    elif cmd == "use" and len(sys.argv) >= 3:
        title = sys.argv[2]
        if mark_used(title):
            print(f"✅ 已标记为已使用: {title}")
        else:
            print(f"❌ 未找到: {title}")
    else:
        print("未知命令或参数不足")
