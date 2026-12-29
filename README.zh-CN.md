<h1 align="center">
  <img src="assets/safestop-lockup.svg" alt="SafeStop" width="144">
</h1>

<p align="center">
  <strong>停在这里。从这里继续。</strong><br>
  只需一个文件，让 AI 助手分阶段记录进度，在中断后核对现场，接着工作。
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="skills/safestop/SKILL.md">查看技能</a> ·
  <a href="evals/preview.md">交接示例</a>
</p>

假设第二批数据导出到一半时任务中断。最新记录的标题写着 `complete`，正文却只有半句话。下一次对话该从哪里继续？

SafeStop 会引导助手找到上一份完整记录，确认写入进程是否已退出，并用源文件核对导出结果。第一批确认无误后就能保留，只需补齐缺失的部分。

## 安装

按客户端选择下表中的一个路径，放入 [SKILL.md](skills/safestop/SKILL.md)。整个技能只有 [safestop 文件夹](skills/safestop/) 里的这一个文件，无需安装依赖、配置钩子或启动后台服务。

| 客户端 | 相对于项目根目录的文件路径 | 调用方式 |
| --- | --- | --- |
| Codex CLI | `.agents/skills/safestop/SKILL.md` | `$safestop` |
| Claude Code | `.claude/skills/safestop/SKILL.md` | `/safestop` |
| 支持技能的 GitHub Copilot | `.github/skills/safestop/SKILL.md` | 在提示词中写“使用 safestop 技能” |

如果客户端没有识别到技能，可以重启后再试。已实测本地 Codex 能识别该技能。其他客户端和云端环境的支持情况取决于版本与配置。

如果客户端支持导入 ZIP，可在包含该技能的仓库根目录运行以下命令。压缩包只包含技能目录和文件，请选用尚未占用的输出文件名。

```sh
git archive --format=zip --output=../safestop.zip HEAD:skills safestop
```

## 试一次跨会话交接

在测试项目的**同一工作区**先后开启两次对话。以下示例使用 Codex，其他客户端请替换开头的调用方式。

**第一次对话**

> $safestop 检查项目顶层目录，在查找测试命令前交接。只允许在 `.safestop/demo/` 写本地记录。

**新对话**

> $safestop 从 `.safestop/demo/` 恢复。核对目录变化，查找文档中的测试命令并注明出处。不要运行测试或改动文件。

想看看导出中断时会发生什么，可以下载或克隆仓库，在本地打开 [`docs/guide.html`](docs/guide.html)。选择「中断」，点开 `0002.md`，再与 `0001.md` 对照。演示只使用内置样本，断网也能查看。

## 什么时候该停

| 场景 | 助手的行为 |
| --- | --- |
| 没有可信的预警 | 小批量工作，验证后记录进度，风险操作前先留检查点。 |
| 用户要求交接、平台明确预警或临近截止时间 | 为核对和交接预留时间，停止开启新阶段，在授权范围内保存记录。 |
| 用户要求立即停止或禁止继续调用工具 | 立即停止调用工具，连最后一次写入也跳过。 |
| 继续任务 | 把记录当作线索，先核对当前文件、Git 改动、运行中的任务和外部操作结果。 |

经授权，助手会在 `.safestop/<任务名>/` 下按编号新增 Markdown 记录，写明目标、已验证的结果、当前状态、未解决的问题和下一步检查。请勿将记录提交到 Git 或公开同步。无法安全写入时，助手可以在对话中给出标明「未保存」的摘要。

## 原型的能力边界

SafeStop 没有内置的 ChatGPT 五小时剩余额度查询能力。会话一旦被切断，技能就无法继续运行。它也不能保证文件一定写完，或让外部进程自动停止。恢复取决于当时保留下来的文件和记录。详见[可行性与客户端支持](docs/FEASIBILITY.md)。

[恢复演练](evals/README.md) · [开发路线图](docs/ROADMAP.md) · [最初的构想](docs/IDEAS.md)
