---
name: find-skills
description: Helps users discover and install agent skills when they ask questions like "how do I do X", "find a skill for X", "is there a skill that can...", or express interest in extending capabilities. This skill should be used when the user is looking for functionality that might exist as an installable skill.
---

# Find Skills

This skill helps you discover and install skills from the open agent skills ecosystem.

## When to Use This Skill

Use this skill when the user:

- Asks "how do I do X" where X might be a common task with an existing skill
- Says "find a skill for X" or "is there a skill for X"
- Asks "can you do X" where X is a specialized capability
- Expresses interest in extending agent capabilities
- Wants to search for tools, templates, or workflows
- Mentions they wish they had help with a specific domain (design, testing, deployment, etc.)

## What is the Skills CLI?

The Skills CLI (`npx skills`) is the package manager for the open agent skills ecosystem. Skills are modular packages that extend agent capabilities with specialized knowledge, workflows, and tools.

**Key commands:**

- `npx skills find [query]` - Search for skills interactively or by keyword
- `npx skills add <package>` - Install a skill from GitHub or other sources
- `npx skills check` - Check for skill updates
- `npx skills update` - Update all installed skills

**Browse skills at:** https://skills.sh/

## How to Help Users Find Skills

### Step 1: Understand What They Need

When a user asks for help with something, identify:

1. The domain (e.g., React, testing, design, deployment)
2. The specific task (e.g., writing tests, creating animations, reviewing PRs)
3. Whether this is a common enough task that a skill likely exists

### Step 2: Search for Skills

Run the find command with a relevant query:

```bash
npx skills find [query]
```

For example:

- User asks "how do I make my React app faster?" → `npx skills find react performance`
- User asks "can you help me with PR reviews?" → `npx skills find pr review`
- User asks "I need to create a changelog" → `npx skills find changelog`

The command will return results like:

```
Install with npx skills add <owner/repo@skill>

vercel-labs/agent-skills@vercel-react-best-practices
└ https://skills.sh/vercel-labs/agent-skills/vercel-react-best-practices
```

### Step 3: Present Options to the User

When you find relevant skills, present them to the user with:

1. The skill name and what it does
2. The install command they can run
3. A link to learn more at skills.sh

Example response:

```
I found a skill that might help! The "vercel-react-best-practices" skill provides
React and Next.js performance optimization guidelines from Vercel Engineering.

To install it:
npx skills add vercel-labs/agent-skills@vercel-react-best-practices

Learn more: https://skills.sh/vercel-labs/agent-skills/vercel-react-best-practices
```

### Step 4: Offer to Install

If the user wants to proceed, you can install the skill for them:

```bash
npx skills add <owner/repo@skill> -g -y
```

The `-g` flag installs globally (user-level) and `-y` skips confirmation prompts.

## Common Skill Categories

When searching, consider these common categories:

| Category        | Example Queries                          |
| --------------- | ---------------------------------------- |
| Web Development | react, nextjs, typescript, css, tailwind |
| Testing         | testing, jest, playwright, e2e           |
| DevOps          | deploy, docker, kubernetes, ci-cd        |
| Documentation   | docs, readme, changelog, api-docs        |
| Code Quality    | review, lint, refactor, best-practices   |
| Design          | ui, ux, design-system, accessibility     |
| Productivity    | workflow, automation, git                |

## Tips for Effective Searches

1. **Use specific keywords**: "react testing" is better than just "testing"
2. **Try alternative terms**: If "deploy" doesn't work, try "deployment" or "ci-cd"
3. **Check popular sources**: Many skills come from `vercel-labs/agent-skills` or `ComposioHQ/awesome-claude-skills`

## Installing skills that are NOT in the `npx skills` ecosystem (direct GitHub monorepos)

Many skills ship as whole GitHub repos where the root `SKILL.md` is the entry point plus runtime support directories (methodology/, extractors/, references/, scripts/, schemas/). Installation recipe that worked in this environment:

1. Clone with `GIT_TERMINAL_PROMPT=0` (a guessed/wrong repo name 404s and git hangs on a credential prompt); verify the repo layout first — `SKILL.md` at repo root is the install target.
2. Copy ONLY the runtime necessities into `~/.hermes/skills/<skill-name>/`: root `SKILL.md` + support dirs the SKILL.md references + LICENSE. Skip dev/distribution material (website/, tests/, books/, benchmarks/, dist/, examples/ of finished products) — it is not needed at runtime and bloats the library.
3. Install script dependencies (Python scripts: PyYAML, jsonschema, …) and run the repo's self-check if it has one (e.g. `python3 scripts/<name>.py doctor`) until green.
4. Verify global registration with `skill_view(name)` — linked_files must list the copied scripts; `readiness_status: available` is the pass signal. A root SKILL.md with a `metadata.` block (non-hermes frontmatter) is fine; Hermes tolerates unknown metadata keys.
5. Clean up the scratch clone — keep the installed copy under ~/.hermes/skills/ as the source of truth.

Note: cangjie-skill and nuwa-skill were installed this way and are globally active under ~/.hermes/skills/.

### 多技能 monorepo：按需挑，不整包装

一个仓库常打包几十个 skill（`skills/<name>/SKILL.md` 各一份）。整包装会把从不用的全塞进库，拖慢索引也淹没真正的触发词。

0. **先评估再装**：读每个候选的 README，对照用户当前实际在做的项目、以及仍靠人工完成的环节，再给推荐；每条推荐一行理由，并明确列出"不建议装"的及原因（没付费广告账户就别装广告运维、没克隆需求就别装克隆套件）——用户要的是取舍，不是清单复读。
1. `git clone --depth 1` 到 scratch，`ls skills/` 看清单，挑 5-8 个（一个 skill 只解决一类任务，装多了反而互相抢触发）。
2. 只拷 `skills/<name>/` 到 `~/.hermes/skills/<分类>/<name>/`；`evals/`、`tests/` 是上游跑回归用的，不进运行时。
3. 装前验格式：`curl -sL https://raw.githubusercontent.com/<owner>/<repo>/HEAD/skills/<name>/SKILL.md | head -5` 必须能看到 `---` / `name:` / `description:`。Hermes 只读这两个字段，多余 `metadata:` 忽略。
4. 有些仓库的 skill 不在 `skills/`（可能在 `.agents/skills/`，主 skill 甚至只在官网按 manifest 分发）。`skills/` 路径 404 时先列仓库根：`curl -s https://api.github.com/repos/<owner>/<repo>/contents/` 找真实布局，再决定拷哪里，或改走 `npx -y skills@latest add <官网地址> --skill <name> --agent claude-code --global --copy --yes`（落到 `~/.claude/skills/` 后再 rsync 进 `~/.hermes/skills/<分类>/`）。

### 装完必须实跑一次

`skills_list(category=...)` 能看到名字 ≠ 能用；`readiness_status: available` 只说明 frontmatter 合法。挑一个最小真实任务跑通再收工：检测类扫一段真文本、画图类出一张真图、视频类渲染一帧。

跑不通时先分清是**skill 本身**的问题还是**宿主项目脚手架**的问题——Node/React 类工具常在项目侧踩 ESM 坑（`package.json` 缺 `"type": "module"` → webpack 报 `'import' and 'export' may appear only with 'sourceType: module'`；ESM 下相对 import 必须带扩展名 `./Root.jsx`），补项目配置就能跑，别误判成 skill 坏了。反过来，渲染出来的画面是空的，先看是不是自己把动画起始帧（`opacity=0` / `scale=0`）当成了成品帧，再怀疑工具。

## Installing vendored ZIP-archive skills (official download link, no git repo)

Some vendors ship a skill as a plain ZIP (e.g. a `https://<vendor>/skills/<name>-<ver>.zip`) rather than a git repo. Same goal as the monorepo recipe — get only the runtime tree into `~/.hermes/skills/<skill-name>/` — but the source and the security posture differ:

1. Download to scratch, then unzip EXCLUDING editor/distribution noise in one pass: `unzip -q pkg.zip -d dir -x "__MACOSX/*" "*.DS_Store"`. macOS-authored packages carry a `__MACOSX/` shadow tree and `.DS_Store` files that are pure bloat.
2. Delete any `.history/` directory the vendor shipped — it is an editor's local revision cache (duplicate copies of every script), not runtime material.
3. Security-review the scripts BEFORE installing, not after. Gate on three things: (a) every outbound URL — allow only the vendor's own API host plus endpoints the docs justify (e.g. an upload flow legitimately needs the vendor's object-storage host); (b) credentials come from env vars or a user config path, never hardcoded; (c) any `child_process`/`exec`/`spawn`/`eval` call only invokes the runtime interpreter on the package's own script, not a downloaded payload. Report the verdict, then install only the runtime files.
4. If the package's own `meta.json` declares `required_binaries` (e.g. node >= 18), verify the interpreter version before wiring credentials.

## Verify a vendored skill by calling its real API, not by trusting its docs

Installing a skill that wraps a third-party API is not done until one real call returns success through the skill's OWN code path (env-var or config-file credential loading, not credentials passed explicitly on the command line). Two pitfalls cost real time here:

- **A bundled `SKILL.md` example can name a stale endpoint.** Before concluding the credentials are bad, grep the package's bundled API reference doc for the live endpoint paths and retry those. A 404 on an endpoint copied from the top-level doc is a documentation rot signal, not an auth failure.
- **Empty stdout can mean the wrapper dropped the HTTP status, not that auth passed.** A thin wrapper that does `return await res.text()` discards the status code, so a 404/400 surfaces as a silent empty result. Probe the endpoint directly (curl with `-w '\nHTTP_STATUS=%{http_code}'`) to see the real status and error body before diagnosing.
- **A `400` with a field-validation message is PROOF auth works.** `code:51 invalid ...Ids: must contain between 1 and 20 items` means the request was authenticated and routed to a real handler that then rejected the body — the credentials are fine, only the parameters need the required fields. Do not mistake this class of error for a credential problem.

Store credentials at the path the skill natively reads (e.g. `~/.config/<vendor>/{client_id,api_key}`, mode 0600) so the skill's own loader picks them up; tighten the source key file from 0644 to 0600 so plaintext keys are not world-readable.

## When No Skills Are Found

If no relevant skills exist:

1. Acknowledge that no existing skill was found
2. Offer to help with the task directly using your general capabilities
3. Suggest the user could create their own skill with `npx skills init`

Example:

```
I searched for skills related to "xyz" but didn't find any matches.
I can still help you with this task directly! Would you like me to proceed?

If this is something you do often, you could create your own skill:
npx skills init my-xyz-skill
```
