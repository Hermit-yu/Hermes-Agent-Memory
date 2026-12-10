# OpenAI-compatible provider wiring

Use this when Horizon needs an existing OpenAI-compatible gateway rather than one of its built-in provider defaults.

## Configuration

Horizon uses the OpenAI client when `ai.provider` is `openai`. Set all three fields together:

```json
{
  "provider": "openai",
  "model": "<gateway model id>",
  "base_url": "https://<gateway-host>/v1",
  "api_key_env": "<ENVIRONMENT_VARIABLE_NAME>"
}
```

`base_url` is the API root ending in `/v1`, not the full `/chat/completions` endpoint. `api_key_env` is the name of an environment variable, never the secret itself. Do not invent a provider enum for a gateway that implements the OpenAI protocol.

For the existing Agnes gateway, the known compatible settings are:

- provider: `openai`
- model: `agnes-3.0-flash`
- base URL: `https://apihub.agnes-ai.com/v1`
- key variable: `HERMES_CUSTOM_APIHUB_AGNES_AI_COM_API_KEY`

Keep user-selected model IDs unchanged unless the user asks to change them. Never print or log the key.

## Docker secret injection

A variable available in the host shell is not automatically available inside a container. Prefer a dedicated env file containing only the required key over mounting the full host `.env` or copying secrets into application config:

```bash
install -d -m 700 /etc/horizon
# Write only KEY_NAME=<secret> from the existing secret source without echoing it.
chmod 600 /etc/horizon/horizon.env
```

Then attach that file to the Compose service:

```yaml
env_file:
  - /etc/horizon/horizon.env
```

Verify the file's owner/mode and that Compose resolves the variable, without printing the resolved value. Rebuild the image after source changes; config-only edits do not require a rebuild.

## Gateway-specific headers

If the gateway's WAF rejects the SDK's default User-Agent while an authorized request with a browser-like User-Agent succeeds, add a browser-like `default_headers` value only when the configured base URL matches that gateway host. Keep the behavior host-scoped; do not change headers for OpenAI or unrelated providers. Retest through Horizon's own SDK client because a `curl` success does not prove the SDK sends equivalent headers.

## Verification sequence

1. Validate the JSON against Horizon's current `AIConfig` and run `validate_config` in the same runtime used for execution.
2. Confirm the secret variable is present in the container without printing its value.
3. Make one minimal completion through `create_ai_client(AIConfig(...))` in the container's installed Python environment. For Docker, invoke the project's runtime (for example `docker compose run --rm --entrypoint uv <service> run python -c ...`); do not use host `python` unless it shares the project dependencies and secret environment.
4. Require a successful HTTP response and parseable completion before starting a costly full pipeline.
5. Run the requested pipeline and separately verify its exit status and output artifacts. A successful smoke completion proves model connectivity, not end-to-end pipeline completion; a Compose one-shot job normally exits after its command completes.

Report config validity, model connectivity, and full pipeline completion as separate states. If the full run times out, do not call it successful merely because the smoke test passed.
