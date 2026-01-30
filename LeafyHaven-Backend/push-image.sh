

aws ecr get-login-password --region ap-southeast-2 | docker login --username AWS --password-stdin 312019940546.dkr.ecr.ap-southeast-2.amazonaws.com

docker buildx build --platform linux/amd64 -t greenhaven --load .

docker tag greenhaven:latest 312019940546.dkr.ecr.ap-southeast-2.amazonaws.com/greenhaven:latest

docker push 312019940546.dkr.ecr.ap-southeast-2.amazonaws.com/greenhaven:latest


aws ecs update-service \
  --region ap-southeast-2 \
  --cluster greenhaven-BE \
  --service greenhaven-BE-rooftop-service-opcc22o2 \
  --force-new-deployment