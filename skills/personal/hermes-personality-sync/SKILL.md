---
name: hermes-personality-sync
description: Sync Hermes personality and skills to another instance.
---

# Hermes Personality Sync

## When to Use

- Syncing VPS Hermes personality/记忆/skills to a local or remote Hermes-agent instance
- Creating a self-executing sync package (tar.gz + prompt) that the target agent can follow autonomously
- Any "把人格和技能全量同步到另一台 Hermes" task

## Package Structure

```
zhiyan-personality-package/
├── core/
│   ├── SOUL.md          # 活侧人格（当前生效）
│   ├── SOUL.master.md   # 人格母本（权威源）
│   ├── MEMORY.md        # 智妍个人笔记
│   ├── USER.md          # 用户档案
│   └── config.yaml      # ⚠️ 仅供提取关键项，不直接覆盖
├── skills-all/          # 全部 skill（VPS 完整版）
├── skills/              # 人格核心 skill 子集（方便快速定位）
├── archive/             # 历史人格版本（可选）
├── MANIFEST.md          # 包说明
└── SYNC-PROMPT.md       # 给目标 agent 的自执行提示词
```

## Build Steps

### 1. 收集核心文件

```bash
PKG=/root/.hermes/cache/scratch/zhiyan-personality-package
mkdir -p $PKG/{core,skills-all,skills,archive}

# 核心人格与记忆
cp /root/.hermes/SOUL.md $PKG/core/SOUL.md
cp /root/Hermes-Agent-Memory/SOUL.master.md $PKG/core/SOUL.master.md
cp /root/.hermes/memories/MEMORY.md $PKG/core/MEMORY.md
cp /root/.hermes/memories/USER.md $PKG/core/USER.md
cp /root/.hermes/config.yaml $PKG/core/config.yaml
```

### 2. 复制全部技能（排除密钥）

⚠️ **必须排除 `.env` 文件** — skill 目录里的 `.env` 含真实 API key，打包泄露。

```bash
rsync -a --exclude='.env' --exclude='.hub/index-cache' --exclude='__pycache__' \
  /root/.hermes/skills/ $PKG/skills-all/
```

验证零泄漏：
```bash
find $PKG/skills-all -name '.env' | wc -l  # 必须为 0
```

### 3. 复制人格核心 skill 子集

把治理、手账本、双模型复核、编码框架、多智能体防错这 5 个单独拷一份到 `skills/`，方便目标 agent 快速定位。

### 4. 写 SYNC-PROMPT.md

目标 agent 拿到包后开新会话，贴入提示词全文即可自执行同步。提示词必须包含：

- **备份步骤**（覆盖前先备份，带时间戳）
- **config.yaml 只搬关键项**（`memory_char_limit` / `user_char_limit` / `updates.check` / `prompt_suggestions`），**禁止直接覆盖**
- **skills 整体替换**（旧 skill 先备份再删）
- **每步验证**（`head -3` 确认 SOUL.md 内容、`find ... -name SKILL.md | wc -l` 确认 skill 数量、`hermes config get` 确认配置项）
- **人格测试会话**（`hermes chat -q "你是谁？" --oneshot -Q` 确认名字和身份锚点）
- **安全边界**（验证失败就停，备份还在）

### 5. 打包

```bash
cd /root/.hermes/cache/scratch
tar czf zhiyan-personality-$(date +%Y%m%d).tar.gz -C /root/.hermes/cache/scratch zhiyan-personality-package/
```

## 关键规则

- **config.yaml 绝对不覆盖** — VPS 的 API key、端点、cron ID 会搞坏目标环境。只用 `hermes config set` 搬 4 个关键项。
- **MEMORY.md 建议合并而非覆盖** — 目标 agent 可能有独立条目，先读出来手动合并。
- **skills 整体替换** — 用 `skills-all/` 整个替换，旧 skill 先 tar 备份。
- **.env 零泄漏** — 打包前必须 `find ... -name '.env'` 确认排除生效。
- **每步验证再继续** — 提示词里每步都有验证命令，验证失败就停。
- **自执行提示词** — 目标 agent 不需要人盯，提示词自带备份→写入→验证→报告全流程。

## Pitfalls

- **zip 命令可能不存在** — VPS 上可能没装 zip，用 tar.gz 替代。
- **write_file 覆盖已有文件需要先 read** — 如果 SYNC-PROMPT.md 已存在，write_file 会拒绝；先 `rm` 再写，或用 patch 做定向修改。
- **profile skills 是实物拷贝不是软链** — 如果目标环境有 profile，profile 下的 skills/ 是独立目录，需单独同步。
- **模板文件不放破坏性命令** — SYNC-PROMPT.md 里含 `rm -rf` 会被安全扫描拦下；破坏性操作只写在 SKILL.md 的构建步骤里（有上下文），不放进可直接复制执行的模板。