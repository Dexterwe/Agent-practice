# Vue Agent 任务页

运行方式见项目根目录 README。这个页面复用已有 Python API，没有在浏览器中实现模型或工具循环。

## 先看这三个文件

1. `src/api.js`：`createAgentClient()` 封装 HTTP；`parseApproval()` 解析待审批的 `answer`。
2. `src/task.js`：`submit()` 创建任务，`decide()` 恢复任务，`perform()` 统一处理执行中、返回和异常状态。
3. `src/App.vue`：把状态映射成回答、统计、差异和审批按钮。

## 一次文件修改的交互

```text
提交任务
  → submit() 生成 thread_id
  → POST /api/tasks
  → Vite 转发 POST /tasks
  → Python 执行 LangGraph
  → interrupt 暂停，API 返回 waiting_approval
  → 页面解析 answer，展示 changes 中的 path、diff

用户同意 / 拒绝
  → decide(true / false)
  → POST /api/tasks/resume（原 thread_id + approved 布尔值）
  → Python 按 thread_id 加载检查点并恢复图
  → API 返回新的 status
  → 可能再次等待审批，也可能返回回答或请求上限
```

例如创建任务发送：

```json
{ "task": "修改指定文件", "thread_id": "页面生成的 UUID" }
```

恢复发送：

```json
{ "thread_id": "与创建时相同的 UUID", "approved": true }
```

前端不用把整个 messages 列表重新发送给后端。后端检查点保存对话和执行状态，ID 将本次审批决定关联到之前暂停的任务。

“修改代码”预设明确要求调用 `replace_text` 发起申请。主图每次调用模型时也发送系统指令，说明应用负责预览和审批。`preview_replace` 本身只返回差异；模型在文本中说“请审批”也不会产生待审批状态。页面根据后端的 `waiting_approval` 显示按钮，不从回答文字猜测是否需要写入。系统指令用于引导模型选对工具，实际写入边界仍由图节点控制。

## 两类状态

`state.phase` 是前端交互状态：

| phase | 页面行为 |
|---|---|
| idle | 可编辑并提交新任务 |
| running | 请求进行中，禁止重复提交和重复审批 |
| waiting | 展示差异，允许同意或拒绝 |
| done | 已收到非待审批的业务结果，可创建新任务 |
| uncertain | 请求异常或刷新前尚未收到结果，保留 ID，不自动重发 |

`state.result.status` 则来自后端，例如 `end_turn`、`waiting_approval`、`request_limit`。HTTP 200 不代表任务完成，需要继续判断这个字段。前端 `done` 只表示本次交互已有返回，不保证任务目标成功完成。

`waiting_approval` 的 `answer` 是 JSON 字符串，需要额外 `JSON.parse()`。解析失败时页面不提供审批按钮，保留原始响应，供检查接口。不要在不理解预览内容时直接同意。

## 统计与刷新

- `elapsed_ms`：这一次创建或恢复请求的执行耗时，不含等待用户审批的时间。
- `model_requests`、`tool_calls`：当前任务累计值，恢复后不清零。
- `sessionStorage`：只在当前标签页保留任务、回答、预览和 ID，不保存模型凭据。点击“新任务”清除页面记录，不会取消后端任务。
- 当前没有服务端状态查询接口；执行中刷新后，页面不能凭本地记录断言任务是否完成，因此显示“结果待确认”。

## 本地验证

`npm test` 使用 Node.js 内置测试运行器和模拟接口，覆盖请求参数、审批解析、重复提交、连续审批、刷新恢复和网络异常。`npm run build` 检查 Vue 模板与打包。

开发代理默认指向 `http://127.0.0.1:8000`。需要接入自己编写的模拟 HTTP 服务时，可以显式启动：

```bash
AGENT_API_TARGET=http://127.0.0.1:8011 npm run dev
```

这个变量只修改 Vite 的服务端代理目标。恢复正常演示时停止该进程，重新执行普通的 `npm run dev`。
