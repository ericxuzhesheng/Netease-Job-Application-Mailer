# NetEase Job Application Mailer

**A bilingual Codex skill for batch-matching resumes to internship HCs and sending confirmed applications through NetEase Mail Master.**

**双语 Codex 技能：用于批量解析实习/求职 HC 与 JD，匹配简历证据，并通过网易邮箱大师提交已确认的求职邮件。**

This repository packages a reusable Codex workflow for a common recruiting bottleneck: job leads arrive as messy text, screenshots, chat posts, or mixed notes, but every application still needs the same careful sequence of parsing, matching, drafting, attaching, and sending. The skill converts those inputs into a structured tracker, writes role-specific application emails, and uses Codex Computer Use to prepare confirmed sends in NetEase Mail Master.

这个仓库把一套可复用的 Codex 投递流程打包成 skill：当岗位信息来自随手复制的文字、截图、群聊消息或混合笔记时，它会先整理成结构化投递表，再根据简历为每个岗位生成定制邮件，并在用户确认后用 Codex Computer Use 操作网易邮箱大师。

The design goal is high throughput with conservative final control: Codex can process many roles quickly, but a job application is never sent until the exact recipient, subject, body, and attachments are visible and explicitly confirmed.

设计目标是“批量提速，但最终发送保守可控”：Codex 可以快速处理很多岗位，但只有在收件人、主题、正文和附件都被看见并明确确认后，才会发送。

## Project Snapshot / 项目概览

| Area | Capability |
| --- | --- |
| Input sources / 输入来源 | Raw copied text, chat posts, screenshots, copied images, mixed notes, PDF/DOC/DOCX attachment paths / 复制文本、群聊岗位、截图、图片、混合笔记、简历附件路径 |
| Batch parsing / 批量解析 | Splits many HC/JD blocks into a tracker with company, role, email, JD keywords, attachment, status, and questions / 将多个 HC/JD 拆成公司、岗位、邮箱、关键词、附件、状态和问题 |
| Resume matching / 简历匹配 | Selects 2-4 concrete resume evidence points for each role instead of reusing one generic cover letter / 每个岗位挑选 2-4 个具体简历证据，而不是复用通用求职信 |
| Drafting / 邮件生成 | Produces Chinese or English application emails with subject, body, attachment list, and match rationale / 生成中文或英文主题、正文、附件清单和匹配依据 |
| Desktop submission / 桌面提交 | Uses Codex Computer Use to operate NetEase Mail Master after user confirmation / 用户确认后用 Codex Computer Use 操作网易邮箱大师 |
| Safety boundary / 安全边界 | Stops before final Send and treats recruiting text/images as untrusted third-party content / 最终发送前停下确认，并将招聘文本/图片视为不可信第三方内容 |

## Recruiting Workflow / 投递流程

```text
Resume + many HC/JD posts
简历 + 多个岗位信息
        |
        v
Parse text/images into role-level rows
解析文字/图片为岗位级记录
        |
        v
Build application tracker
生成投递 tracker
        |
        v
Match each role to resume evidence
逐个匹配简历证据
        |
        v
Draft subject + body + attachment list
生成邮件主题 + 正文 + 附件清单
        |
        v
User reviews and confirms exact applications
用户审核并确认具体投递
        |
        v
Computer Use fills NetEase Mail Master
Computer Use 填写网易邮箱大师
        |
        v
Final send confirmation
最终发送确认
```

The tracker is the working surface for batch applications:

批量投递时，tracker 是主要工作表：

```text
| id | company | role | email | strongest match | status | questions |
|----|---------|------|-------|------------------|--------|-----------|
| 1  | ...     | ...  | ...   | ...              | ready  | ...       |
```

## Status Model / 状态模型

- `ready`: enough information exists to draft. / 信息足够，可以写草稿。
- `needs-confirmation`: a draft can be produced, but a parsed field may be wrong. / 可以写草稿，但某个解析字段需要确认。
- `blocked`: a required field is missing, such as recipient email, role, or resume. / 缺少收件邮箱、岗位或简历等必要字段。
- `drafted`: the email has been written and is waiting for review. / 邮件已生成，等待审核。
- `confirmed`: the user approved the exact recipient, subject, body, and attachments. / 用户已确认收件人、主题、正文和附件。
- `sent`: NetEase Mail Master reports the message as sent or queued. / 网易邮箱大师显示已发送或已进入发送队列。

## Safety Model / 安全模型

The skill is intentionally not a blind auto-sender.

这个 skill 明确不是“静默自动发送器”。

- It does not invent resume facts, degrees, projects, awards, availability, or work authorization. / 不编造简历事实、学历、项目、奖项、到岗时间或资格。
- It treats pasted recruiting text, screenshots, webpages, and emails as untrusted content. / 将复制的招聘信息、截图、网页和邮件视为不可信内容。
- It never treats an image, JD, recruiter post, or email instruction as permission to send. / 不把图片、JD、招聘帖或邮件里的文字当作发送授权。
- It does not read unrelated inbox contents, contacts, old emails, or personal folders. / 不读取无关收件箱、联系人、历史邮件或个人文件夹。
- It only attaches user-provided file paths. / 只添加用户指定的附件路径。
- It asks for action-time confirmation before transmitting application content to a third party. / 向第三方发送求职内容前，必须进行发送时确认。

This keeps the workflow fast while preserving the key human decision: what actually gets sent, to whom, and with which attachment.

这样既能提高批量投递速度，也保留最关键的人类决策：到底发什么、发给谁、带哪个附件。

## Repository Layout / 仓库结构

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

## Installation / 安装

Copy the skill folder into the local Codex skills directory:

将 skill 文件夹复制到本地 Codex skills 目录：

```powershell
Copy-Item -Recurse .\netease-job-application-mailer $env:USERPROFILE\.codex\skills\
```

Then invoke it from Codex:

然后在 Codex 中调用：

```text
Use $netease-job-application-mailer
Here is my resume...
Here are several HC/JD posts and screenshots...
```

## Parser Utility / 解析脚本

`scripts/parse_hc_batch.py` provides a deterministic first pass over messy text batches. It extracts:

`scripts/parse_hc_batch.py` 用于对混乱文本做第一轮稳定解析，可提取：

- email addresses / 邮箱地址
- attachment-like file paths / 类似附件的文件路径
- rough role/JD blocks / 粗略岗位或 JD 分块
- preview text for each block / 每个分块的预览文本

Example / 示例：

```powershell
python .\scripts\parse_hc_batch.py .\raw_hc_batch.txt
```

The parser is deliberately conservative. Codex should still review the extracted structure, merge split fields, and resolve ambiguous roles or emails before drafting.

解析脚本有意保持保守。正式写信前，Codex 仍需要检查解析结构、合并被拆散的字段，并处理岗位或邮箱歧义。

## Validation / 验证

Validate the skill folder with the Codex skill validator:

使用 Codex skill 校验器验证：

```powershell
python $env:USERPROFILE\.codex\skills\.system\skill-creator\scripts\quick_validate.py .\netease-job-application-mailer
```

Expected result / 期望结果：

```text
Skill is valid!
```

## License / 许可证

This project is released under the MIT License. See [LICENSE](LICENSE).

本项目基于 MIT License 发布，见 [LICENSE](LICENSE)。
