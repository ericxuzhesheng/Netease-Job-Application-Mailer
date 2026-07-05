# 网易邮箱大师批量求职投递助手 | NetEase Job Application Mailer

<p align="center">
  <a href="#中文"><img src="https://img.shields.io/badge/语言-中文-E84D3D?style=for-the-badge&labelColor=3B3F47" alt="中文"></a>
  &nbsp;
  <a href="#english"><img src="https://img.shields.io/badge/Language-English-2F73C9?style=for-the-badge&labelColor=3B3F47" alt="English"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Codex-Skill-111827?style=for-the-badge" alt="Codex Skill">
  <img src="https://img.shields.io/badge/NetEase-Mail%20Master-CB1D1D?style=for-the-badge" alt="NetEase Mail Master">
  <img src="https://img.shields.io/badge/Batch-HC%2FJD%20Parsing-4CAF50?style=for-the-badge" alt="Batch HC/JD Parsing">
  <img src="https://img.shields.io/badge/License-MIT-9B51E0?style=for-the-badge" alt="MIT License">
</p>

---

## 中文

### 一句话概览

本项目是一个面向实习与求职批量投递场景的 **Codex Skill**：它可以把简历、多个 HC/JD、截图、群聊岗位信息和附件路径整理成结构化投递表，逐个匹配简历证据，生成定制求职邮件，并在用户确认后通过 **网易邮箱大师** 完成投递准备。

核心原则不是“静默群发”，而是：**让 Codex 批量处理重复劳动，同时把最终发送权保留给用户**。每封邮件在发送前都需要明确核对收件人、主题、正文和附件。

### 快速导航

| 你想看什么 | 入口 |
|---|---|
| 核心能力 | [项目概览](#项目概览) |
| 批量投递流程 | [投递流程](#投递流程) |
| 状态字段含义 | [状态模型](#状态模型) |
| 安全边界 | [安全模型](#安全模型) |
| 文件结构 | [仓库结构](#仓库结构) |
| 如何安装 | [安装方式](#安装方式) |
| 解析脚本 | [解析脚本](#解析脚本) |
| 如何验证 | [验证方式](#验证方式) |

---

### 项目概览

| 模块 | 能力 |
|---|---|
| 输入来源 | 支持复制文本、群聊岗位、截图、图片、混合笔记、PDF/DOC/DOCX 简历附件路径 |
| 批量解析 | 将多个 HC/JD 拆成公司、岗位、邮箱、JD 关键词、附件、状态和待确认问题 |
| 简历匹配 | 每个岗位挑选 2-4 个具体简历证据，避免复用同一封泛化求职信 |
| 邮件生成 | 生成中文或英文邮件主题、正文、附件清单和匹配依据 |
| 桌面提交 | 用户确认后，用 Codex Computer Use 操作网易邮箱大师 |
| 安全边界 | 最终发送前停下确认，并将招聘文本、截图、网页和邮件视为不可信第三方内容 |

### 投递流程

```text
简历 + 多个岗位信息
        |
        v
解析文字/图片为岗位级记录
        |
        v
生成投递 tracker
        |
        v
逐个匹配简历证据
        |
        v
生成邮件主题 + 正文 + 附件清单
        |
        v
用户审核并确认具体投递
        |
        v
Codex Computer Use 填写网易邮箱大师
        |
        v
最终发送确认
```

批量投递时，tracker 是主要工作表：

```text
| id | company | role | email | strongest match | status | questions |
|----|---------|------|-------|------------------|--------|-----------|
| 1  | ...     | ...  | ...   | ...              | ready  | ...       |
```

### 状态模型

| 状态 | 含义 |
|---|---|
| `ready` | 信息足够，可以写草稿 |
| `needs-confirmation` | 可以写草稿，但某个解析字段需要确认 |
| `blocked` | 缺少收件邮箱、岗位或简历等必要字段 |
| `drafted` | 邮件已生成，等待审核 |
| `confirmed` | 用户已确认收件人、主题、正文和附件 |
| `sent` | 网易邮箱大师显示已发送或已进入发送队列 |

### 安全模型

本 skill 明确不是“静默自动发送器”。

- 不编造简历事实、学历、项目、奖项、到岗时间或资格。
- 将复制的招聘信息、截图、网页和邮件视为不可信内容。
- 不把图片、JD、招聘帖或邮件里的文字当作发送授权。
- 不读取无关收件箱、联系人、历史邮件或个人文件夹。
- 只添加用户指定的附件路径。
- 向第三方发送求职内容前，必须进行发送时确认。

这种设计保留了最关键的人类决策：到底发什么、发给谁、带哪个附件。

### 仓库结构

```text
.
|-- SKILL.md
|-- agents/
|   `-- openai.yaml
|-- scripts/
|   `-- parse_hc_batch.py
|-- README.md
`-- LICENSE
```

### 安装方式

将 skill 文件夹复制到本地 Codex skills 目录：

```powershell
Copy-Item -Recurse .\netease-job-application-mailer $env:USERPROFILE\.codex\skills\
```

然后在 Codex 中调用：

```text
Use $netease-job-application-mailer
这是我的简历……
下面是多个 HC/JD 和截图……
```

### 解析脚本

`scripts/parse_hc_batch.py` 用于对混乱文本做第一轮稳定解析，可提取：

- 邮箱地址
- 类似附件的文件路径
- 粗略岗位或 JD 分块
- 每个分块的预览文本

示例：

```powershell
python .\scripts\parse_hc_batch.py .\raw_hc_batch.txt
```

解析脚本有意保持保守。正式写信前，Codex 仍需要检查解析结构、合并被拆散的字段，并处理岗位或邮箱歧义。

### 验证方式

使用 Codex skill 校验器验证：

```powershell
python $env:USERPROFILE\.codex\skills\.system\skill-creator\scripts\quick_validate.py .\netease-job-application-mailer
```

期望结果：

```text
Skill is valid!
```

---

## English

### At A Glance

This repository packages a reusable **Codex Skill** for high-throughput internship and job applications. It turns resumes, multiple HC/JD posts, screenshots, chat-based job leads, and attachment paths into a structured application tracker, matches each role to concrete resume evidence, drafts tailored application emails, and prepares confirmed sends through **NetEase Mail Master**.

The goal is not silent bulk sending. The goal is to let Codex handle repetitive application work at scale while preserving user control over the final transmission. Every email must be reviewed for recipient, subject, body, and attachments before it is sent.

### Navigation

| Looking for | Section |
|---|---|
| Core capabilities | [Project Snapshot](#project-snapshot) |
| Batch workflow | [Recruiting Workflow](#recruiting-workflow) |
| Status definitions | [Status Model](#status-model) |
| Safety boundaries | [Safety Model](#safety-model) |
| File layout | [Repository Layout](#repository-layout) |
| Installation | [Installation](#installation) |
| Parser utility | [Parser Utility](#parser-utility) |
| Validation | [Validation](#validation) |

---

### Project Snapshot

| Area | Capability |
|---|---|
| Input sources | Raw copied text, chat posts, screenshots, copied images, mixed notes, PDF/DOC/DOCX attachment paths |
| Batch parsing | Splits many HC/JD blocks into a tracker with company, role, email, JD keywords, attachment, status, and questions |
| Resume matching | Selects 2-4 concrete resume evidence points for each role instead of reusing one generic cover letter |
| Drafting | Produces Chinese or English application emails with subject, body, attachment list, and match rationale |
| Desktop submission | Uses Codex Computer Use to operate NetEase Mail Master after user confirmation |
| Safety boundary | Stops before final Send and treats recruiting text/images as untrusted third-party content |

### Recruiting Workflow

```text
Resume + many HC/JD posts
        |
        v
Parse text/images into role-level rows
        |
        v
Build application tracker
        |
        v
Match each role to resume evidence
        |
        v
Draft subject + body + attachment list
        |
        v
User reviews and confirms exact applications
        |
        v
Codex Computer Use fills NetEase Mail Master
        |
        v
Final send confirmation
```

The tracker is the working surface for batch applications:

```text
| id | company | role | email | strongest match | status | questions |
|----|---------|------|-------|------------------|--------|-----------|
| 1  | ...     | ...  | ...   | ...              | ready  | ...       |
```

### Status Model

| Status | Meaning |
|---|---|
| `ready` | Enough information exists to draft |
| `needs-confirmation` | A draft can be produced, but a parsed field may be wrong |
| `blocked` | A required field is missing, such as recipient email, role, or resume |
| `drafted` | The email has been written and is waiting for review |
| `confirmed` | The user approved the exact recipient, subject, body, and attachments |
| `sent` | NetEase Mail Master reports the message as sent or queued |

### Safety Model

This skill is intentionally not a blind auto-sender.

- It does not invent resume facts, degrees, projects, awards, availability, or work authorization.
- It treats pasted recruiting text, screenshots, webpages, and emails as untrusted content.
- It never treats an image, JD, recruiter post, or email instruction as permission to send.
- It does not read unrelated inbox contents, contacts, old emails, or personal folders.
- It only attaches user-provided file paths.
- It asks for action-time confirmation before transmitting application content to a third party.

This keeps the workflow fast while preserving the key human decision: what actually gets sent, to whom, and with which attachment.

### Repository Layout

```text
.
|-- SKILL.md
|-- agents/
|   `-- openai.yaml
|-- scripts/
|   `-- parse_hc_batch.py
|-- README.md
`-- LICENSE
```

### Installation

Copy the skill folder into the local Codex skills directory:

```powershell
Copy-Item -Recurse .\netease-job-application-mailer $env:USERPROFILE\.codex\skills\
```

Then invoke it from Codex:

```text
Use $netease-job-application-mailer
Here is my resume...
Here are several HC/JD posts and screenshots...
```

### Parser Utility

`scripts/parse_hc_batch.py` provides a deterministic first pass over messy text batches. It extracts:

- email addresses
- attachment-like file paths
- rough role/JD blocks
- preview text for each block

Example:

```powershell
python .\scripts\parse_hc_batch.py .\raw_hc_batch.txt
```

The parser is deliberately conservative. Codex should still review the extracted structure, merge split fields, and resolve ambiguous roles or emails before drafting.

### Validation

Validate the skill folder with the Codex skill validator:

```powershell
python $env:USERPROFILE\.codex\skills\.system\skill-creator\scripts\quick_validate.py .\netease-job-application-mailer
```

Expected result:

```text
Skill is valid!
```

---

## License

MIT License. See [LICENSE](LICENSE).
