#!/usr/bin/env python3
"""
每日网站审计脚本 site-audit.py
检查博客关键页面完整性，输出结构化报告
"""

import os
import json
import re
import sys
from pathlib import Path

BLOG_DIR = Path(__file__).resolve().parent.parent
POSTS_DIR = BLOG_DIR / "posts"
STYLES_DIR = BLOG_DIR / "styles"

def check_blog_html():
    """检查 blog.html 结构（JS动态渲染，检查CSS定义+数据源）"""
    blog = BLOG_DIR / "blog.html"
    if not blog.exists():
        return "❌", "文件不存在"
    
    content = blog.read_text(encoding="utf-8")
    
    # JS动态渲染：检查 article-card CSS 定义 + articles.json 数据源
    has_card_css = '.article-card' in content
    has_data_source = 'articles.json' in content or 'fetch(' in content
    has_search = 'searchBox' in content or 'search-box' in content
    has_nav = '<nav' in content or 'class="nav' in content
    
    ok = has_card_css and has_data_source and has_search
    status = "✅" if ok else "⚠️"
    detail = f"卡片CSS={'✅' if has_card_css else '❌'}, 数据源={'✅' if has_data_source else '❌'}, 搜索={'✅' if has_search else '❌'}, 导航={'✅' if has_nav else '❌'}"
    
    return status, detail

def check_podcast_html():
    """检查 podcast.html 播放器"""
    podcast = BLOG_DIR / "podcast.html"
    if not podcast.exists():
        return "❌", "文件不存在"
    
    content = podcast.read_text(encoding="utf-8")
    
    # 音频条目数：<audio> 标签
    audio_count = len(re.findall(r'<audio\s', content))
    
    # JS 播放器关键函数
    has_toggle = 'togglePlay' in content
    has_speed = 'setSpeed' in content
    has_seek = 'seekTo' in content
    
    status = "✅" if audio_count > 0 and has_toggle and has_seek else "⚠️"
    detail = f"{audio_count} 个audio标签, toggle={'✅' if has_toggle else '❌'}, speed={'✅' if has_speed else '❌'}, seek={'✅' if has_seek else '❌'}"
    
    return status, detail

def check_template_residuals():
    """检查模板链接残留"""
    issues = []
    
    # 检查所有 HTML 文件
    for html_file in BLOG_DIR.glob("*.html"):
        content = html_file.read_text(encoding="utf-8")
        
        # 检查常见模板占位符
        if re.search(r'href="https?://example\.com', content):
            issues.append(f"{html_file.name}: example.com 链接")
        if re.search(r'Lorem ipsum', content, re.IGNORECASE):
            issues.append(f"{html_file.name}: Lorem ipsum 占位文本")
        if re.search(r'\{\{.*?\}\}', content):
            issues.append(f"{html_file.name}: 模板变量 {{...}}")
        if re.search(r'YOUR_API_KEY', content):
            issues.append(f"{html_file.name}: API KEY 占位符")
    
    if issues:
        return "⚠️", "; ".join(issues[:3])
    return "✅", "无残留"

def check_internal_links():
    """检查内部链接完整性（排除JS模板变量）"""
    index = BLOG_DIR / "index.html"
    if not index.exists():
        return "❌", "index.html 不存在"
    
    content = index.read_text(encoding="utf-8")
    
    # 提取 href，排除 JS 模板 ${...} 和外部链接
    links = re.findall(r'href="((?!\$\{)[^"#]+)"', content)
    internal = [l for l in links if not l.startswith(('http://', 'https://', 'mailto:', 'javascript:'))]
    
    broken = []
    for link in internal[:20]:
        if link.startswith(('//', 'styles/', 'css/', 'scripts/')):
            continue
        target = BLOG_DIR / link.lstrip('/')
        if not target.exists():
            broken.append(link)
    
    if broken:
        return "⚠️", f"{len(broken)} 个断链: {', '.join(broken[:3])}"
    return "✅", f"{len(internal)} 个内部链接正常"

def check_articles_json():
    """检查 articles.json"""
    aj = BLOG_DIR / "articles.json"
    if not aj.exists():
        return "❌", "文件不存在"
    
    try:
        data = json.loads(aj.read_text(encoding="utf-8"))
        count = len(data) if isinstance(data, list) else len(data.get("articles", []))
        return "✅", f"{count} 篇文章数据"
    except json.JSONDecodeError as e:
        return "❌", f"JSON 解析错误: {e}"

def check_posts_dir():
    """检查 posts/ 目录"""
    if not POSTS_DIR.exists():
        return "❌", "目录不存在"
    
    html_files = list(POSTS_DIR.glob("*.html"))
    return "✅", f"{len(html_files)} 个文件"

def check_feed_xml():
    """检查 feed.xml"""
    feed = BLOG_DIR / "feed.xml"
    if not feed.exists():
        return "❌", "文件不存在"
    
    content = feed.read_text(encoding="utf-8")
    items = len(re.findall(r'<item>', content))
    
    if items == 0:
        return "⚠️", "无文章条目"
    return "✅", f"{items} 个 RSS 条目"

def main():
    checks = [
        ("blog.html 结构", check_blog_html),
        ("podcast.html 播放器", check_podcast_html),
        ("模板链接残留", check_template_residuals),
        ("内部链接", check_internal_links),
        ("articles.json", check_articles_json),
        ("posts/ 目录", check_posts_dir),
        ("feed.xml", check_feed_xml),
    ]
    
    results = []
    has_issues = False
    
    for name, check_fn in checks:
        status, detail = check_fn()
        results.append((name, status, detail))
        if status != "✅":
            has_issues = True
    
    # 输出报告
    print(f"🏖️ 每日网站审计 — {'发现问题 ⚠️' if has_issues else '审计通过 ✅'}")
    print()
    print("| 检查项 | 状态 | 详情 |")
    print("| --- | --- | --- |")
    for name, status, detail in results:
        print(f"| {name} | {status} | {detail} |")
    
    # 退出码：有问题返回1
    return 1 if has_issues else 0

if __name__ == "__main__":
    sys.exit(main())
