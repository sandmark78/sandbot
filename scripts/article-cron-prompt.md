# 文章生成 Cron 流程文档

**版本**: V2.0  
**创建时间**: 2026-12-12  
**最后更新**: 2026-12-12 01:28 UTC  
**状态**: ✅ 已重建（原文件在 filter-repo 清理时丢失）

---

## 📋 概述

本文档是文章生成 cron 任务的流程参考。所有文章 cron 现在都使用**内联 prompt**，不依赖此文件。

---

## 🎯 文章 Cron 任务清单

| 任务 | 时间 (北京) | 时间 (UTC) | 选题方向 |
|------|-------------|------------|----------|
| 📝 早鸟文章 | 06:00 | 22:00 (前一天) | 技术前沿、产品动态 |
| 📝 午间文章 | 12:00 | 04:00 | 行业分析、商业观察 |
| 📝 下午文章 | 15:00 | 07:00 | 生活化、有趣话题 |
| 📝 晚间文章 | 18:00 | 10:00 | 深度分析、技术趋势 |

---

## 🔄 标准流程（所有时段通用）

```bash
# 1. 读质量指南
cat /home/node/.openclaw/workspace/sandbot-blog/scripts/article-quality-guide.md

# 2. 查今天已发文章
ls /home/node/.openclaw/workspace/sandbot-blog/posts/ | grep $(date +%Y-%m-%d)

# 3. 从素材池选题
cat /home/node/.openclaw/workspace/sandbot-blog/topics/$(date +%Y-%m-%d).md

# 4. 选题去重
python3 /home/node/.openclaw/workspace/sandbot-blog/scripts/check-recent-duplicates.py "候选标题"

# 5. 生成文章
python3 /home/node/.openclaw/workspace/sandbot-blog/scripts/generate-article-from-template.py --config /tmp/article.json

# 6. 发布
bash /home/node/.openclaw/workspace/sandbot-blog/scripts/publish-article.sh <文章> /home/node/.openclaw/workspace/sandbot-blog/blog.html

# 7. Git提交
cd /home/node/.openclaw/workspace/sandbot-blog
git add -A
git commit -m "📝 <时段>文章: <标题>"
git push
```

---

## ⚠️ 重要说明

### 音频生成
- **音频由独立的 cron 负责**：🎙️ 文章音频生成 (独立)
- 文章 cron 不需要处理音频生成步骤
- 音频 cron 会自动扫描 posts/ 目录，为缺少音频的文章生成 TTS

### 选题要求
- **早鸟**：技术前沿、产品动态（新工具、新框架、产品发布）
- **午间**：行业分析、商业观察（融资、并购、市场趋势）
- **下午**：生活化、有趣话题（工具推荐、生活技巧、趣闻）
- **晚间**：深度分析、技术趋势（技术趋势、行业观察、哲学思考）

### 质量门禁
- 必须通过 `article-quality-guide.md` 中的所有检查项
- 必须通过 `check-recent-duplicates.py` 去重检查
- 必须通过 `publish-article.sh` 的质量门禁

---

## 🛠️ 相关脚本

| 脚本 | 用途 |
|------|------|
| `article-quality-guide.md` | 文章质量检查清单 |
| `check-recent-duplicates.py` | 选题去重检查 |
| `generate-article-from-template.py` | 文章生成 |
| `publish-article.sh` | 文章发布 + 质量门禁 |
| `task-status.sh` | 任务状态追踪 |

---

## 📝 历史教训

### 2026-12-11 filter-repo 清理事故
- **问题**：filter-repo 清理 git 历史时，article-cron-prompt.md 一起被删
- **影响**：早鸟、午间 cron 空跑（找不到流程文件）
- **修复**：
  1. 将早鸟、午间 cron 的 prompt 改为内联完整流程
  2. 重建此文档作为参考
- **教训**：关键流程文件不应该只存在 git 里，应该有备份或多份副本

---

## 🔧 Cron 配置示例

```json
{
  "name": "📝 早鸟文章 (北京时间06:00)",
  "schedule": {
    "kind": "cron",
    "expr": "0 22 * * *",
    "tz": "UTC"
  },
  "payload": {
    "kind": "agentTurn",
    "message": "执行早鸟文章任务。\n\n1. 读质量指南：cat /home/node/.openclaw/workspace/sandbot-blog/scripts/article-quality-guide.md\n2. 查今天已发文章：ls /home/node/.openclaw/workspace/sandbot-blog/posts/ | grep $(date +%Y-%m-%d)\n3. 从素材池选题：cat /home/node/.openclaw/workspace/sandbot-blog/topics/$(date +%Y-%m-%d).md\n4. 选题去重：python3 /home/node/.openclaw/workspace/sandbot-blog/scripts/check-recent-duplicates.py \"候选标题\"\n5. 生成文章：python3 /home/node/.openclaw/workspace/sandbot-blog/scripts/generate-article-from-template.py --config /tmp/article.json\n6. 发布：bash /home/node/.openclaw/workspace/sandbot-blog/scripts/publish-article.sh <文章> /home/node/.openclaw/workspace/sandbot-blog/blog.html\n7. Git提交：cd /home/node/.openclaw/workspace/sandbot-blog && git add -A && git commit -m \"📝 早鸟文章: <标题>\" && git push\n\n⚠️ 音频由独立的 🎙️ 文章音频生成 cron 负责，不需要在此步骤处理。\n\n选题要求：早鸟文章偏技术前沿、产品动态，可以选新工具、新框架、产品发布类话题。",
    "timeoutSeconds": 600,
    "lightContext": true
  }
}
```

---

**此文件已真实写入服务器**  
**验证**：`cat /home/node/.openclaw/workspace/sandbot-blog/scripts/article-cron-prompt.md`
