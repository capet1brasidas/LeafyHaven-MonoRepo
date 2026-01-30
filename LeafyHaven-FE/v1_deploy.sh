#!/usr/bin/env bash
set -euo pipefail

# ==== 基本变量 ====
KEY="$HOME/.ssh/capet_fit5120_deployment_01.pem"
HOST="ubuntu@3.27.174.224"

# 仅部署前端静态资源，不改动 nginx 配置
REMOTE_DIR="/var/www/greenhaven"
STAMP="$(date +%Y%m%d_%H%M%S)"

# 1) 本地构建
npm ci
npm run build

# 2) 远端准备目录
ssh -i "$KEY" "$HOST" "sudo mkdir -p '$REMOTE_DIR' && sudo chown -R ubuntu:ubuntu '$REMOTE_DIR'"

# 3) 同步 dist 到服务器（删除目标上已不存在的文件）
rsync -avz --delete -e "ssh -i $KEY" dist/ "$HOST:$REMOTE_DIR/"

# 4) 写入版本标记 & 重载 nginx（不修改任何 nginx 配置）
ssh -i "$KEY" "$HOST" "echo 'build_${STAMP}' > '$REMOTE_DIR/version.txt' && sudo nginx -t && sudo systemctl reload nginx"

echo "✅ Deployed static site to http://16.176.172.238/  (dir: $REMOTE_DIR | version: build_$STAMP)"
