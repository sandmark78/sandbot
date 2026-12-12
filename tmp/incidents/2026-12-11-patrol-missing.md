# Incident: 2026-12-11 17:50 UTC — Patrol Script Missing

**Severity:** Low (cron job misconfiguration)
**Details:** Cron job `f9feb741-2e45-4a68-8f38-a6609ca8a0d6` references `./scripts/patrol-quick.sh` but the `scripts/` directory does not exist in the sandbot-blog workspace.
**Directory contents:** audio, blog, index.html, node_modules, posts, tmp
**Action needed:** Either create the patrol script or remove/update the cron job.
