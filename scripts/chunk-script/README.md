# 文档切割脚本

统一入口 `main.py`，通过修改顶部配置切换切割类型。

路径约定：

| 类型 | 目录 |
|------|------|
| 源文件（docx / xlsx） | `agent-server/data/docs/` |
| 切割结果 JSON | `agent-server/data/json/` |

输出格式：

```json
[
  {
    "chunk_no": 1,
    "title": "标题/问题",
    "content": "完整文本块"
  }
]
```

## 切割类型

| CHUNK_TYPE | 说明 | 输入 |
|------------|------|------|
| `question` | 按问题切割（行尾带 `？`/`?`） | `.docx` |
| `title` | 按大标题切割（如 `一.`、`二、`） | `.docx` |
| `xls` | Excel 按行切割（第 1 列标题，第 2 列正文） | `.xlsx` / `.xlsm` |

## 依赖

```bash
pip install python-docx openpyxl
```

## 用法

1. 把源文件放到 `agent-server/data/docs/`
2. 打开 `main.py`，改这两处：

```python
CHUNK_TYPE = "question"       # question / title / xls
INPUT_NAME = "你的文件.docx"   # data/docs/ 下的文件名
```

3. 运行：

```bash
cd agent-server/scripts/chunk-script
python main.py
```

结果写到 `agent-server/data/json/你的文件切割结果.json`。
