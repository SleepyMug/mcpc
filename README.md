# mcpc

`mcpc` is an interactive MCP client, similar in spirit to `nc` but for MCP servers.

## Install

```bash
pip install -e .
```

## Usage

```bash
mcpc http://localhost:8000/mcp
```

If no URL is provided, it defaults to `http://localhost:8000/mcp`.

## Commands

- `list` — list available tools with name, description, and input schema.
- `run <tool_name> <json_args>` — call a tool with JSON arguments.
  - Example: `run add {"a": 1, "b": 2}`
- `help` — show available commands.
- `quit` / `exit` — close the session.
- Ctrl+D or Ctrl+C — close the session.

## Notes

`mcpc` prints raw exceptions for communication errors to keep it developer-friendly.
