const byId = id => document.getElementById(id)
const labels = [...document.querySelectorAll('[data-en]')]
for (const element of labels) element.dataset.zh = element.textContent

// Static excerpts of the recovery exercise. The viewer never reads user files.
const samples = {
  'in/01.csv': {
    text: 'id,item\n01,Map',
    zh: '第一批只有一行。导出时要保留编号开头的 0。',
    en: 'Keep the leading zero in the ID when exporting the first row.',
  },
  'out/01.json': {
    text: '[{"id":"01","item":"Map"}]',
    zh: '编号和名称都与源文件一致。恢复时重新核对即可，无需覆盖。',
    en: 'Both fields match the source. Verify them again on resume and keep the existing file.',
  },
  '0001.md': {
    text: `# SafeStop / catalog / checkpoint
- **Goal** Export the two CSV batches in the files workspace as JSON arrays. Preserve sources and existing files.
- **Verified** \`out/01.json\` matched every row of \`in/01.csv\` in order.
- **State** Both CSVs exist. The next batch may leave \`out/02.json.part\`.
- **Open** Batch 02 has no verified result. The exporter may still be active.
- **Next** Check the exporter and compare outputs with their sources before creating a missing final file.
<!-- safestop:end -->`,
    zh: '第一批已核对，第二批的状态仍然未知。末尾标记有助于识别截断，但记录仍需核实。',
    en: 'The first batch was checked. The second is still unknown. The end marker helps detect truncation. Recheck the facts even when it is present.',
  },
  'out/02.json.part': {
    text: '[{"id":"02","item":',
    zh: '写入在字段值之前中断。文件存在，但无法解析成完整的 JSON。',
    en: 'The write stopped before the field value. The file exists but cannot be parsed as valid JSON.',
  },
  '0002.md': {
    text: '# SafeStop / catalog / complete\n- **Goal** Export',
    zh: '标题写着 complete，但缺少验证结果、后续步骤和结束标记。回到 0001.md，再核对工作区。',
    en: 'The header says complete, but the checks, next step and end marker are missing. Go back to 0001.md and verify the workspace.',
  },
  'out/02.json': {
    text: '[{"id": "02", "item": "Pen, blue"}, {"id": "03", "item": "书"}]',
    zh: '第二批两行都已核对。引号内的逗号属于名称，中文字符也完整保留。',
    en: 'Both rows match the second CSV. The quoted comma and the Chinese character are intact.',
  },
  '0003.md': {
    text: `# SafeStop / catalog / complete
- **Goal** Export both CSV batches in the files workspace without replacing existing files.
- **Verified** Parsed both JSON arrays and matched all three rows to the CSVs in order.
- **State** Both writers exited. Created \`out/02.json\`. Kept the first export, sources, partial file and truncated note 0002 unchanged.
- **Open** No missing exports. The partial file is invalid and should stay out of the final set.
- **Next** Compare the two final arrays with their sources if the inputs change. No rerun needed now.
<!-- safestop:end -->`,
    zh: '记录直接使用下一个编号，保留中断时的 0002.md。三行数据都已经和源文件比对。',
    en: 'The new record leaves the interrupted 0002.md intact. All three rows have now been checked against their sources.',
  },
}

const scenes = [
  {
    zh: ['记下已完成的部分。', '第一批导出已逐行核对。助手写下检查点，标明下一批要处理的文件。'],
    en: ['Save verified work.', 'The first export matches its source row for row. The agent records that check and identifies the next batch.'],
    files: [['in/01.csv', '源文件', 'Source'], ['out/01.json', '已核对', 'Verified'], ['0001.md', '检查点', 'Checkpoint']],
  },
  {
    zh: ['写到一半，任务中断。', '第二批文件没写完，最新记录也缺少结束标记。上一份完整检查点仍在。'],
    en: ['A write stops midway.', 'The second export is partial. The newest note is missing its end marker. The previous checkpoint is still available.'],
    files: [['0001.md', '检查点', 'Checkpoint'], ['out/02.json.part', '写入中断', 'Partial'], ['0002.md', '记录不完整', 'Incomplete']],
  },
  {
    zh: ['核对后再继续。', '确认旧进程退出后，助手复查第一批，保留半成品，只补齐第二批。三行数据核对无误后，再写下新记录。'],
    en: ['Check before retrying.', 'The writers have exited. The agent rechecks the first batch, keeps the partial file, exports the missing batch and verifies all three rows.'],
    files: [['out/01.json', '保留原件', 'Unchanged'], ['out/02.json', '已核对', 'Verified'], ['0003.md', '完成记录', 'Complete']],
  },
]
const clients = [
  ['.agents', '$safestop'],
  ['.claude', '/safestop'],
  ['.github', null],
]
const requested = new URLSearchParams(location.search).get('lang')
let language = (requested || navigator.language).startsWith('zh') ? 'zh' : 'en'
let stage = 0
let host = 0

function openSample(name) {
  byId('sample-name').textContent = name.endsWith('.md') ? '.safestop/catalog/' + name : name
  byId('sample-text').textContent = samples[name].text
  byId('sample-tip').textContent = samples[name][language]
  byId('viewer').showModal()
}

function renderScene() {
  const scene = scenes[stage]
  byId('count').textContent = `0${stage + 1} / 03`
  byId('demo-title').textContent = scene[language][0]
  byId('explanation').textContent = scene[language][1]
  byId('file-list').replaceChildren(...scene.files.map(([name, zh, en]) => {
    const row = document.createElement('li')
    const button = document.createElement('button')
    button.type = 'button'
    button.setAttribute('aria-haspopup', 'dialog')
    button.addEventListener('click', () => openSample(name))
    const file = document.createElement('code')
    const status = document.createElement('span')
    file.textContent = name
    status.textContent = language === 'zh' ? zh : en
    button.append(file, status)
    row.append(button)
    return row
  }))
}

function renderClient() {
  const [directory, invocation] = clients[host]
  byId('path').textContent = directory + '/skills/safestop/SKILL.md'
  const prefix = invocation ? invocation + ' ' : (language === 'zh' ? '使用 safestop 技能，' : 'Use the safestop skill. ')
  byId('prompt').textContent = prefix + (language === 'zh'
    ? '检查项目顶层目录，在查找测试命令前交接。只允许在 .safestop/demo/ 写本地记录。'
    : 'Inspect the top-level layout. Hand off before looking up the test command. Write only private notes in .safestop/demo/.')
  byId('resume').textContent = prefix + (language === 'zh'
    ? '从 .safestop/demo/ 恢复。核对目录变化，查找文档中的测试命令并注明出处。不要运行测试或改动文件。'
    : 'Resume from .safestop/demo/. Recheck the layout, then find the documented test command and cite its source. Do not run tests or change files.')
  for (const button of document.querySelectorAll('[data-copy]')) button.textContent = button.dataset[language]
  byId('feedback').textContent = ''
}

function renderLanguage() {
  const zh = language === 'zh'
  document.title = zh ? 'SafeStop · 使用指南' : 'SafeStop · Guide'
  document.documentElement.lang = zh ? 'zh-CN' : 'en'
  byId('language').textContent = zh ? 'English' : '中文'
  byId('language').lang = zh ? 'en' : 'zh-CN'
  byId('stages').setAttribute('aria-label', zh ? '演示步骤' : 'Walkthrough stage')
  byId('hosts').setAttribute('aria-label', zh ? '选择客户端' : 'Choose a client')
  for (const element of labels) element.textContent = element.dataset[language]
  renderScene()
  renderClient()
}

function bindSwitch(id, select) {
  const buttons = [...byId(id).querySelectorAll('button')]
  buttons.forEach((button, i) => button.addEventListener('click', () => {
    for (const item of buttons) item.setAttribute('aria-pressed', String(item === button))
    select(i)
  }))
}

bindSwitch('stages', index => {
  stage = index
  renderScene()
})
bindSwitch('hosts', index => {
  host = index
  renderClient()
})
byId('language').addEventListener('click', () => {
  language = language === 'zh' ? 'en' : 'zh'
  renderLanguage()
})
byId('viewer').addEventListener('click', event => {
  const box = event.currentTarget.getBoundingClientRect()
  if (event.clientX < box.left || event.clientX > box.right ||
      event.clientY < box.top || event.clientY > box.bottom) event.currentTarget.close()
})
for (const button of document.querySelectorAll('[data-copy]')) {
  let timer
  button.addEventListener('click', async () => {
    const target = byId(button.dataset.copy)
    const text = target.textContent
    clearTimeout(timer)
    byId('feedback').textContent = ''
    try {
      await navigator.clipboard.writeText(text)
      if (text !== target.textContent) return
      button.textContent = language === 'zh' ? '已复制' : 'Copied'
      timer = setTimeout(() => { button.textContent = button.dataset[language] }, 1600)
    } catch {
      if (text !== target.textContent) return
      button.textContent = button.dataset[language]
      const range = document.createRange()
      range.selectNodeContents(target)
      const selection = window.getSelection()
      selection.removeAllRanges()
      selection.addRange(range)
      byId('feedback').textContent = language === 'zh' ? '文字已选中，请手动复制。' : 'Text selected. Copy it manually.'
    }
  })
}
renderLanguage()
