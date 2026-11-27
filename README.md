# Python Agent：本地代码工具与 RAG 知识问答

基于 Python、Anthropic 兼容 Messages API、LangGraph 和 FastAPI 的本地学习项目。Agent 根据任务请求工具，读取和搜索项目文件、预览文本替换、等待审批后写入文件，并检索本地知识文档辅助回答。

可以通过 Vue 任务页或 FastAPI 交互式 API 文档操作。后端主要实现在 `practice/`，前端在 `web/`；根目录的 `demo.py`、`local_tools.py` 是早期的独立工具练习。

## 已实现功能

- **模型与工具循环**：执行模型请求的工具，用匹配的 `tool_use_id` 返回结果，直到回答完成或达到请求上限。
- **LangGraph 状态管理**：使用节点、条件边和 SQLite 检查点管理任务，支持中断与恢复。
- **文件修改审批**：先预览差异，确认后检查文件指纹再写入，避免覆盖预览后已变化的内容。
- **RAG 问答**：加载多篇 Markdown 文档、切分，用本地 BGE 模型生成向量，将正文、来源和向量持久化到 Chroma。
- **索引同步与评估**：全量构建当前文档的向量，清理过期片段；使用固定问题检查检索结果。
- **执行统计**：返回本次执行耗时、当前任务累计模型请求轮数和模型工具调用请求数量。
- **Vue 任务页**：提交任务、展示回答和统计、查看差异、同意或拒绝后恢复同一任务。

| 工具 | 作用 |
|---|---|
| `list_files` | 列出目录的直接子文件和子目录，不递归遍历 |
| `read_file` | 读取 UTF-8 文本文件的指定行，返回行号和正文 |
| `search_code` | 使用 ripgrep 按字面匹配关键词，返回文件、行号和命中行 |
| `preview_replace` | 预览一处文本替换的差异 |
| `replace_text` | 替换一处原文；在主 Agent 流程中经过预览、审批和文件指纹检查 |
| `run_tests` | 执行 `practice/` 下的 `test_*.py`，返回退出码和输出，超时为 30 秒 |
| `search_knowledge` | 从 Chroma 检索片段，返回正文、来源、起始位置和相似度 |

## 主要文件

```text
python-anthropic/
├── README.md
├── requirements.txt
├── demo.py                         # 早期命令行练习
├── local_tools.py                  # 早期只读工具
├── web/                            # Vue 3 + JavaScript + Vite 任务页
│   ├── src/App.vue                 # 回答、统计与审批差异展示
│   ├── src/task.js                 # 任务状态、新任务与审批恢复
│   ├── src/api.js                  # 两个接口与审批 JSON 解析
│   └── vite.config.js              # 开发代理
└── practice/
    ├── api.py                      # 接口、响应模型、执行计时
    ├── graph_agent.py              # 图节点、路由、审批、检查点
    ├── agent.py                    # 工具 Schema 和早期手写 Agent 循环
    ├── executor.py                 # 工具分发
    ├── paths.py                    # 路径解析与根目录边界检查
    ├── replace_approval.py         # 早期独立审批练习
    └── RAG/
        ├── rag_demo.py             # 文档加载、切分与内存检索教学实现
        ├── index_knowledge.py      # 构建并同步 Chroma 索引
        ├── chroma_search.py        # 当前 Agent 的持久化检索入口
        ├── eval_retrieval.py       # 固定问题的检索评估
        └── knowledge/
            ├── agent_workflow.md
            └── tool_usage.md
```

运行后会生成 `practice/agent_checkpoints.sqlite` 和 `practice/RAG/chroma_db/`。前者保存 Agent 执行状态，后者保存知识片段和向量。

## 安装与启动

以下命令均在项目根目录执行。当前使用 Python 3.12，主要依赖版本记录在 `requirements.txt`。

### 1. 准备环境

安装 [uv](https://docs.astral.sh/uv/getting-started/installation/)，首次运行时创建虚拟环境并安装依赖：

```bash
uv venv --python 3.12
uv pip install --python .venv/bin/python -r requirements.txt
```

已有可用虚拟环境时直接安装依赖即可。后续命令显式使用 `.venv/bin/python`，无需依赖激活状态或全局 `python` 命令。

代码搜索另外依赖系统命令 `rg`（ripgrep）。macOS 可通过 Homebrew 安装：

```bash
brew install ripgrep
rg --version
```

依赖清单固定了主要应用依赖的版本，间接依赖仍由安装工具解析；它不是包含全部间接依赖的完整锁文件。

### 2. 配置模型接口

在项目根目录创建 `.env`，按实际服务替换占位内容：

```dotenv
API_KEY=your_token
BASE_URL=https://your-gateway.example
MODEL=your_model_name
```

- `API_KEY`：模型服务的访问令牌。
- `BASE_URL`：服务商提供的 Anthropic 兼容接口基础地址。
- `MODEL`：该服务实际可用的模型名称。

当前客户端使用 `auth_token=os.environ["API_KEY"]`，即 Bearer 授权。配置应与所用服务的地址、模型名称和鉴权方式一致。真实令牌只放在本地配置中。

### 3. 构建知识索引

```bash
.venv/bin/python -B practice/RAG/index_knowledge.py
```

脚本读取 `practice/RAG/knowledge/` 中直接包含的 `.md` 文件，分别创建文档、切分并生成向量，写入 Chroma 的 `project_knowledge` 集合。

Embedding 使用本地 CPU 模型 `BAAI/bge-small-zh-v1.5`，每个片段对应 512 维向量。首次加载需要联网下载模型文件，后续通常复用本地模型缓存。构建索引不调用在线回答接口。

当前两篇示例文档在已有切分设置下生成 6 个片段；文档变化后数量可能不同。

### 4. 启动 API

```bash
.venv/bin/python -m uvicorn api:app --app-dir practice --reload
```

打开 [交互式 API 文档](http://127.0.0.1:8000/docs)，使用 `POST /tasks` 提交任务。API 默认监听本机的 8000 端口。

### 5. 启动 Vue 页面

后端保持运行，另开终端：

```bash
cd web
npm ci
npm run dev
```

需要 Vite 支持的 Node.js 版本：20.19.x 或更高的 20.x，或 22.12.0 及之后版本；本机已使用 Node.js 24 验证。首次启动前安装依赖，已有依赖时可直接 `npm run dev`。

打开 [Agent 任务工作台](http://127.0.0.1:5173)。示例按钮只填入任务，点击“提交任务”后才会调用真实后端和模型。

浏览器请求 `/api/tasks`、`/api/tasks/resume`，Vite 去掉 `/api` 后转发到 `http://127.0.0.1:8000`，因此开发时无需另加 CORS。模型访问令牌仍由 Python 后端读取，前端不配置令牌。

页面为每个独立任务生成新的 UUID。等待审批时显示文件差异，点击“同意并继续”或“拒绝并继续”会携带原任务 ID 恢复。当前标签页使用 `sessionStorage` 保留已收到的任务与结果，刷新后可继续处理已知审批；这不等于向服务端查询最新状态。执行中刷新或发生请求异常时不会自动重发，以免重复操作。当前没有取消、状态查询或流式进度接口，工具执行日志在后端终端查看。

前端构建与流程测试（不会调用在线模型）：

```bash
cd web # 已在 web 目录时跳过
npm test
npm run build
```

`dist/` 是构建产物。正式部署时还需要为 `/api` 配置反向代理；Vite 的开发代理不会自动写入静态文件。更详细的前后端交互见 [web/README.md](web/README.md)。

### 6. 检查本地检索

下面两条命令只进行本地检索，不调用在线回答模型：

```bash
.venv/bin/python -B practice/RAG/chroma_search.py
.venv/bin/python -B practice/RAG/eval_retrieval.py
```

## 演示：根据知识文档回答问题

通过 `POST /tasks` 提交：

```json
{
  "task": "请使用 search_knowledge 查询：恢复审批会重置请求次数吗？根据资料简要回答，并注明来源。",
  "thread_id": "readme-rag-demo-01"
}
```

以下是一次已运行请求的简化示例：回答已压缩，耗时与计数来自该次真实运行。实际调用路径和耗时会随请求变化。

```json
{
  "status": "end_turn",
  "answer": "恢复审批不会重置 request_count。来源：practice/RAG/knowledge/agent_workflow.md",
  "elapsed_ms": 6722.1742500551045,
  "model_requests": 2,
  "tool_calls": 1
}
```

| 字段 | 含义 |
|---|---|
| `status` | Agent 的业务执行状态 |
| `answer` | 文本回答；等待审批时是包含预览信息的 JSON 字符串 |
| `elapsed_ms` | 本次 API 调用中 Agent 函数的执行耗时，单位毫秒，包含模型请求、工具执行和状态处理等 |
| `model_requests` | 当前任务累计调用模型的轮数，恢复审批后继续累计 |
| `tool_calls` | 当前任务累计收到的模型 `tool_use` 块数量；一轮可以请求多个工具 |

一次替换在内部经过预览和写入，仍计为一次模型工具调用请求。工具返回错误时，该次请求也已经发生。耗时按当前请求单独计算，不包含用户等待审批的时间；两项累计计数则保存在任务状态中。

## 文件修改与审批恢复

1. 使用 `POST /tasks` 提交修改任务，为独立任务选择新的 `thread_id`。
2. 模型请求 `replace_text` 后，程序先预览差异，保存替换参数和文件指纹，在 `review_changes` 节点暂停。
3. 收到 `waiting_approval` 时，解析 `answer` 中的 JSON 字符串查看变更。
4. 通过 `POST /tasks/resume`，使用同一个 `thread_id` 表达决定：

```json
{
  "thread_id": "与等待审批任务相同的 thread_id",
  "approved": true
}
```

`approved` 必须是 JSON 布尔值。`true` 同意，`false` 拒绝。恢复时需要使用相同的检查点数据库。恢复后可能产生下一次待审批修改，需要按返回状态继续处理。

写入前会检查文件指纹；与预览时不同则拒绝写入，并把错误作为工具结果回传模型。拒绝审批也作为工具结果回传，由模型继续处理。

默认每个任务最多请求模型 10 轮，审批恢复不会重置计数。最后一轮工具操作完成后若已无请求预算，可能返回 `request_limit`：这表示尚未获得最终回答，并不直接表示文件写入失败。

| 业务 `status` | 含义 |
|---|---|
| `end_turn` | 模型结束并返回回答，不代表所有工具操作一定成功 |
| `waiting_approval` | 图暂停，等待用户决定文件修改 |
| `request_limit` | 达到模型请求轮数上限，尚未获得最终回答 |
| `stopped` | 模型因其他原因停止，例如输出达到 token 上限 |
| `invalid_task` | Agent 拒绝空白任务 |

请求参数校验失败返回 HTTP 422；同一会话存在未完成任务或恢复状态不符合要求时返回 HTTP 409；接口捕获到模型 SDK 的 `APIError` 时返回 HTTP 502。

`/approvals` 和 `/approvals/resume` 是早期独立审批练习，使用另一个检查点数据库；主 Agent 的审批使用 `/tasks/resume`。早期审批接口未提供执行统计，相关可选字段会返回 `null`。

## 修改知识文档后同步索引

Markdown 是知识来源，Chroma 是由文档生成的检索数据。修改或删除文档后，主动运行：

```bash
.venv/bin/python -B practice/RAG/index_knowledge.py
.venv/bin/python -B practice/RAG/eval_retrieval.py
```

构建脚本重新生成当前文档的全部向量，按“来源路径 + 片段起始位置”更新或插入记录，再清理过期 ID：

```text
过期 ID = 数据库已有 ID − 当前文档片段 ID
```

这是全量构建与差集清理，尚未按文件变更增量计算 Embedding。知识目录为空时，当前构建函数会报错，不会自动清空全部已有记录。

**只重启 API 不会扫描 Markdown 或同步索引。** 查询代码打开已保存的集合，仅为问题生成新向量。构建与查询使用同一个 Embedding 模型。

## 评估与测试

```bash
.venv/bin/python -B practice/RAG/eval_retrieval.py
```

当前评估包含 3 个已知答案的问题，用“预期来源 + 原文短语”标记目标片段。已验证基线为 `Hit@2 = 3/3 = 100%`，三个目标片段均排在第一名。这只代表当前小样本的检索表现，不代表所有问题或最终回答都正确。

固定 Top-K 返回排名最高的候选，不保证每个片段都有用。相似度不是答案正确率；资料不足时，回答应说明本次检索资料未提供答案。

运行 `practice/` 中的单元测试：

```bash
.venv/bin/python -B -m unittest discover -s practice -p 'test_*.py' -v
```

## 当前范围

- API 中的文件工具默认以本项目根目录为访问根目录。路径检查是应用层边界，不是操作系统沙箱。
- 当前服务与 Vue 页面用于本地学习和演示，尚未提供用户鉴权。
- 新统计字段不会自动补算旧检查点中缺失的历史工具次数，验证指标时使用新的任务 `thread_id`。
- 模型轮数统计应用对模型接口的调用轮数，不单独统计 SDK 内部 HTTP 重试；项目尚未汇总 token 用量和费用。

## 早期只读工具练习

根目录的练习保留了独立入口：

```bash
.venv/bin/python -B demo.py . list_files '{}'
.venv/bin/python -B -m unittest -v test_local_tools
```

它们用于学习项目根目录校验、工具分发和只读文件操作。当前 API、LangGraph、审批和 RAG 的行为以上述 `practice/` 说明为准。
