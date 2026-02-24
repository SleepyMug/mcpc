import argparse
import asyncio
import json
import sys
import traceback

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


def _get_input_schema(tool):
    if hasattr(tool, "inputSchema"):
        return tool.inputSchema
    if hasattr(tool, "input_schema"):
        return tool.input_schema
    return None


def _print_tool(tool):
    print(f"name: {tool.name}")
    description = getattr(tool, "description", None)
    print(f"description: {description or ''}")
    input_schema = _get_input_schema(tool)
    if input_schema is not None:
        print("input_schema:")
        print(json.dumps(input_schema, indent=2, sort_keys=True))


def _print_help():
    print("Commands:")
    print("  list")
    print("  run <tool_name> <json_args>")
    print("  help")
    print("  quit | exit")


async def _repl(session: ClientSession):
    while True:
        try:
            line = await asyncio.to_thread(input, "> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break

        line = line.strip()
        if not line:
            continue
        if line.lower() in {"quit", "exit"}:
            break

        if line in {"help", "?"}:
            _print_help()
            continue

        if line == "list":
            try:
                tools = await session.list_tools()
                if not tools.tools:
                    print("No tools available.")
                    continue
                for tool in tools.tools:
                    _print_tool(tool)
                    print()
            except Exception:
                traceback.print_exc()
            continue

        if line.startswith("run "):
            try:
                rest = line[4:].strip()
                if not rest:
                    print("Usage: run <tool_name> <json_args>")
                    continue
                if " " in rest:
                    tool_name, json_str = rest.split(" ", 1)
                    json_str = json_str.strip()
                else:
                    tool_name, json_str = rest, ""

                arguments = {}
                if json_str:
                    arguments = json.loads(json_str)

                result = await session.call_tool(tool_name, arguments=arguments)
                if hasattr(result, "model_dump"):
                    print(json.dumps(result.model_dump(), indent=2, default=str))
                else:
                    print(result)
            except Exception:
                traceback.print_exc()
            continue

        print("Unknown command. Use: help")


async def _run(url: str):
    async with streamable_http_client(url) as (read_stream, write_stream, _):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            print(f"Connected to {url}")
            await _repl(session)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Interactive MCP client (streamable HTTP)."
    )
    parser.add_argument(
        "url",
        nargs="?",
        default="http://localhost:8000/mcp",
        help="MCP server URL (default: http://localhost:8000/mcp)",
    )
    args = parser.parse_args(argv)

    try:
        asyncio.run(_run(args.url))
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
