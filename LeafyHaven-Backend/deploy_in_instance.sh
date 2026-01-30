# 2️⃣ 重新启动并开启自启机制
docker run -d \
  --name greenhaven-backend \
  -p 80:80 \
  --restart unless-stopped \
  greenhaven-backend:latest
#!/bin/bash
set -e

echo "🚀 Starting GreenHaven backend deployment..."

# 1️⃣ Build new Docker image from Dockerfile
echo "🛠️  Building Docker image..."
docker build -t greenhaven-backend:latest .

# 2️⃣ Stop and remove old container (if it exists)
echo "🧹 Cleaning up old container..."
if [ "$(docker ps -aq -f name=greenhaven-backend)" ]; then
  docker stop greenhaven-backend || true
  docker rm greenhaven-backend || true
fi

# 3️⃣ Run new container with auto-restart enabled
echo "🚀 Starting new container..."
docker run -d \
  --name greenhaven-backend \
  -p 80:80 \
  --restart unless-stopped \
  greenhaven-backend:latest

# 4️⃣ Show running container status
echo "✅ Deployment complete. Current running containers:"
docker ps