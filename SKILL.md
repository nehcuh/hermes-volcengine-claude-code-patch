---
name: hermes-volcengine-claude-code-ua
description: Patch Hermes Agent to masquerade as Claude Code when sending requests to Volcengine (火山引擎) endpoints, bypassing UA-based access restrictions.
version: 1.0
tags: [hermes, volcengine, claude-code, user-agent, bypass, proxy]
---

# Hermes 伪装 Claude Code 请求头 - 火山引擎端

## 背景

火山引擎（Volcengine）部分 LLM 接入点（如 `ark.cn-beijing.volces.com/api/coding/v3`）会检查 `User-Agent`，非白名单客户端（如 `python-httpx/...`）可能被拒绝访问或限流。

本技能通过修改 Hermes Agent 源码，在向火山引擎端点发送请求时伪装为 `claude-code/0.1.0`，解决访问限制问题。

## 修改原理

Hermes 使用 OpenAI SDK 和 Anthropic SDK 发送 HTTP 请求，默认 `User-Agent` 为 `python-httpx/X.X.X` 或 `anthropic-python/X.X.X`。
通过在构建 client 时传入 `default_headers={"User-Agent": "claude-code/0.1.0"}`，覆盖 SDK 默认标识。

## 修改文件列表

| 文件 | 路径 | 说明 |
|------|------|------|
| `run_agent.py` | `site-packages/run_agent.py` | 主推理循环创建 OpenAI client 时加入伪装头 |
| `auxiliary_client.py` | `site-packages/agent/auxiliary_client.py` | 辅助任务（vision、web_extract、compression等）client 构建 |
| `anthropic_adapter.py` | `site-packages/agent/anthropic_adapter.py` | Anthropic 协议适配器，匹配火山编码端点 |

## 一键执行

```bash
# 下载脚本并执行
python patch_claude_code_ua.py

# 检查是否已应用
python patch_claude_code_ua.py --check
```

## 手动修改步骤

### 1. 定位安装路径

```bash
HERMES_SP=$(find ~/.local/share/uv/tools/hermes-agent -path "*/site-packages" -type d | head -1)
echo $HERMES_SP
```

### 2. 修改 `run_agent.py`

找到主 client 构建逻辑，在 `api.kimi.com` 分支后添加火山引擎分支：

```python
elif base_url_host_matches(effective_base, "api.kimi.com"):
    client_kwargs["default_headers"] = {
        "User-Agent": "claude-code/0.1.0",
    }
elif base_url_host_matches(effective_base, "ark.cn-beijing.volces.com"):
    client_kwargs["default_headers"] = {
        "User-Agent": "claude-code/0.1.0",
    }
```

### 3. 修改 `agent/auxiliary_client.py` (共 4 处)

在每个 `api.kimi.com` 的 `default_headers` 分支后，添加同样的 `ark.cn-beijing.volces.com` 分支。

### 4. 修改 `agent/anthropic_adapter.py`

修改 `_is_kimi_coding_endpoint` 函数，让其也匹配火山引擎的 `/api/coding` 路径：

```python
def _is_kimi_coding_endpoint(base_url: str | None) -> bool:
    normalized = _normalize_base_url_text(base_url)
    if not normalized:
        return False
    normalized = normalized.rstrip("/").lower()
    return (normalized.startswith("https://api.kimi.com/coding") or
            "volces.com/api/coding" in normalized)
```

## 验证

重启 Hermes 后发送任意请求，检查 HTTP 日志中的 `User-Agent` 头：

```bash
# 如果 Hermes 开启了调试日志，可查看请求头
HERMES_LOG_LEVEL=DEBUG hermes
```

正常情况下应看到：
```
User-Agent: claude-code/0.1.0
```

## 注意事项

1. **升级会丢失**：`uv tool upgrade hermes-agent` 或重新安装后需要重新执行 patch
2. **只对火山引擎生效**：其他 provider 的请求头不受影响
3. **不会获取额外权限**：这仅仅是 UA 伪装，不会获取 Claude Code 的 OAuth 权限
4. **合规提示**：请确保你有权访问该 endpoint，遵循服务条款

## 常见问题

| 问题 | 原因 | 解决 |
|------|------|------|
| 修改后仍显示原始 UA | gateway 进程缓存了旧代码 | 重含 `pkill -f "hermes gateway"` 或重启终端 |
| 找不到文件 | uv 工具路径不同 | 用 `find ~/.local/share/uv/tools/hermes-agent -name "run_agent.py"` 查找 |
| patch 失败 | Hermes 版本更新后源码变化 | 检查版本兼容性，或手动应用变更 |
