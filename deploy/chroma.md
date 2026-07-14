# Chroma Docker 部署

用 Docker 命令拉取并启动本地 Chroma，供 `agent-server` 连接。

## 拉取镜像

```bash
docker pull chromadb/chroma:latest
```

指定稳定版：

```bash
docker pull chromadb/chroma:1.5.9
```

## 启动

```bash
docker run -d \
  --name chromadb \
  --restart unless-stopped \
  -p 8000:8000 \
  chromadb/chroma:latest
```


