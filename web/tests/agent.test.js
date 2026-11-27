import assert from 'node:assert/strict'
import test from 'node:test'
import { createAgentClient, parseApproval } from '../src/api.js'
import { createTaskController } from '../src/task.js'

const result = (status, answer = '回答') => ({ status, answer, elapsed_ms: 1200, model_requests: 2, tool_calls: 1 })
const approval = result('waiting_approval', JSON.stringify({ question: '是否同意？', changes: [{ path: 'demo.py', diff: '-hello\n+你好' }] }))

test('创建与恢复使用对应接口、同一任务 ID 和布尔值', async () => {
  const calls = []
  const client = createAgentClient(async (url, options) => {
    calls.push([url, JSON.parse(options.body)])
    return new Response(JSON.stringify(result('end_turn')), { status: 200 })
  })
  await client.create('读取文件', 'task-1')
  await client.resume('task-1', false)
  assert.deepEqual(calls, [
    ['/api/tasks', { task: '读取文件', thread_id: 'task-1' }],
    ['/api/tasks/resume', { thread_id: 'task-1', approved: false }],
  ])
})

test('区分 HTTP 错误、无效响应和无效审批数据', async () => {
  const client = createAgentClient(async () => new Response(JSON.stringify({ detail: [{ loc: ['body', 'task'], msg: '不能为空' }] }), { status: 422 }))
  await assert.rejects(client.create('', 'id'), /HTTP 422.*task.*不能为空/)
  const invalid = createAgentClient(async () => new Response('<html>error</html>', { status: 502 }))
  await assert.rejects(invalid.create('task', 'id'), /HTTP 502/)
  assert.equal(parseApproval(approval).changes.length, 1)
  assert.throws(() => parseApproval(result('waiting_approval', '{}')), /审批/)
  assert.throws(() => parseApproval(result('waiting_approval', 'not json')), /审批/)
})

test('等待审批时阻止新任务，恢复后可再次审批，所有恢复沿用 ID', async () => {
  const calls = []
  const state = {}
  const controller = createTaskController(state, {
    client: {
      create: async (...args) => { calls.push(['create', ...args]); return approval },
      resume: async (...args) => { calls.push(['resume', ...args]); return calls.length === 2 ? approval : result('end_turn') },
    },
    makeId: () => 'stable-id',
  })
  await controller.submit('修改文件')
  await controller.submit('不能覆盖')
  assert.equal(calls.length, 1)
  assert.equal(state.task, '修改文件')
  await controller.decide(true)
  assert.equal(state.phase, 'waiting')
  await controller.decide(false)
  assert.equal(state.phase, 'done')
  assert.deepEqual(calls.slice(1), [['resume', 'stable-id', true], ['resume', 'stable-id', false]])
})

test('执行中阻止双击提交；刷新不自动重放，保留不确定任务 ID', async () => {
  let finish
  let count = 0
  let saved
  const storage = { getItem: () => saved ?? null, setItem: (_, value) => { saved = value }, removeItem: () => { saved = null } }
  const state = {}
  const controller = createTaskController(state, {
    storage,
    makeId: () => 'in-flight',
    client: { create: () => { count++; return new Promise((resolve) => { finish = resolve }) } },
  })
  const pending = controller.submit('任务')
  await controller.submit('重复')
  assert.equal(count, 1)
  const restored = {}
  createTaskController(restored, { storage })
  assert.equal(restored.phase, 'uncertain')
  assert.equal(restored.threadId, 'in-flight')
  finish(result('request_limit'))
  await pending
  assert.equal(state.result.status, 'request_limit')
  assert.equal(state.phase, 'done')
})

test('已知审批可从当前标签页恢复，网络异常不误报完成或自动重试', async () => {
  let saved
  const storage = { getItem: () => saved ?? null, setItem: (_, value) => { saved = value }, removeItem() {} }
  const state = {}
  const controller = createTaskController(state, {
    storage, makeId: () => 'recover-id',
    client: { create: async () => approval, resume: async () => { throw new TypeError('Failed to fetch') } },
  })
  await controller.submit('修改')
  const restored = {}
  createTaskController(restored, { storage })
  assert.equal(restored.phase, 'waiting')
  await controller.decide(true)
  assert.equal(state.phase, 'uncertain')
  assert.match(state.error, /服务端可能/)
  assert.equal(state.threadId, 'recover-id')
})
