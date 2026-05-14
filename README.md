# hermes-timestamp-injector

Hermes Agent plugin that prepends the current timestamp to every user message.

```
[Current time: Monday, May 14, 2026 11:32 PM]

<user message>
```

**Why?** The agent always knows the current time without spending a tool call on `date`.

---

## Features

- **Inject timestamp** per message — `[Current time: Day, Month DD, YYYY HH:MM AM/PM]`
- **Auto-survives updates** — no gateway/run.py modification needed
- **Toggle via env** — `HERMES_GATEWAY_TIMESTAMPS=1` (default ON)
- **Toggle via config** — `gateway_timestamps: true|false` in `~/.hermes/config.yaml`

---

## Installation

### Option 1: Clone into plugins directory (recommended)

```bash
git clone https://github.com/willy-scr/hermes-timestamp-injector.git ~/.hermes/plugins/timestamp-injector
```

### Option 2: Add to existing config

```yaml
# ~/.hermes/config.yaml
plugins:
  enabled:
    - timestamp-injector
```

Or via hermes CLI:
```bash
hermes plugins enable timestamp-injector
```

---

## Configuration

### Env var (all profiles)
```bash
HERMES_GATEWAY_TIMESTAMPS=1   # ON
HERMES_GATEWAY_TIMESTAMPS=0   # OFF
```

### config.yaml (per profile)
```yaml
gateway_timestamps: true   # ON
gateway_timestamps: false  # OFF
```

---

## Uninstallation

```bash
rm -rf ~/.hermes/plugins/timestamp-injector
# Remove from config.yaml if added manually
```

---

## How it works

Uses the `pre_gateway_dispatch` hook — rewrites `event.text` before it reaches the agent. This happens at the gateway level before auth and session routing, so it's invisible to the rest of the pipeline.

```
User message → pre_gateway_dispatch hook → inject timestamp → agent
```

---

## Requirements

- Hermes Agent (NousResearch/hermes-agent)
- Python 3.11+
- PyYAML (already bundled with Hermes)

---

## License

MIT