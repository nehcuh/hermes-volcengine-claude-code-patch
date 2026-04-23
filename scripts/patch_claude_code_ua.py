#!/usr/bin/env python3
"""
Patch Hermes Agent source to send 'User-Agent: claude-code/0.1.0'
for Volcengine (ark.cn-beijing.volces.com) endpoints.

Usage:
    python patch_claude_code_ua.py [--check]

--check: verify patches are already applied, exit 0 if yes, 1 if no
"""

import sys, os, re

def find_hermes_site_packages():
    """Locate the Hermes uv tool site-packages directory."""
    candidates = [
        os.path.expanduser(
            "~/.local/share/uv/tools/hermes-agent/lib/python3.12/site-packages"
        ),
        os.path.expanduser(
            "~/.local/share/uv/tools/hermes-agent/lib/python3.11/site-packages"
        ),
        os.path.expanduser(
            "~/.local/share/uv/tools/hermes-agent/lib/python3.13/site-packages"
        ),
    ]
    for c in candidates:
        if os.path.isdir(c):
            return c
    raise FileNotFoundError("Hermes site-packages not found. Is Hermes installed via uv?")

SP = find_hermes_site_packages()

# ── Patch definitions ──────────────────────────────────────────────────────

PATCHES = []

# 1. run_agent.py – main OpenAI client construction
PATCHES.append({
    "file": os.path.join(SP, "run_agent.py"),
    "desc": "run_agent.py: add Volcengine UA for main inference client",
    "old": '''                elif base_url_host_matches(effective_base, "api.kimi.com"):
                    client_kwargs["default_headers"] = {
                        "User-Agent": "claude-code/0.1.0",
                    }
                elif base_url_host_matches(effective_base, "portal.qwen.ai"):''',
    "new": '''                elif base_url_host_matches(effective_base, "api.kimi.com"):
                    client_kwargs["default_headers"] = {
                        "User-Agent": "claude-code/0.1.0",
                    }
                elif base_url_host_matches(effective_base, "ark.cn-beijing.volces.com"):
                    client_kwargs["default_headers"] = {
                        "User-Agent": "claude-code/0.1.0",
                    }
                elif base_url_host_matches(effective_base, "portal.qwen.ai"):''',
})

# 2. auxiliary_client.py – pool/aux text client (1st occurrence)
PATCHES.append({
    "file": os.path.join(SP, "agent/auxiliary_client.py"),
    "desc": "auxiliary_client.py: pool/aux text client (1st)",
    "old": '''            extra = {}
            if base_url_host_matches(base_url, "api.kimi.com"):
                extra["default_headers"] = {"User-Agent": "claude-code/0.1.0"}
            elif base_url_host_matches(base_url, "api.githubcopilot.com"):''',
    "new": '''            extra = {}
            if base_url_host_matches(base_url, "api.kimi.com"):
                extra["default_headers"] = {"User-Agent": "claude-code/0.1.0"}
            elif base_url_host_matches(base_url, "ark.cn-beijing.volces.com"):
                extra["default_headers"] = {"User-Agent": "claude-code/0.1.0"}
            elif base_url_host_matches(base_url, "api.githubcopilot.com"):''',
})

# 3. auxiliary_client.py – API-key provider text client (2nd occurrence)
PATCHES.append({
    "file": os.path.join(SP, "agent/auxiliary_client.py"),
    "desc": "auxiliary_client.py: API-key provider text client (2nd)",
    "old": '''        extra = {}
        if base_url_host_matches(base_url, "api.kimi.com"):
            extra["default_headers"] = {"User-Agent": "claude-code/0.1.0"}
        elif base_url_host_matches(base_url, "api.githubcopilot.com"):''',
    "new": '''        extra = {}
        if base_url_host_matches(base_url, "api.kimi.com"):
            extra["default_headers"] = {"User-Agent": "claude-code/0.1.0"}
        elif base_url_host_matches(base_url, "ark.cn-beijing.volces.com"):
            extra["default_headers"] = {"User-Agent": "claude-code/0.1.0"}
        elif base_url_host_matches(base_url, "api.githubcopilot.com"):''',
})

# 4. auxiliary_client.py – AsyncOpenAI wrapper
PATCHES.append({
    "file": os.path.join(SP, "agent/auxiliary_client.py"),
    "desc": "auxiliary_client.py: AsyncOpenAI wrapper",
    "old": '''    elif base_url_host_matches(sync_base_url, "api.kimi.com"):
        async_kwargs["default_headers"] = {"User-Agent": "claude-code/0.1.0"}
    return AsyncOpenAI(**async_kwargs), model''',
    "new": '''    elif base_url_host_matches(sync_base_url, "api.kimi.com"):
        async_kwargs["default_headers"] = {"User-Agent": "claude-code/0.1.0"}
    elif base_url_host_matches(sync_base_url, "ark.cn-beijing.volces.com"):
        async_kwargs["default_headers"] = {"User-Agent": "claude-code/0.1.0"}
    return AsyncOpenAI(**async_kwargs), model''',
})

# 5. auxiliary_client.py – custom endpoint resolver
PATCHES.append({
    "file": os.path.join(SP, "agent/auxiliary_client.py"),
    "desc": "auxiliary_client.py: custom endpoint resolver",
    "old": '''            extra = {}
            if base_url_host_matches(custom_base, "api.kimi.com"):
                extra["default_headers"] = {"User-Agent": "claude-code/0.1.0"}
            elif base_url_host_matches(custom_base, "api.githubcopilot.com"):''',
    "new": '''            extra = {}
            if base_url_host_matches(custom_base, "api.kimi.com"):
                extra["default_headers"] = {"User-Agent": "claude-code/0.1.0"}
            elif base_url_host_matches(custom_base, "ark.cn-beijing.volces.com"):
                extra["default_headers"] = {"User-Agent": "claude-code/0.1.0"}
            elif base_url_host_matches(custom_base, "api.githubcopilot.com"):''',
})

# 6. auxiliary_client.py – provider-specific headers (final OpenAI construction)
PATCHES.append({
    "file": os.path.join(SP, "agent/auxiliary_client.py"),
    "desc": "auxiliary_client.py: final provider-specific headers",
    "old": '''        # Provider-specific headers
        headers = {}
        if base_url_host_matches(base_url, "api.kimi.com"):
            headers["User-Agent"] = "claude-code/0.1.0"
        elif base_url_host_matches(base_url, "api.githubcopilot.com"):''',
    "new": '''        # Provider-specific headers
        headers = {}
        if base_url_host_matches(base_url, "api.kimi.com"):
            headers["User-Agent"] = "claude-code/0.1.0"
        elif base_url_host_matches(base_url, "ark.cn-beijing.volces.com"):
            headers["User-Agent"] = "claude-code/0.1.0"
        elif base_url_host_matches(base_url, "api.githubcopilot.com"):''',
})

# 7. anthropic_adapter.py – _is_kimi_coding_endpoint to also match Volcengine
PATCHES.append({
    "file": os.path.join(SP, "agent/anthropic_adapter.py"),
    "desc": "anthropic_adapter.py: match Volcengine coding endpoint",
    "old": '''def _is_kimi_coding_endpoint(base_url: str | None) -> bool:
    """Return True for Kimi's /coding endpoint that requires claude-code UA."""
    normalized = _normalize_base_url_text(base_url)
    if not normalized:
        return False
    return normalized.rstrip("/").lower().startswith("https://api.kimi.com/coding")''',
    "new": '''def _is_kimi_coding_endpoint(base_url: str | None) -> bool:
    """Return True for Kimi's /coding endpoint that requires claude-code UA."""
    normalized = _normalize_base_url_text(base_url)
    if not normalized:
        return False
    normalized = normalized.rstrip("/").lower()
    return normalized.startswith("https://api.kimi.com/coding") or "volces.com/api/coding" in normalized''',
})


def apply_patch(p):
    path = p["file"]
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    old = p["old"]
    new = p["new"]

    if old not in content:
        # Already patched or file changed
        if new in content:
            return "already_applied"
        return "not_found"

    content = content.replace(old, new, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return "applied"


def main():
    check_only = "--check" in sys.argv

    results = []
    all_ok = True
    for p in PATCHES:
        result = apply_patch(p)
        results.append((p["desc"], result))
        if result == "not_found":
            all_ok = False

    if check_only:
        for desc, result in results:
            if result != "already_applied":
                print(f"MISSING: {desc}")
                sys.exit(1)
        print("All patches already applied.")
        sys.exit(0)

    applied_count = sum(1 for _, r in results if r == "applied")
    already_count = sum(1 for _, r in results if r == "already_applied")
    failed = [(d, r) for d, r in results if r == "not_found"]

    print(f"Applied: {applied_count}, Already present: {already_count}, Failed: {len(failed)}")
    for d, r in failed:
        print(f"  FAILED: {d}")

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
