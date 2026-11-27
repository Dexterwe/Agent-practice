export class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

function errorDetail(detail) {
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    return detail.map((item) => `${item.loc?.join('.') || '参数'}：${item.msg || '无效'}`).join('；')
  }
  return '请检查 API 服务终端的错误信息。'
}

export function createAgentClient(fetcher = globalThis.fetch) {
  async function post(path, body) {
    const response = await fetcher(`/api${path}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    })
    let data
    try {
      data = await response.json()
    } catch {
      throw new ApiError(`HTTP ${response.status}：服务返回了无法解析的响应，请检查 API 服务。`, response.status)
    }
    if (!response.ok) {
      throw new ApiError(`HTTP ${response.status}：${errorDetail(data.detail)}`, response.status)
    }
    if (typeof data?.status !== 'string' || typeof data?.answer !== 'string') {
      throw new Error('接口响应缺少 status 或 answer，无法确认任务状态。')
    }
    return data
  }
  return {
    create: (task, threadId) => post('/tasks', { task, thread_id: threadId }),
    resume: (threadId, approved) => post('/tasks/resume', { thread_id: threadId, approved }),
  }
}

export function parseApproval(result) {
  try {
    const data = JSON.parse(result.answer)
    if (!Array.isArray(data.changes) || data.changes.length === 0 || data.changes.some(
      (change) => typeof change.path !== 'string' || !change.path || typeof change.diff !== 'string' || !change.diff.trim(),
    )) throw new Error('invalid changes')
    return {
      question: typeof data.question === 'string' && data.question ? data.question : '是否同意以下文件修改？',
      changes: data.changes,
    }
  } catch {
    throw new Error('无法解析审批差异。请保留任务 ID 并检查 API 返回内容，确认前暂不提交审批。')
  }
}
