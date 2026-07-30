# agent-server

可以首先通过pycharm创建一个poetry的环境，用来管理py项目

## 一.启动流程

### 1.1 poetry

在此之前，首先要了解到我们是如何管理python包的，这里才用的是poetry来管理包，以及通过它来下载对应的内容

下载依赖
```cmd
poetry install
```

### 1.2 env

在项目中你可以看到 .env.example这个文件，首先你需要在根目录创建env文件，把example的内容复制进去。
后续在项目启动的时候，会优先读取env环境变量里面的数据，而不是在config.py的默认设置。