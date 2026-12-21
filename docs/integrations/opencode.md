# OpenCode integration status

Status: pending official host verification.

The core server exposes MCP over stdio. Before claiming OpenCode support, record the official MCP configuration documentation, the exact command configuration, and one successful `inspect_project` invocation here. The development environment could not retrieve the official repository or documentation because outbound connections were reset.

The local server command is:

```powershell
$env:PYTHONPATH = "src"
python -m agent_qa_mcp.server --allowed-root E:\agentQA
```
