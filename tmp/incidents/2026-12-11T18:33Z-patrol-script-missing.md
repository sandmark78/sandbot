# Incident: patrol-quick.sh 脚本缺失

- **时间**: 2026-12-11T18:33Z
- **级别**: WARNING
- **问题**: cron 任务要求的 `scripts/patrol-quick.sh` 不存在
- **目录状态**: `/home/node/.openclaw/workspace/sandbot-blog/` 存在，但没有 `scripts/` 子目录
- **现有内容**: audio, blog, index.html, node_modules, posts, tmp
- **处理**: 记录事件，等待用户决定是否需要创建巡检脚本
