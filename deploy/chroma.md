# Chroma Docker 部署指南

本文档说明如何在本地用 Docker 部署 Chroma，供 `agent-server` 连接使用。

## 最新版本

| 类型 | 镜像标签 | 说明 |
|------|----------|------|
| 最新稳定版（推荐） | `chromadb/chroma:1.5.9` | 当前最新正式 release |
| 滚动最新 | `chromadb/chroma:latest` | 始终指向最新镜像，生产环境不建议用 |

> 开发版（如 `1.5.10.dev*`）更新频繁，仅建议在测试环境使用。

---

## 1. 拉取镜像

**拉取最新稳定版（推荐）：**

```bash
docker pull chromadb/chroma:1.5.9
```

**拉取 Docker Hub 上的 latest：**

```bash
docker pull chromadb/chroma:latest
```

---

## 2. 启动 Chroma

在 `agent-server/deploy` 目录下执行：

```bash
cd /Applications/cenbo/agent-server/deploy

# 创建数据持久化目录
mkdir -p chroma-data

# 启动 Chroma（后台运行）
docker run -d \
  --name chromadb \
  --restart unless-stopped \
  -p 8000:8000 \
  -v "$(pwd)/chroma-data:/data" \
  chromadb/chroma:1.5.9
```

参数说明：

| 参数 | 含义 |
|------|------|
| `-d` | 后台运行 |
| `--name chromadb` | 容器名称，方便管理 |
| `--restart unless-stopped` | 开机自启（Docker 启动后自动拉起） |
| `-p 8000:8000` | 映射端口，本机 `8000` → 容器 `8000` |
| `-v ./chroma-data:/data` | 数据持久化到本地目录，删容器不丢数据 |

---

## 3. 使用 Docker Compose（可选）

```bash
cd /Applications/cenbo/agent-server/deploy
docker compose -f docker-compose.chroma.yml up -d
```

停止：

```bash
docker compose -f docker-compose.chroma.yml down
```

---

## 4. 验证服务

```bash
# 查看容器状态
docker ps | grep chromadb

# 健康检查
curl http://127.0.0.1:8000/api/v2/heartbeat
```

返回 JSON 即表示 Chroma 已正常运行。

---

## 5. 连接 agent-server

确保 `agent-server` 的 `.env` 配置如下：

```env
CHROMA_MODE=http
CHROMA_HOST=127.0.0.1
CHROMA_PORT=8000
CHROMA_TENANT=default_tenant
CHROMA_DATABASE=default_database
```

然后启动 agent-server（**注意端口冲突**，见下方说明）：

```bash
cd /Applications/cenbo/agent-server
poetry install --no-root
PYTHONPATH=. poetry run python app/main.py
```

---

## 6. 端口冲突说明

Chroma 和 agent-server 默认都使用 `8000` 端口，不能同时占用。

推荐方案：

| 服务 | 端口 |
|------|------|
| Chroma | `8000` |
| agent-server | `8080` |

在 `agent-server/.env` 中修改：

```env
PORT=8080
```

---

## 7. 常用管理命令

```bash
# 查看日志
docker logs -f chromadb

# 停止
docker stop chromadb

# 启动（已创建的容器）
docker start chromadb

# 删除容器（数据在 chroma-data 目录，不会丢）
docker rm -f chromadb

# 升级到新版本
docker pull chromadb/chroma:1.5.9
docker rm -f chromadb
docker run -d \
  --name chromadb \
  --restart unless-stopped \
  -p 8000:8000 \
  -v "$(pwd)/chroma-data:/data" \
  chromadb/chroma:1.5.9
```

---

## 8. 参考链接

- [Chroma 官方 Docker 文档](https://docs.trychroma.com/guides/deploy/docker)
- [Docker Hub - chromadb/chroma](https://hub.docker.com/r/chromadb/chroma/tags)
- [GitHub Releases](https://github.com/chroma-core/chroma/releases)
