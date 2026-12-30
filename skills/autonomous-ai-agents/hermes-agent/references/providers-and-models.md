# Providers & Model Aliases

Set via `hermes model` (picker) or `hermes setup`. 35+ provider profiles ship as
plugins under `plugins/model-providers/`; user plugins of the same name override.
Full docs: https://hermes-agent.nousresearch.com/docs/integrations/providers

### Providers

| Provider | Auth | Key env var(s) |
|----------|------|----------------|
| openrouter | API key | `OPENROUTER_API_KEY` |
| anthropic | API key | `ANTHROPIC_API_KEY` (also `CLAUDE_CODE_OAUTH_TOKEN`) |
| nous | OAuth device code | `hermes auth add nous` (or `NOUS_API_KEY`) |
| openai-codex | OAuth | `hermes auth add openai-codex` |
| qwen-oauth | OAuth | `hermes auth add qwen-oauth` |
| minimax-oauth | OAuth | `hermes auth add minimax-oauth` |
| copilot | Token | `COPILOT_GITHUB_TOKEN` / `GH_TOKEN` (Copilot device flow — `gh auth login` tokens do NOT work) |
| copilot-acp | External CLI | Copilot CLI on PATH or `COPILOT_CLI_PATH` |
| gemini | API key | `GOOGLE_API_KEY` or `GEMINI_API_KEY` |
| xai | API key | `XAI_API_KEY` (SuperGrok OAuth also supported) |
| deepseek | API key | `DEEPSEEK_API_KEY` |
| zai (GLM) | API key | `GLM_API_KEY` / `ZAI_API_KEY` |
| minimax / minimax-cn | API key | `MINIMAX_API_KEY` / `MINIMAX_CN_API_KEY` |
| kimi-coding / -cn | API key | `KIMI_API_KEY` / `KIMI_CN_API_KEY` |
| alibaba (+coding-plan) | API key | `DASHSCOPE_API_KEY` / `ALIBABA_CODING_PLAN_API_KEY` |
| xiaomi | API key | `XIAOMI_API_KEY` |
| huggingface | Token | `HF_TOKEN` |
| fireworks / novita / nvidia / deepinfra / gmi / arcee / stepfun / upstage / kilocode / ai-gateway / opencode-zen / opencode-go / ollama-cloud | API key | `<NAME>_API_KEY` |
| bedrock / vertex / azure-foundry | Cloud SDK / key | AWS SDK creds / Vertex ADC / `AZURE_FOUNDRY_API_KEY` |
| custom | Config | `model.base_url` + `model.api_key` in config.yaml |

Multiple credentials per provider pool and rotate automatically (`hermes auth`).
Fallback chain when the primary fails: `hermes fallback add|remove|list`.

Fallback pitfalls (verified 2026-12-29):
- 用户说「加备用模型」时先分清两种：同一 provider 的另一个模型（往 `fallback_providers` 加一条，`provider` 用现有 `custom_providers` 的 name）还是**新 provider**（要先有对应 key，如 `DEEPSEEK_API_KEY` / `GLM_API_KEY` / `KIMI_API_KEY` / `DASHSCOPE_API_KEY` / `GOOGLE_API_KEY`）。先问一句再动手，别默认是前者。
- 提议候选前先探活：拿该 provider 的凭据打最小 `POST <base_url>/chat/completions`（`max_tokens: 16`），403/429 的不要写进推荐；OpenRouter 免费档可用 `/api/v1/key` 和 `/api/v1/models` 先筛出免费模型。
- `fallback_providers[].provider` must match a `custom_providers` `name` (lowercased; alias = the raw name). An invented slug like `agnes-ai` resolves to nothing — the entry silently becomes `Unknown provider`, so the whole fallback is dead. `hermes fallback list` still prints it, so only `hermes fallback check --live` proves it works (`ok ok ok ready`).
- `config.yaml` is locked to file tools; edit list items via `hermes config set fallback_providers.0.provider <name>` (dotted index works for get/set).
- Edits to `fallback_providers` apply mid-uptime, no gateway restart needed.

### User-defined model aliases

Work with `/model <name>` in CLI and every gateway platform. Resolved by
`hermes_cli/model_switch.py::resolve_alias()`; user aliases are checked BEFORE
the built-in table, so a user `sonnet`/`grok` shadows the built-in.

```yaml
# Full form
model_aliases:
  fav:
    model: claude-sonnet-4.6
    provider: anthropic
  local-qwen:
    model: qwen3.5:397b
    provider: custom
    base_url: "https://ollama.com/v1"
  theta:
    model: theta-1
    provider: custom
    base_url: "https://theta.example.com/v1"
    key_env: THETA_API_KEY        # or: api_key: "${THETA_API_KEY}"

# Short form ("provider/model"), also via CLI:
#   hermes config set model.aliases.fav openrouter/anthropic/claude-sonnet-4.6
model:
  aliases:
    fav: openrouter/anthropic/claude-sonnet-4.6
```

`/model fav` — session-scoped; add `--global` to persist as default.

An alias with its own `base_url` authenticates with its own credential
(`api_key`, which also accepts a `"${VAR}"` reference, or `key_env`). With
neither set the key is resolved from the alias HOST, never carried over from
the provider that was active before the switch.

Built-in aliases (catalog-resolved against the active provider): `sonnet`,
`opus`, `haiku`, `claude`, `gpt5`, `gpt`, `codex`, `o3`, `o4`, `gemini`,
`deepseek`, `grok`, `llama`, `qwen`, `minimax`, `nemotron`, `kimi`, `glm`,
`step`, `mimo`, `trinity`.

Concrete openai-compatible custom pattern (SenseNova-style; extends the `theta`/`local-qwen` examples above):
  `provider: custom`; `base_url: "https://token.sensenova.cn/v1"`; `key_env: SENSENOVA_API_KEY`
  The env var lives in `~/.hermes/.env` (`SENSENOVA_API_KEY=***`); never put the literal key in `config.yaml`. After writing `.env`, verify with `curl -H "Authorization: Bearer $SENSENOVA_API_KEY" https://token.sensenova.cn/v1/chat/completions -d '{"model":"sensenova-6.8-flash-lite",...}'` before trusting `/model <alias>`.

Editing `.env` secrets: rewrite line-by-line in Python; sed/awk silently corrupt keys with quotes/backslashes. Confirm sha256 of each secret against the source file after rewrite — a mangled line can pass a length check while carrying the wrong value.
