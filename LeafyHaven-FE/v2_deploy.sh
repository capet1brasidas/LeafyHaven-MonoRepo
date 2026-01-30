#!/usr/bin/env bash
set -euo pipefail

# === 填写你的配置 ===
REGION="ap-southeast-2"
S3_BUCKET="greenhaven-cloudfront-deployment"
CF_DIST_ID="E1WHNIKJ1O9QV1"

# === 构建（Vite/Vue 默认输出到 dist；若你是 Vue CLI 则把 dist 改成 dist 或 build 对应目录）===
echo "▶ Building app..."
if [ -f "package-lock.json" ] || [ -d "node_modules" ]; then
  npm run build
else
  npm ci
  npm run build
fi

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

# 可选：确保所有 html 的 Content-Type 正确（有些系统会设错）
find "$BUILD_DIR" -name "*.html" -print0 | while IFS= read -r -d '' f; do
  KEY="${f#$BUILD_DIR/}"
  aws s3 cp "s3://$S3_BUCKET/$KEY" "s3://$S3_BUCKET/$KEY" \
    --region "$REGION" \
    --metadata-directive REPLACE \
    --cache-control "no-cache,no-store,must-revalidate" \
    --content-type "text/html" \
    >/dev/null
done

# 3) 失效 CloudFront 缓存
echo "▶ Creating CloudFront invalidation..."
aws cloudfront create-invalidation \
  --distribution-id "$CF_DIST_ID" \
  --paths "/*" >/dev/null

echo "✅ Deploy finished.
CloudFront: https://d1mk1lbr8lhks5.cloudfront.net  (或你的自定义域名)
Bucket:     s3://$S3_BUCKET
"