#!/bin/bash
# otelHeadersHelper for Claude Code: prints the OTLP auth header as JSON, reading the token from the macOS Keychain.
token=$(security find-generic-password -s grafana-otlp -a anthony -w 2>/dev/null) || exit 1
jq -n --arg t "$token" '{Authorization: $t}'
