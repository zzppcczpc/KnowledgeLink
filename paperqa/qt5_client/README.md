# PaperQA Qt5 客户端

基于 Qt5 的 PaperQA 桌面客户端应用。

## 开发环境

- Qt 5.14.2
- Qt Creator
- MinGW 32-bit

## 项目结构

```
qt5_client/
├── PaperQA.pro          # Qt 项目文件
├── main.cpp             # 主程序入口
├── mainwindow.h         # 主窗口头文件
├── mainwindow.cpp       # 主窗口实现
├── mainwindow.ui        # 主窗口界面设计
├── apiclient.h          # API 客户端头文件
├── apiclient.cpp        # API 客户端实现
├── resources.qrc        # 资源文件
└── README.md            # 说明文档
```

## 功能特性

### 📄 论文管理
- 上传 PDF 论文（支持手动输入标题、作者、年份）
- 查看论文列表
- 编辑论文信息
- 删除论文

### 📝 笔记管理
- 自动生成笔记草稿
- 读取已有笔记
- 编辑笔记内容
- 保存/更新笔记
- 删除笔记

### 💬 智能对话
- 基于 Agent 的智能问答
- 多轮对话支持
- 自动调用工具（语义检索、跨论文对比、新论文速读等）

### 🔍 语义检索
- 模糊关键词检索
- 返回相关笔记片段和来源论文
- 可调整返回结果数量

## 编译和运行

### 使用 Qt Creator

1. 打开 Qt Creator
2. 选择 "文件" -> "打开文件或项目"
3. 选择 `PaperQA.pro` 文件
4. 配置编译套件（Desktop Qt 5.14.2 MinGW 32-bit）
5. 点击"构建"按钮编译项目
6. 点击"运行"按钮启动应用

### 命令行编译

```bash
cd qt5_client
qmake PaperQA.pro
mingw32-make
```

## 使用说明

### 1. 启动后端服务

在使用客户端前，需要先启动 FastAPI 后端服务：

```bash
cd backend
python run.py
```

后端服务默认运行在 `http://localhost:8000`

### 2. 使用客户端

#### 上传论文
1. 切换到"📄 论文管理"标签页
2. 点击"选择文件"按钮选择 PDF 文件
3. （可选）填写论文标题、作者、年份
4. 点击"上传论文"按钮

#### 生成笔记
1. 切换到"📝 笔记管理"标签页
2. 输入论文 ID
3. 点击"生成笔记草稿"按钮
4. 编辑笔记内容
5. 点击"保存笔记"按钮

#### 智能对话
1. 切换到"💬 智能对话"标签页
2. 在输入框中输入问题
3. 点击"发送"按钮
4. Agent 会自动调用合适的工具回答问题

#### 语义检索
1. 切换到"🔍 语义检索"标签页
2. 输入搜索关键词
3. 设置返回结果数量
4. 点击"开始检索"按钮

## API 接口

客户端通过 HTTP 请求与后端 FastAPI 服务通信，支持以下接口：

- `POST /api/papers/upload` - 上传论文
- `GET /api/papers/` - 获取论文列表
- `GET /api/papers/{id}` - 获取论文详情
- `PUT /api/papers/{id}` - 更新论文信息
- `DELETE /api/papers/{id}` - 删除论文
- `POST /api/notes/{id}/generate` - 生成笔记
- `GET /api/notes/{id}` - 获取笔记
- `POST /api/notes/{id}` - 保存笔记
- `PUT /api/notes/{id}` - 更新笔记
- `DELETE /api/notes/{id}` - 删除笔记
- `POST /api/chat` - 智能对话
- `POST /api/search` - 语义检索

## 技术栈

- **Qt 5.14.2** - GUI 框架
- **QNetworkAccessManager** - HTTP 网络请求
- **QJson** - JSON 数据处理
- **Qt Widgets** - 界面组件

## 注意事项

1. 确保后端服务已启动并运行在 `http://localhost:8000`
2. 上传的 PDF 文件会被保存到后端的 `data/papers/` 目录
3. 生成的笔记会被保存到后端的 `data/notes/` 目录
4. 删除操作不可恢复，请谨慎操作

## 开发计划

- [ ] 添加配置界面（设置后端 API 地址）
- [ ] 添加论文阅读器（PDF 预览）
- [ ] 添加笔记导出功能
- [ ] 添加对话历史保存
- [ ] 优化界面样式和用户体验
