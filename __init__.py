"""timestamp-injector — Hermes plugin that prepends current time to every user message.

Hook: pre_gateway_dispatch — rewrites event.text to prepend timestamp.
    Returns: [{"action": "rewrite", "text": "[Current time: ...]\n\n" + original}]

Toggle: HERMES_GATEWAY_TIMESTAMPS=1 env (default ON)
        gateway_timestamps: true|false in ~/.hermes/config.yaml
"""
from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any

import yaml

logger = logging.getLogger(__name__)

_CONFIG_PATH = Path.home() / ".hermes" / "config.yaml"
_ENABLED_DEFAULT = True  # default ON unless explicitly set to false


def _load_config() -> dict:
    """Read gateway config from ~/.hermes/config.yaml."""
    if not _CONFIG_PATH.exists():
        return {}
    try:
        with open(_CONFIG_PATH, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except Exception:
        return {}


def _is_enabled() -> bool:
    """Check if timestamps injection is enabled."""
    env_val = os.environ.get("HERMES_GATEWAY_TIMESTAMPS", "").strip().lower()
    if env_val:
        return env_val in {"1", "true", "yes", "on"}

    config = _load_config()
    val = config.get("gateway_timestamps")
    if val is not None:
        return bool(val)
    # Also check nested gateway.timestamps
    gateway_section = config.get("gateway", {})
    if isinstance(gateway_section, dict):
        val = gateway_section.get("timestamps")
        if val is not None:
            return bool(val)
    return _ENABLED_DEFAULT


def _get_timestamp_str() -> str:
    """Generate human-readable current timestamp in English."""
    from datetime import datetime
    import locale

    now = datetime.now()
    try:
        locale.setlocale(locale.LC_TIME, "en_US.UTF-8")
    except Exception:
        try:
            locale.setlocale(locale.LC_TIME, "en_GB.UTF-8")
        except Exception:
            pass

    return now.strftime("%A, %B %d, %Y %I:%M %p")


def on_pre_gateway_dispatch(
    event: Any,
    gateway: Any = None,
    session_store: Any = None,
    **_: Any,
) -> list[dict] | None:
    """
    pre_gateway_dispatch hook — inject timestamp into user messages.

    Runs before auth check so system users can be handled.
    Returns list with rewrite action, or empty list to continue normal dispatch.

    Returns:
        [{"action": "rewrite", "text": new_text}] to replace event.text
        [] (empty) when disabled or event is internal
    """
    # Skip internal events (background process notifications, etc.)
    if getattr(event, "internal", False):
        return []

    if not _is_enabled():
        return []

    # Only rewrite user messages (check message source/type)
    # Skip empty messages
    text = getattr(event, "text", "") or ""
    if not text.strip():
        return []

    ts = _get_timestamp_str()
    new_text = f"[Current time: {ts}]\n\n{text}"

    return [{"action": "rewrite", "text": new_text}]


# ─── Convenience: check current status ──────────────────────────────────────

def is_enabled() -> bool:
    """Public check for current timestamp injection status."""
    return _is_enabled()


def toggle(enabled: bool | None = None) -> bool:
    """
    Toggle timestamp injection on/off.
    If enabled is None, flips the current state.
    Returns the new state.
    """
    current = _is_enabled()
    if enabled is None:
        enabled = not current
    _write_timestamp_config(bool(enabled))
    return bool(enabled)


def _write_timestamp_config(enabled: bool) -> None:
    """Write gateway_timestamps to config.yaml."""
    import tempfile
    config = _load_config()
    config["gateway_timestamps"] = enabled

    try:
        from fsspec.utils import atomic_write as _atomic_write
        tmp = tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False, encoding='utf-8')
        try:
            yaml.safe_dump(config, tmp, default_flow_style=False)
            tmp.close()
            _atomic_write(tmp.name, _CONFIG_PATH)
            return
        finally:
            try:
                os.unlink(tmp.name)
            except Exception:
                pass
    except Exception:
        pass

    with open(_CONFIG_PATH, 'w', encoding='utf-8') as f:
        yaml.safe_dump(config, f, default_flow_style=False)


__all__ = ["on_pre_gateway_dispatch", "is_enabled", "toggle"]