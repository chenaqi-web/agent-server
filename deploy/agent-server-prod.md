# Agent Server 生产部署

本文档适用于阿里云 Ubuntu 服务器，使用独立 Docker 容器部署 `agent-server`，不加入 Docker Compose。

## 前置条件

- 已安装 Docker
- 已存在 Docker 网络 `chenaqi-net`
- Chroma 容器已加入该网络，并且容器名或网络别名为 `chroma`
- 项目目录：`~/chenaqiweb/backend/agent-server`

## 构建镜像

```bash
cd ~/newweb/agent-server
docker build -f deploy/Dockerfile -t renai-agent-server:prod .
```

## 启动容器

```bash
docker run -d \
  --name agent-server \
  --network chenaqi-net \
  --env-file .env \
  -p 8080:8080 \
  --restart unless-stopped \
  renai-agent-server:prod
```

## 更新部署

```bash
cd ~/chenaqiweb/backend/agent-server
docker build -f deploy/Dockerfile -t renai-agent-server:prod .
docker rm -f agent-server
docker run -d \
  --name agent-server \
  --network chenaqi-net \
  --env-file .env \
  -p 8080:8080 \
  --restart unless-stopped \
  renai-agent-server:prod
```

删除旧容器不会删除镜像或项目数据；向量数据保存在 Chroma 容器配置的持久化目录中。
