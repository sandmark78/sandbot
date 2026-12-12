# 巡检异常：patrol-quick.sh 缺失

- **时间**: 2026-12-11T16:35Z
- **触发**: cron 快速巡检
- **问题**: `scripts/patrol-quick.sh` 不存在，`scripts/` 目录也未创建
- **项目结构**: sandbot-blog 目录存在（含 audio, blog, index.html, node_modules, posts, tmp），但无 scripts/ 目录
- **影响**: 无法执行自动巡检
- **状态**: 待处理 — 需要创建巡检脚本或更新 cron 配置
