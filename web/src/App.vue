<script setup>
import { computed, nextTick, reactive, ref, watch } from 'vue'
import MarkdownIt from 'markdown-it'
import { parseApproval } from './api.js'
import { createTaskController } from './task.js'

let storage = null
try { storage = window.sessionStorage } catch { /* 浏览器可能禁用本地存储 */ }
const state = reactive({})
const controller = createTaskController(state, { storage })
const draft = ref(state.task)
const input = ref(null)
const resultHeading = ref(null)
const busy = computed(() => state.phase === 'running')
const waiting = computed(() => state.phase === 'waiting')
const samples = [
  { title: '了解项目', task: '请列出项目根目录的文件，并简要介绍项目结构。' },
  { title: '知识问答', task: '请使用 search_knowledge 查询：恢复审批会重置请求次数吗？请根据资料回答，并注明来源。' },
  { title: '修改代码', task: '请先读取 practice/demo_target.py，确认原文后调用 replace_text，将“你好，Agent”替换为“你好，Python Agent”。由应用展示差异，并等待我通过页面按钮审批。请通过工具发起修改申请，不要只在文字回答中询问是否同意；找不到原文时请说明，不要改其他内容。' },
]
const status = computed(() => {
  if (busy.value) return { label: state.decision === null ? '执行中' : '恢复执行中', tone: 'active' }
  if (state.phase === 'uncertain') return { label: '结果待确认', tone: 'warning' }
  return ({
    end_turn: { label: '已收到回答', tone: 'complete' },
    waiting_approval: { label: '等待你审批', tone: 'warning' },
    request_limit: { label: '达到请求上限', tone: 'warning' },
    stopped: { label: '执行已停止', tone: 'warning' },
    invalid_task: { label: '任务无效', tone: 'warning' },
  })[state.result?.status] || { label: state.result ? `状态：${state.result.status}` : '等待任务', tone: 'neutral' }
})
const approval = computed(() => {
  if (state.result?.status !== 'waiting_approval') return { data: null, error: '' }
  try { return { data: parseApproval(state.result), error: '' } } catch (error) { return { data: null, error: error.message } }
})
const md = new MarkdownIt({ html: false, linkify: false, breaks: true }).disable('image')
const defaultLink = md.renderer.rules.link_open || ((tokens, index, options, env, self) => self.renderToken(tokens, index, options))
md.renderer.rules.link_open = (tokens, index, options, env, self) => {
  tokens[index].attrSet('target', '_blank')
  tokens[index].attrSet('rel', 'noopener noreferrer')
  return defaultLink(tokens, index, options, env, self)
}
const answerHtml = computed(() => md.render(state.result?.answer || ''))
const elapsed = computed(() => {
  const value = state.result?.elapsed_ms
  return typeof value === 'number' ? `${(value / 1000).toFixed(2)} 秒` : '—'
})
const notice = computed(() => ({
  end_turn: '模型已结束本轮回答。文件是否修改成功，请以回答与工具验证结果为准。',
  request_limit: '模型请求次数已用完。文件操作可能已经完成，请检查回答与后端工具日志。',
  stopped: '模型未按正常回答路径结束，请结合返回内容检查停止原因。',
})[state.result?.status] || '')
const diffClass = (line) => line.startsWith('@@') ? 'diff-hunk' : line.startsWith('+++') || line.startsWith('---') ? 'diff-header' : line.startsWith('+') ? 'diff-add' : line.startsWith('-') ? 'diff-remove' : ''

watch(() => state.phase, async (phase) => {
  if (phase === 'running' || phase === 'idle') return
  await nextTick()
  resultHeading.value?.focus({ preventScroll: true })
  if (window.matchMedia('(max-width: 680px)').matches) {
    resultHeading.value?.scrollIntoView({ block: 'start', behavior: 'instant' })
  }
})

function submit() { controller.submit(draft.value) }
function newTask() {
  controller.reset()
  draft.value = ''
  input.value?.focus()
}
</script>

<template>
  <div class="workspace">
    <header class="topbar">
      <a class="brand" href="/" aria-label="本地 Agent 工作台首页">
        <svg class="brand-mark" viewBox="0 0 32 32" fill="none" aria-hidden="true"><path d="M11 7H7v18h4M21 7h4v18h-4M12 20l4-8 4 8m-6-3h4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
        <span>本地 Agent</span>
      </a>
      <span class="topbar-caption">任务与文件审批</span>
      <a class="docs-link" href="http://127.0.0.1:8000/docs" target="_blank" rel="noopener noreferrer">API 文档</a>
    </header>

    <main>
      <div class="page-heading">
        <div><h1>任务工作台</h1><p>描述任务，查看结果，在写入文件前确认修改。</p></div>
        <button v-if="state.phase === 'done' || state.phase === 'uncertain'" class="button secondary new-task" @click="newTask">新任务</button>
      </div>

      <div class="workbench">
        <aside class="composer">
          <form @submit.prevent="submit">
            <label class="section-title" for="task">交给 Agent 的任务</label>
            <p id="task-hint" class="field-hint">具体说明目标、文件或需要查询的问题。</p>
            <textarea id="task" ref="input" v-model="draft" :readonly="state.phase !== 'idle'" placeholder="例如：根据知识文档，说明恢复审批后请求次数如何计算。" aria-describedby="task-hint" @keydown.ctrl.enter.prevent="submit" @keydown.meta.enter.prevent="submit" />
            <button class="button primary submit" type="submit" :disabled="state.phase !== 'idle' || !draft.trim()">
              <span>{{ busy ? 'Agent 执行中…' : waiting ? '请先处理待审批修改' : state.phase !== 'idle' ? '创建新任务后可提交' : '提交任务' }}</span>
              <svg v-if="state.phase === 'idle'" viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M4 10h12m-5-5 5 5-5 5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>
            </button>
            <p class="submit-hint">提交后由本地 Python 服务执行。</p>
          </form>

          <div class="examples">
            <h2>从一个任务开始</h2>
            <button v-for="sample in samples" :key="sample.title" class="example" :disabled="state.phase !== 'idle'" @click="draft = sample.task; input?.focus()">
              <span>{{ sample.title }}</span><svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="m7 5 5 5-5 5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>
            </button>
            <p class="example-hint">点击只填入任务，确认后再提交。</p>
          </div>
          <p class="local-note">修改文件时，Agent 会先展示差异，等待你的决定。</p>
        </aside>

        <section class="result-panel" aria-labelledby="result-title" :aria-busy="busy">
          <header class="result-heading">
            <h2 id="result-title" ref="resultHeading" tabindex="-1">执行结果</h2>
            <span class="status" :class="status.tone" role="status"><span class="status-dot" :class="{ pulsing: busy }" />{{ status.label }}</span>
          </header>

          <div v-if="state.phase === 'idle'" class="empty-state">
            <svg class="empty-icon" viewBox="0 0 48 48" fill="none" aria-hidden="true"><rect x="10" y="7" width="28" height="34" rx="3" stroke="currentColor" stroke-width="1.5"/><path d="M17 17h14M17 24h14M17 31h8" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>
            <h3>准备好处理一个任务</h3>
            <p>先从读取文件或知识问答开始。<br />需要修改代码时，文件差异也会显示在这里。</p>
            <div class="workflow" aria-label="任务流程"><span>提交任务</span><span aria-hidden="true">→</span><span>查看结果</span><span aria-hidden="true">→</span><span>按需审批</span></div>
          </div>

          <template v-else>
            <div v-if="state.result" class="metrics" aria-label="执行统计">
              <div><span>本次执行耗时</span><strong>{{ elapsed }}</strong></div>
              <div><span>累计模型请求</span><strong>{{ state.result.model_requests ?? '—' }}<small v-if="state.result.model_requests != null"> 次</small></strong></div>
              <div><span>累计工具调用</span><strong>{{ state.result.tool_calls ?? '—' }}<small v-if="state.result.tool_calls != null"> 次</small></strong></div>
            </div>
            <div v-if="busy" class="running-note" role="status">
              <span class="loader" aria-hidden="true" />
              <div><strong>{{ state.decision === null ? '正在处理任务' : state.decision ? '已提交同意，正在恢复任务' : '已提交拒绝，正在恢复任务' }}</strong><p>等待服务返回；具体工具执行过程可在后端终端查看。</p><p v-if="state.result" class="previous-metrics">上方统计来自上一次返回，本次完成后更新。</p></div>
            </div>
            <div v-if="state.error" class="error-message" role="alert"><h3>请求结果尚未确认</h3><p>{{ state.error }}</p><p>页面不会自动重试。新建任务也不会取消服务端的原任务。</p></div>

            <div v-if="approval.data" class="approval">
              <div class="approval-intro"><h3>{{ approval.data.question }}</h3><p>请核对以下 {{ approval.data.changes.length }} 个文件的差异。决定会应用于本批修改。</p></div>
              <article v-for="(change, index) in approval.data.changes" :key="`${index}-${change.path}`" class="file-change">
                <h4>{{ change.path }}</h4>
                <pre class="diff" tabindex="0" :aria-label="`${change.path} 的文件差异`"><code><span v-for="(line, lineIndex) in change.diff.replace(/\n$/, '').split('\n')" :key="lineIndex" :class="diffClass(line)">{{ line }}</span></code></pre>
              </article>
              <div v-if="waiting" class="approval-actions"><button class="button primary" @click="controller.decide(true)">同意并继续</button><button class="button secondary" @click="controller.decide(false)">拒绝并继续</button></div>
              <p class="approval-note">同意后，后端会检查文件是否变化，再执行写入；拒绝后，Agent 会接收拒绝结果并继续处理。</p>
            </div>
            <div v-else-if="approval.error" class="error-message" role="alert"><h3>审批预览不可用</h3><p>{{ approval.error }}</p></div>
            <div v-else-if="state.result" class="answer-wrap">
              <div class="markdown" v-html="answerHtml" />
              <p v-if="notice" class="result-note">{{ notice }}</p>
            </div>

            <details class="request-details">
              <summary>任务标识与原始响应</summary>
              <dl><dt>当前任务 ID</dt><dd class="thread-id">{{ state.threadId }}</dd></dl>
              <p>审批恢复沿用此 ID。刷新可恢复当前标签页已收到的结果；执行中刷新不会重发请求。</p>
              <pre v-if="state.result" tabindex="0" aria-label="原始 API 响应">{{ JSON.stringify(state.result, null, 2) }}</pre>
            </details>
          </template>
        </section>
      </div>
      <footer class="page-footer"><span>Vue → FastAPI → LangGraph</span><span>本地学习与演示</span></footer>
    </main>
  </div>
</template>
