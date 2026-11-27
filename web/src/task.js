import { createAgentClient } from './api.js'

const STORAGE_KEY = 'local-agent-current-task-v1'
const initial = () => ({ phase: 'idle', threadId: '', task: '', result: null, error: '', decision: null })

// 状态独立于 Vue，方便用模拟接口验证任务与审批流程。
export function createTaskController(state, {
  client = createAgentClient(), storage = null, makeId = () => crypto.randomUUID(),
} = {}) {
  Object.assign(state, initial())
  try {
    const saved = JSON.parse(storage?.getItem(STORAGE_KEY) || 'null')
    if (saved?.version === 1 && typeof saved.threadId === 'string' && saved.threadId && typeof saved.task === 'string') {
      const validResult = typeof saved.result?.status === 'string' && typeof saved.result?.answer === 'string'
      Object.assign(state, {
        threadId: saved.threadId, task: saved.task, result: validResult ? saved.result : null,
        phase: saved.phase === 'waiting' && validResult && saved.result.status === 'waiting_approval'
          ? 'waiting' : saved.phase === 'done' && validResult ? 'done' : 'uncertain',
      })
      if (state.phase === 'uncertain') state.error = '上次请求的结果未确认，服务端可能仍在执行。页面不会自动重发，请保留任务 ID 并检查后端终端。'
    }
  } catch {
    // 禁用存储或旧数据损坏不影响新任务。
  }

  function save() {
    try { storage?.setItem(STORAGE_KEY, JSON.stringify({ version: 1, ...state })) } catch { /* 存储不可用时仍可操作 */ }
  }

  async function perform(action) {
    state.phase = 'running'
    state.error = ''
    // 先记录任务 ID；刷新后不自动重放可能已经写入文件的请求。
    save()
    try {
      state.result = await action()
      state.phase = state.result.status === 'waiting_approval' ? 'waiting' : 'done'
    } catch (error) {
      state.phase = 'uncertain'
      state.error = `${error instanceof Error ? error.message : '请求失败'} 服务端可能已执行部分操作，请先检查后端终端，不要重复提交。`
    } finally {
      save()
    }
  }

  return {
    async submit(task) {
      if (state.phase !== 'idle' || !task.trim()) return
      state.task = task.trim()
      state.threadId = makeId()
      await perform(() => client.create(state.task, state.threadId))
    },
    async decide(approved) {
      if (state.phase !== 'waiting' || typeof approved !== 'boolean') return
      state.decision = approved
      await perform(() => client.resume(state.threadId, approved))
    },
    reset() {
      if (state.phase === 'running' || state.phase === 'waiting') return
      Object.assign(state, initial())
      try { storage?.removeItem(STORAGE_KEY) } catch { /* 同上 */ }
    },
  }
}
