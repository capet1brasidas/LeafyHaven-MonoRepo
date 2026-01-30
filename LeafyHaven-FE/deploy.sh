#!/usr/bin/env bash
set -euo pipefail

# =============================================
# GreenHaven 前端部署脚本
# 支持两种目标：
#   1) EC2(Nginx) 服务器 (原逻辑)
#   2) S3 静态网站存储桶（本次新增）
# 通过参数 --target=ec2 或 --target=s3 选择，默认 s3。
# =============================================

# ---------- 可修改的通用变量 ----------
REGION="ap-southeast-2"
STAMP="$(date +%Y%m%d_%H%M%S)"

# ---------- S3 目标（你当前账户下的桶名） ----------
# 可改成你列表中正在使用的：
S3_BUCKET="greenhaven-new-deployment-running"
S3_PREFIX=""           # 如果需要上传到桶内子目录，填入，如 "static/"



# ---------- 工具函数 ----------
log(){ printf "\033[1;34m[INFO]\033[0m %s\n" "$*"; }
err(){ printf "\033[1;31m[ERR ]\033[0m %s\n" "$*"; }

# ---------- 解析参数 ----------
TARGET="s3"
for arg in "$@"; do
  case "$arg" in
    --target=ec2) TARGET="ec2" ;;
    --target=s3)  TARGET="s3"  ;;
    --bucket=*)   S3_BUCKET="${arg#*=}" ;;
    --region=*)   REGION="${arg#*=}" ;;
  esac
done

# ---------- 0) 本地构建 ----------
log "Installing deps & building..."
npm ci
npm run build

# ---------- 1) 按目标部署 ----------
if [[ "$TARGET" == "s3" ]]; then
  # --- S3 部署 ---
  if [[ -z "${S3_BUCKET:-}" ]]; then
    err "S3_BUCKET 不能为空（通过 --bucket=your-bucket 指定）。"; exit 2
  fi

  # 检查桶是否存在（无权限或不存在会失败）
  log "Checking bucket: s3://$S3_BUCKET ..."
  if ! aws s3api head-bucket --bucket "$S3_BUCKET" --region "$REGION" 2>/dev/null; then
    err "Bucket 不存在或无访问权限：$S3_BUCKET"; exit 3
  fi

  DEST="s3://$S3_BUCKET/${S3_PREFIX}"

BUILD_DIR="dist"
if [ ! -d "$BUILD_DIR" ]; then
  echo "❌ Build output folder '$BUILD_DIR' not found. Change BUILD_DIR if needed."
  exit 1
fi

echo "▶ Deploying to s3://$S3_BUCKET ..."
# 1) 先同步非 HTML 文件（图片/JS/CSS/字体等）=> 长缓存 + immutable
aws s3 sync "$BUILD_DIR/" "s3://$S3_BUCKET/" \
  --region "$REGION" \
  --delete \
  --exclude "*.html" \
  --cache-control "public,max-age=31536000,immutable"

# 2) 再同步 HTML => 不缓存，便于热更新
aws s3 sync "$BUILD_DIR/" "s3://$S3_BUCKET/" \
  --region "$REGION" \
  --delete \
  --exclude "*" \
  --include "*.html" \
  --cache-control "no-cache,no-store,must-revalidate" \
  --content-type "text/html"
  exit 0
fi