# 巡检异常：patrol-quick.sh 脚本缺失

- **时间**: 2026-12-11T18:05Z
- **类型**: 脚本缺失
- **严重程度**: 中
- **描述**: cron 任务触发快速巡检，但 `./scripts/patrol-quick.sh` 不存在
- **退出码**: 127 (command not found)
- **目录状态**: `/home/node/.openclaw/workspace/sandbot-blog/` 存在，但无 `scripts/` 子目录
- **现有目录内容**: audio, blog, index.html, node_modules, posts, tmp
- **处理**: 无法自动修复（无脚本原始内容），需人工确认脚本是否应存在或 cron 任务是否应清理
- **状态**: 待人工处理
