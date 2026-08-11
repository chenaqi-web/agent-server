# Agent Server 本地容器部署

agent-server 使用 Chroma 作为向量数据库，不使用 MySQL 或 Redis。请在 `agent-server` 目录中执行以下命令。

## 1. 创建共享网络

```powershell
docker network create renai-local
```

如果已经为 core-server 创建过该网络，Docker 会提示网络已存在，继续执行下一条命令即可。

## 2. 接入或启动 Chroma

如果已有 Chroma 容器，将它接入共享网络并设置 `chroma` 别名：

```powershell
docker network connect --alias chroma renai-local <CHROMA_CONTAINER_NAME>
```

如果还未启动 Chroma，则单独启动：

```powershell
docker run -d `
  --name chromadb `
  --network renai-local `
  --network-alias chroma `
  -p 8000:8000 `
  --restart unless-stopped `
  chromadb/chroma:1.5.9
```

## 3. 构建并运行 Agent Server

```powershell
docker build -f deploy/Dockerfile -t renai-agent-server:local .

docker run -d `
  --name renai-agent-server `
  --network renai-local `
  -p 8080:8080 `
  -e CHROMA_MODE=http `
  -e CHROMA_HOST=chroma `
  -e CHROMA_PORT=8000 `
  --restart unless-stopped `
  renai-agent-server:local

docker logs -f renai-agent-server
```

将 `<CHROMA_CONTAINER_NAME>` 替换为 `docker ps` 查询到的容器名称。
