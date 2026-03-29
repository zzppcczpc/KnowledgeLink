# PaperQA Backend

学术知识管理系统后端服务

## 功能特性

- **论文管理**：上传 PDF、自动提取元数据、生成摘要
- **笔记管理**：自动生成笔记草稿、保存和更新笔记
- **语义检索**：基于 ChromaDB 的向量检索
- **智能对话**：基于 Qwen3 Function Calling 的 Agent 多工具调用
- **跨论文对比分析**：自动对比多篇论文的研究方法、创新点、实验结果等
- **对话历史**：持久化保存每次问答

## 技术栈

- **Web 框架**：FastAPI
- **数据库**：SQLite + SQLAlchemy
- **向量数据库**：ChromaDB
- **大模型**：Qwen3-max（阿里云百炼）
- **Embedding**：text-embedding-v3（阿里云百炼）
- **PDF 解析**：PyMuPDF

## 安装

```bash
cd backend
pip install -r requirements.txt
```

## 配置

在 `backend/.env` 文件中配置 API Key：

```
API_KEY=your_api_key_here
```

## 运行

```bash
python run.py
```

服务将在 http://localhost:8000 启动

## API 文档

启动后访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 主要 API 端点

### 论文管理
- `POST /api/papers/upload` - 上传论文
- `GET /api/papers/` - 获取论文列表
- `GET /api/papers/{paper_id}` - 获取论文详情
- `DELETE /api/papers/{paper_id}` - 删除论文

### 笔记管理
- `POST /api/notes/generate` - 生成笔记草稿
- `POST /api/notes/{paper_id}/save` - 保存笔记
- `GET /api/notes/{paper_id}` - 获取笔记
- `PUT /api/notes/{paper_id}` - 更新笔记

### 对话
- `POST /api/chat/` - 发送消息
- `GET /api/chat/history/{session_id}` - 获取对话历史
- `DELETE /api/chat/history/{session_id}` - 清除对话历史

### 检索
- `POST /api/search/` - 语义检索

### 对比分析
- `POST /api/compare/` - 跨论文对比分析

## 项目结构

```
backend/
├── app/
│   ├── api/              # API 路由
│   ├── models/           # 数据模型
│   ├── services/         # 业务逻辑
│   ├── tools/            # Agent 工具
│   ├── config.py         # 配置
│   └── main.py           # FastAPI 入口
├── data/                 # 数据存储
│   ├── papers/          # PDF 文件
│   ├── notes/           # 笔记文件
│   ├── chroma_db/       # 向量数据库
│   └── paperqa.db       # SQLite 数据库
├── requirements.txt
├── run.py
└── .env
```

## Agent 工具

系统内置以下工具供 Agent 调用：

1. **semantic_search** - 语义检索笔记
2. **read_note** - 读取完整笔记
3. **get_paper_metadata** - 获取论文元数据
4. **list_all_papers** - 列出所有论文
5. **compare_papers** - 跨论文对比分析

## 使用流程

1. 上传 PDF 论文
2. 系统自动生成摘要
3. 生成笔记草稿（可选）
4. 用户确认/修改后保存笔记
5. 笔记自动向量化并建立索引
6. 通过对话接口进行语义检索和问答
