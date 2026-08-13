# Agent Server 生产部署

本文档适用于阿里云 Ubuntu 服务器，使用独立 Docker 容器部署 `agent-server`，不加入 Docker Compose。

## 前置条件

- 已安装 Docker
- 已存在 Docker 网络 `chenaqi-net`
- Chroma 容器已加入该网络，并且容器名或网络别名为 `chroma`
- 项目目录：`~/chenaqiweb/backend/agent-server`

检查网络和 Chroma：

```bash
docker network inspect chenaqi-net
docker ps
```

如果网络尚未创建：

```bash
docker network create chenaqi-net
```

## 配置 `.env`

在 `agent-server` 项目根目录创建或修改 `.env`：

```env
CHROMA_MODE=http
CHROMA_HOST=chroma
CHROMA_PORT=8000
CHROMA_TENANT=default_tenant
CHROMA_DATABASE=default_database
CHROMA_AUTH_TOKEN=替换为实际的Chroma认证Token
DEBUG=false
```

`CHROMA_AUTH_TOKEN` 必须与 Chroma 容器的认证凭据一致。不要把 `.env` 提交到代码仓库。

## 构建镜像

```bash
cd ~/chenaqiweb/backend/agent-server
docker build -f deploy/Dockerfile -t renai-agent-server:prod .
```

## 启动容器

```bash
docker run -d \
  --name agent-server \
  --network chenaqi-net \
  --env-file .env \
  -p 127.0.0.1:8080:8080 \
  --restart unless-stopped \
  renai-agent-server:prod
```

这里仅绑定到服务器本机的 `8080` 端口。与 `agent-server` 同在 `chenaqi-net` 的其他容器，应使用以下地址访问：

```text
http://agent-server:8080/api/v1
```

如果确实需要从公网直接访问，可将端口参数改为：

```bash
-p 8080:8080
```

同时在阿里云安全组和 Ubuntu 防火墙中放行 TCP `8080`。除非必要，不建议直接暴露公网。

## 查看状态和日志

```bash
docker ps --filter name=agent-server
docker logs -f agent-server
```

确认容器已加入网络：

```bash
docker inspect agent-server --format '{{json .NetworkSettings.Networks}}'
```

## 验证 Chroma 连接

```bash
docker exec agent-server python -c \
  "from app.infras.vector.chroma_client import ChromaClient; print(ChromaClient().get_client().heartbeat())"
```

如果出现鉴权错误，检查 `.env` 中的 `CHROMA_AUTH_TOKEN`；如果出现连接错误，检查 `CHROMA_HOST` 是否为 `chroma`，以及 Chroma 是否加入了 `chenaqi-net`。

## 更新部署

```bash
cd ~/chenaqiweb/backend/agent-server
docker build -f deploy/Dockerfile -t renai-agent-server:prod .
docker rm -f agent-server
docker run -d \
  --name agent-server \
  --network chenaqi-net \
  --env-file .env \
  -p 127.0.0.1:8080:8080 \
  --restart unless-stopped \
  renai-agent-server:prod
```

删除旧容器不会删除镜像或项目数据；向量数据保存在 Chroma 容器配置的持久化目录中。
