// BoB monitor page: one card per project, one for runs. Polls /api/state; buttons POST /api/runs.
// Markup and classes mirror Commonplace (.box cards, .chips, .icon-button, Lucide icons).
const PHASES = ['prototype', 'spec', 'design', 'security', 'plan', 'build', 'verify', 'review']
const DONE = new Set(['completed', 'done'])
const POLL_MS = 4000
// Lucide paths, as in Commonplace's Icon.tsx.
const ICONS = {
  check: ['M20 6 9 17l-5-5'],
  x: ['M18 6 6 18', 'm6 6 12 12'],
  play: ['M6 3 20 12 6 21Z'],
  send: ['m22 2-7 20-4-9-9-4Z', 'M22 2 11 13'],
  plus: ['M5 12h14', 'M12 5v14'],
  square: ['M6 6h12v12H6z'],
  repeat: ['m17 2 4 4-4 4', 'M3 11v-1a4 4 0 0 1 4-4h14', 'm7 22-4-4 4-4', 'M21 13v1a4 4 0 0 1-4 4H3'],
  file: ['M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z', 'M14 2v4a2 2 0 0 0 2 2h4']
}

// The token rides in the URL fragment so it never reaches server logs or Referer headers.
// Read per request: pasting the printed URL into an open tab changes only the fragment, not the page.
const token = () => new URLSearchParams(location.hash.slice(1)).get('token') || ''

const app = document.querySelector('#app')
const updated = document.querySelector('#updated')
const cards = new Map()
let lastState = ''

async function api (path, body) {
  const response = await fetch(path, {
    method: body ? 'POST' : 'GET',
    headers: { 'X-Bob-Token': token(), 'Content-Type': 'application/json' },
    body: body ? JSON.stringify(body) : undefined
  })
  const data = await response.json()
  if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`)
  return data
}

function el (tag, attrs = {}, ...children) {
  const node = document.createElement(tag)
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v)
  node.append(...children)
  return node
}

function icon (name) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg')
  svg.setAttribute('viewBox', '0 0 24 24')
  svg.setAttribute('class', 'icon')
  svg.setAttribute('aria-hidden', 'true')
  for (const d of ICONS[name]) {
    const path = document.createElementNS('http://www.w3.org/2000/svg', 'path')
    path.setAttribute('d', d)
    svg.append(path)
  }
  return svg
}

// A labelled button; with iconOnly the label becomes its accessible name and tooltip.
function button ({ label, iconName, primary = false, iconOnly = false, onClick }) {
  const classes = [primary && 'primary', iconOnly && 'icon-button'].filter(Boolean).join(' ')
  const b = el('button', { type: 'button', class: classes })
  if (iconName) b.append(icon(iconName))
  if (iconOnly) {
    b.setAttribute('aria-label', label)
    b.title = label
  } else b.append(label)
  b.addEventListener('click', onClick)
  return b
}

function message (text, detail = '', kind = 'info') {
  const node = el('p', kind === 'error' ? { role: 'alert' } : { class: 'banner' }, text)
  if (detail) node.append(el('br'), el('span', { class: 'muted' }, detail))
  return node
}

function cardFor (key, title) {
  if (!cards.has(key)) {
    const body = el('div')
    const root = el('section', { class: 'box' }, el('h2', {}, title), body)
    body.append(message('Loading…'))
    app.append(root)
    cards.set(key, { root, body })
  }
  return cards.get(key)
}

function phaseClass (status) {
  if (DONE.has(status)) return 'done'
  if (/wait|blocked|asked|needs_user/.test(status)) return 'waiting'
  return /^(in_progress|running|started)$/.test(status) ? 'running' : ''
}

// Parallel build: one line per wave, one chip per task agent (bob/resources/parallel-build.md).
function taskClass (result) {
  if (result === 'merged') return 'done'
  if (/escalated|stopped|failed/.test(result)) return 'waiting'
  return /running|in_queue|merging|verifying/.test(result) ? 'running' : ''
}

function waveList (waves) {
  const rows = waves.map(wave => {
    const chips = wave.tasks.map(t =>
      el('li', { class: taskClass(t.result) }, `${t.id} · ${t.result}${t.attempts ? ` · try ${t.attempts}` : ''}`))
    const label = `Wave ${wave.id} · ${wave.status}${wave.clashes ? ` · ${wave.clashes} footprint clash` : ''}`
    return el('li', {}, el('span', { class: 'muted' }, label), el('ul', { class: 'chips', 'aria-label': `Wave ${wave.id} tasks` }, ...chips))
  })
  return el('ul', { class: 'waves', 'aria-label': 'Parallel build waves' }, ...rows)
}

function phaseChips (feature) {
  const items = PHASES.filter(p => p in feature.statuses).map(p =>
    el('li', { class: phaseClass(feature.statuses[p]) }, `${p} · ${feature.statuses[p]}`))
  return el('ul', { class: 'chips', 'aria-label': 'Phases' }, ...items)
}

function textInput (label, placeholder) {
  return el('input', { type: 'text', 'aria-label': label, placeholder })
}

async function send (body, status) {
  status.replaceChildren(message('Starting Claude Code…'))
  try {
    const run = await api('/api/runs', body)
    status.replaceChildren(message(`Run ${run.id} started`, 'Its output is in the Runs card.'))
    refresh()
  } catch (error) {
    status.replaceChildren(message('Could not start the run', error.message, 'error'))
  }
}

function gateControls (base, status) {
  const reason = textInput('Note or reason', 'Note (required to reject)')
  return el('div', { class: 'controls' }, reason,
    button({ label: 'Approve', iconName: 'check', primary: true, onClick: () => send({ ...base, action: 'approve', text: reason.value }, status) }),
    button({ label: 'Reject', iconName: 'x', onClick: () => send({ ...base, action: 'reject', text: reason.value }, status) }))
}

function featureControls (base, status) {
  const phase = el('select', { 'aria-label': 'Phase to resume' }, ...PHASES.map(p => el('option', { value: p }, p)))
  const text = textInput('Instruction for Claude Code', 'Tell Claude Code…')
  return el('div', { class: 'controls' }, phase,
    button({ label: 'Resume phase', iconName: 'play', iconOnly: true, onClick: () => send({ ...base, action: 'resume', phase: phase.value }, status) }),
    text,
    button({ label: 'Send instruction', iconName: 'send', iconOnly: true, onClick: () => send({ ...base, action: 'instruct', text: text.value }, status) }))
}

function featureBlock (project, feature) {
  const status = el('div', { 'aria-live': 'polite' })
  if (feature.error) {
    return el('section', { class: 'feature' }, el('h3', {}, feature.name), message('Record unreadable', feature.error, 'error'))
  }
  const base = { project: project.path, feature: feature.name }
  const [done, total] = feature.tasks
  const meta = `${feature.lane} lane · ${feature.outcome.replace('_', ' ')} · mode ${feature.mode}${total ? ` · tasks ${done}/${total}` : ''}`
  const block = el('section', { class: 'feature' }, el('h3', {}, feature.name), el('p', { class: 'muted' }, meta), phaseChips(feature))
  if (feature.waves) block.append(waveList(feature.waves))
  if (feature.waiting.length) {
    block.append(el('ul', { class: 'waiting-list', 'aria-label': 'Waiting on you' }, ...feature.waiting.map(w => el('li', {}, w))),
      gateControls(base, status))
  }
  if (!feature.statuses.build || !DONE.has(feature.statuses.build)) block.append(loopControls(feature, base, status))
  block.append(featureControls(base, status), status)
  return block
}

// BoB's agentic loop: spec to review with the arbiter answering gates, once the prototype is signed off.
function loopControls (feature, base, status) {
  if (!feature.loop) {
    return el('div', { class: 'controls' },
      button({ label: 'Build with BoB loop', iconName: 'repeat', primary: true, onClick: () => send({ ...base, action: 'build_loop' }, status) }),
      el('p', { class: 'muted' }, 'Runs spec → review; the arbiter answers gates, anything outside comes back here.'))
  }
  const row = el('div', { class: 'controls' }, el('p', { class: 'muted' }, `Loop not ready: ${feature.loop}.`))
  if (feature.loop.includes('goal-contract')) {
    row.append(button({ label: 'Draft goal contract', iconName: 'file', onClick: () => send({ ...base, action: 'draft_contract' }, status) }))
  }
  return row
}

function newFeatureForm (project) {
  const status = el('div', { 'aria-live': 'polite' })
  const idea = textInput('New feature idea', 'New feature: one-line idea')
  return el('section', { class: 'feature' }, el('div', { class: 'controls' }, idea,
    button({ label: 'Start feature', iconName: 'plus', primary: true, onClick: () => send({ project: project.path, action: 'new_feature', text: idea.value }, status) })), status)
}

function renderProject (project) {
  const c = cardFor(`p:${project.path}`, project.name)
  const blocks = project.features.map(f => featureBlock(project, f))
  if (!blocks.length) blocks.push(message('No features yet', 'Start one below.'))
  if (!project.skills_installed) {
    blocks.unshift(message('BoB skills aren’t installed', 'Actions are off until ~/.claude/skills/bob exists. See bob/resources/monitor.md.', 'error'))
  }
  c.body.replaceChildren(...blocks, newFeatureForm(project))
}

function runBlock (run) {
  const head = el('div', { class: 'run-head' },
    el('p', {}, el('strong', {}, `#${run.id} ${run.action} · ${run.feature}`), ` — ${run.status}`))
  if (run.status === 'running') {
    head.append(button({ label: 'Stop run', iconName: 'square', iconOnly: true, onClick: () => api('/api/runs/stop', { id: run.id }).then(refresh) }))
  }
  return el('section', { class: 'run' }, head, el('p', { class: 'muted' }, `${run.started_at} · ${run.prompt}`),
    el('pre', {}, run.output || '(no output yet)'))
}

function renderRuns (runs) {
  const c = cardFor('runs', 'Runs')
  c.body.replaceChildren(...(runs.length ? runs.map(runBlock) : [message('No runs yet', 'Actions you start appear here with their output.')]))
}

function typing () {
  const active = document.activeElement
  return active && app.contains(active) && active.tagName === 'INPUT' && active.value
}

async function refresh () {
  try {
    const state = await api('/api/state')
    const text = JSON.stringify(state)
    updated.textContent = `Updated ${new Date().toLocaleTimeString()}`
    // Re-rendering would wipe what the user is typing, so wait for the next poll.
    if (text === lastState || typing()) return
    lastState = text
    cards.get('error')?.root.remove()
    cards.delete('error')
    state.projects.forEach(renderProject)
    renderRuns(state.runs)
  } catch (error) {
    updated.textContent = ''
    cardFor('error', 'Monitor').body.replaceChildren(message('Could not load the monitor', error.message, 'error'))
  }
}

refresh()
setInterval(refresh, POLL_MS)
