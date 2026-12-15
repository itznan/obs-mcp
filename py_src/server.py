#!/usr/bin/env python3

import asyncio
import logging

try:
    from mcp.server.fastmcp import FastMCP
except ImportError:
    from mcp.server.mcpserver import MCPServer as FastMCP

from .client import OBSWebSocketClient, SERVER_VERSION

# Setup logging
logger = logging.getLogger("obs_server")

# Dedicated event loop
loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)

# Server instance
try:
    mcp = FastMCP("obs_mcp", description="OBS Studio MCP Server")
except TypeError:
    mcp = FastMCP("obs_mcp")

obs_client = OBSWebSocketClient(loop=loop)


def is_tool_registered(name: str) -> bool:
    """Return True if a tool with this name is already registered on mcp."""
    tool_mgr = getattr(mcp, "_tool_manager", None)
    if tool_mgr is not None and hasattr(tool_mgr, "list_tools"):
        return any(getattr(t, "name", None) == name for t in tool_mgr.list_tools())
    return False


logger.debug(f"OBS MCP server v{SERVER_VERSION} created with dedicated event loop")
