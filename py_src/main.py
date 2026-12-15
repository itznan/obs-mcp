#!/usr/bin/env python3

import logging
import os
from pathlib import Path
import sys

# Ensure package root is importable
parent_dir = str(Path(__file__).resolve().parent.parent)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

# Configure logging to stderr so stdio JSON-RPC is never corrupted
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stderr)],
)
logger = logging.getLogger("main")

if not (os.environ.get("OBS_WEBSOCKET_PASSWORD") or os.environ.get("OBS_WS_PASSWORD")):
    logger.warning("OBS_WEBSOCKET_PASSWORD environment variable is not set.")
    logger.warning("Set OBS_WEBSOCKET_PASSWORD to the WebSocket password configured in OBS.")

if __name__ == "__main__":
    logger.info("Starting OBS MCP Server")

    try:
        from py_src.server import loop, mcp, obs_client
        from py_src import compound, general, prompts, resources, scenes, scene_items, sources, streaming, transitions  # noqa: F401

        async def connect_to_obs():
            try:
                await obs_client.connect()
                logger.info("Connected to OBS WebSocket server")
            except Exception as e:
                logger.error(f"Failed to connect to OBS WebSocket server: {e}")
                logger.error("Will try to connect on first request")

        loop.run_until_complete(loop.create_task(connect_to_obs()))

        logger.info("Starting MCP server...")
        mcp.run(transport="stdio")
    except Exception as e:
        logger.error(f"Error starting OBS MCP server: {e}")
        sys.exit(1)
