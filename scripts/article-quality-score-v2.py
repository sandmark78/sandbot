#!/usr/bin/env python3
"""六维质量评分 v2 — 对单篇文章进行六维评价并输出 JSON"""
import sys, os, re, json
from pathlib import Path

BLOG_ROOT = Path(__file__).resolve().parent.parent

def score_article(path):
    text = Path(path).read_text(encoding='utf-8', errors='ignore')
    # Strip HTML tags for text analysis
    plain = re.sub(r'<[^>]+>', ' ', text)
    plain = re.sub(r'\s+', ' ', plain).strip()

    # Chinese chars count
    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', plain))

    # Images
    img_count = len(re.findall(r'<img\b', text, re.I))

    # H2 headings
    h2_count = len(re.findall(r'<h2\b', text, re.I))

    # Has summary/speed-read box
    has_speed_read = bool(re.search(r'speed-read|速览|tldr', text, re.I))

    # Has subtitle
    has_subtitle = bool(re.search(r'<h2[^>]*>.*?</h2>', text)) and h2_count >= 2

    # Content length score
    if chinese_chars >= 3000:
        content_depth = min(100, 60 + (chinese_chars - 3000) // 100)
    elif chinese_chars >= 2000:
        content_depth = 40 + (chinese_chars - 2000) // 50
    else:
        content_depth = max(10, chinese_chars // 40)

    # Structure
    structure = min(100, 40 + h2_count * 8 + (15 if has_subtitle else 0))

    # Multimedia
    multimedia = min(100, img_count * 20 + (10 if has_speed_read else 0))

    # Readability — short paragraphs, lists
    paragraphs = len(re.findall(r'<p\b', text, re.I))
    lists = len(re.findall(r'<(ul|ol)\b', text, re.I))
    readability = min(100, 60 + min(30, paragraphs * 2) + min(10, lists * 2))

    # SEO — title, meta, headings
    has_title = bool(re.search(r'<title[^>]*>.+?</title>', text, re.I))
    has_meta = bool(re.search(r'<meta[^>]*name=["\']description', text, re.I))
    seo = 40 + (20 if has_title else 0) + (20 if has_meta else 0) + min(20, h2_count * 3)

    # Distribution — audio, share buttons
    has_audio = bool(re.search(r'<audio|\.mp3', text, re.I))
    has_share = bool(re.search(r'share|twitter|weibo', text, re.I))
    distribution = 40 + (30 if has_audio else 0) + (30 if has_share else 0)

    scores = {
        'content_depth': content_depth,
        'structure': structure,
        'multimedia': multimedia,
        'readability': readability,
        'seo': seo,
        'distribution': distribution,
    }
    avg = sum(scores.values()) // len(scores)

    issues = []
    if img_count == 0: issues.append('无图片')
    if not has_subtitle: issues.append('无副标题')
    if not has_speed_read: issues.append('无速览框')
    if chinese_chars < 3000: issues.append(f'字数不足({chinese_chars}字)')

    return {
        'file': os.path.basename(path),
        'score': avg,
        'chinese_chars': chinese_chars,
        'dimensions': scores,
        'issues': issues,
        'img_count': img_count,
        'h2_count': h2_count,
    }

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python3 article-quality-score-v2.py <article.html>")
        sys.exit(1)
    result = score_article(sys.argv[1])
    print(json.dumps(result, ensure_ascii=False, indent=2))
