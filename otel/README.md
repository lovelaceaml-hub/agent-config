# Usage telemetry (where work ran, tokens, cost)

Send Claude Code and Codex usage to one free Grafana Cloud (or SigNoz) account. Prompts are never exported: leave
`OTEL_LOG_USER_PROMPTS` unset for Claude Code and `log_user_prompt = false` for Codex, so patient details never leave
the machine through telemetry.

## Claude Code (Mac): add to the `env` block of `~/.claude/settings.json`

```json
"CLAUDE_CODE_ENABLE_TELEMETRY": "1",
"OTEL_METRICS_EXPORTER": "otlp",
"OTEL_LOGS_EXPORTER": "otlp",
"OTEL_EXPORTER_OTLP_PROTOCOL": "http/protobuf",
"OTEL_EXPORTER_OTLP_ENDPOINT": "<Grafana OTLP endpoint>"
```

and at the top level, so the auth token stays in the Keychain instead of the settings file:

```json
"otelHeadersHelper": "/Users/anthony/Projects/agent-config/otel/headers-helper.sh"
```

Store the token once (Anthony runs this; the agent never sees the value):
`security add-generic-password -s grafana-otlp -a anthony -w` (it prompts for the `Basic …` value).

Settings are read at startup, so new sessions pick it up. Source: https://code.claude.com/docs/en/monitoring-usage

## Codex: `~/.codex/config.toml` (VERIFY the exact keys against the current Codex config reference)

```toml
[otel]
environment = "mac"
log_user_prompt = false
exporter = { otlp-http = { endpoint = "<Grafana OTLP endpoint>/v1/logs", protocol = "binary" } }
```
