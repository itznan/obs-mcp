#!/usr/bin/env python3

import importlib
import logging
import os
from pathlib import Path
import sys
from typing import Optional, Set

# Add directories to sys.path
parent_dir = str(Path(__file__).resolve().parent.parent)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)
py_src_dir = str(Path(__file__).resolve().parent)
if py_src_dir not in sys.path:
    sys.path.insert(0, py_src_dir)

# Configure logging to stderr to prevent corrupting stdio transport
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stderr)],
)
logger = logging.getLogger("obs_mcp")

CANONICAL_CATEGORIES = (
    "general",
    "scenes",
    "sources",
    "scene-items",
    "streaming",
    "transitions",
    "config",
    "filters",
    "inputs",
    "media-inputs",
    "outputs",
    "record",
    "ui",
    "compound",
)

CATEGORY_ALIASES = {
    "general": "general",
    "scenes": "scenes",
    "scene": "scenes",
    "sources": "sources",
    "source": "sources",
    "scene-items": "scene-items",
    "scene_items": "scene-items",
    "sceneitems": "scene-items",
    "items": "scene-items",
    "streaming": "streaming",
    "stream": "streaming",
    "transitions": "transitions",
    "transition": "transitions",
    "config": "config",
    "configuration": "config",
    "profiles": "config",
    "filters": "filters",
    "filter": "filters",
    "inputs": "inputs",
    "input": "inputs",
    "audio": "inputs",
    "media-inputs": "media-inputs",
    "media_inputs": "media-inputs",
    "mediainputs": "media-inputs",
    "media": "media-inputs",
    "outputs": "outputs",
    "output": "outputs",
    "record": "record",
    "recording": "record",
    "ui": "ui",
    "compound": "compound",
}

CATEGORY_MODULES = {
    "general": "general",
    "scenes": "scenes",
    "sources": "sources",
    "scene-items": "scene_items",
    "streaming": "streaming",
    "transitions": "transitions",
    "config": "config",
    "filters": "filters",
    "inputs": "inputs",
    "media-inputs": "media_inputs",
    "outputs": "outputs",
    "record": "record",
    "ui": "ui",
    "compound": "compound",
}


def normalize_category(name: str) -> Optional[str]:
    return CATEGORY_ALIASES.get(name.strip().lower())


def parse_filter_options(argv: Optional[list] = None):
    args = sys.argv[1:] if argv is None else argv
    raw_categories = []
    mode = "granular"

    env_modules = os.environ.get("OBS_MCP_MODULES") or os.environ.get(
        "OBS_MCP_CATEGORIES"
    )
    if env_modules:
        raw_categories.extend(env_modules.split(","))

    env_mode = os.environ.get("OBS_MCP_MODE", "").lower()
    if env_mode in ("compound", "granular", "both"):
        mode = env_mode

    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--compound":
            mode = "compound"
        elif arg.startswith("--mode="):
            val = arg.split("=", 1)[1].lower()
            if val in ("compound", "granular", "both"):
                mode = val
        elif arg == "--mode" and i + 1 < len(args):
            i += 1
            val = args[i].lower()
            if val in ("compound", "granular", "both"):
                mode = val
        elif arg.startswith("--categories=") or arg.startswith("--modules="):
            raw_categories.extend(arg.split("=", 1)[1].split(","))
        elif arg in ("--categories", "--modules", "-c"):
            while i + 1 < len(args) and not args[i + 1].startswith("-"):
                i += 1
                raw_categories.extend(args[i].split(","))
        i += 1

    categories: Optional[Set[str]] = None
    if raw_categories:
        categories = set()
        for raw in raw_categories:
            norm = normalize_category(raw)
            if norm:
                categories.add(norm)
                if norm == "compound":
                    mode = "compound"

    if mode == "compound":
        if categories is None:
            categories = {"compound"}
        else:
            categories.add("compound")
    elif mode == "both" and categories is not None:
        categories.add("compound")

    return categories, mode


def is_category_enabled(
    category: str, categories: Optional[Set[str]], mode: str
) -> bool:
    if category == "compound":
        return mode in ("compound", "both") or (
            categories is not None and "compound" in categories
        )
    if mode == "compound" and (categories is None or category not in categories):
        return False
    if categories is not None:
        return category in categories
    return True


def _import_py_module(mod_name: str):
    try:
        return importlib.import_module(f"py_src.{mod_name}")
    except ImportError:
        return importlib.import_module(mod_name)


def register_configured_modules(argv: Optional[list] = None):
    categories, mode = parse_filter_options(argv)
    active = []
    for cat, mod_name in CATEGORY_MODULES.items():
        if is_category_enabled(cat, categories, mode):
            _import_py_module(mod_name)
            active.append(cat)
    _import_py_module("resources")
    _import_py_module("prompts")
    return active


if __name__ == "__main__":
    if "--help" in sys.argv or "-h" in sys.argv:
        print(
            f"""
OBS Studio MCP Server (Python)

Usage:
  python py_src/obs-mcp.py [options]

Options:
  --categories, --modules, -c <list>  Comma-separated list of tool categories
                                      Available: {", ".join(CANONICAL_CATEGORIES)}
  --compound                          Load consolidated compound tools
  --mode <compound|granular|both>     Tool registration mode (default: granular)
  --read-only                         Enable read-only mode
  --protect-destructive               Protect live broadcast and destructive actions
  --allow-live-stream                 Allow streaming actions without confirmation
  --help, -h                          Show this help message
"""
        )
        sys.exit(0)

    server_mod = _import_py_module("server")
    safety_mod = _import_py_module("safety")
    mcp = server_mod.mcp
    obs_client = server_mod.obs_client
    loop = server_mod.loop

    safety_cfg = safety_mod.get_safety_config()
    logger.info(
        f"Safety guardrails: read_only={safety_cfg.read_only}, "
        f"protect_destructive={safety_cfg.protect_destructive}, "
        f"allow_live_stream={safety_cfg.allow_live_stream}"
    )

    active = register_configured_modules()
    logger.info(f"Active tool modules ({len(active)}/{len(CATEGORY_MODULES)}): {active}")

    async def startup():
        """Connect to OBS WebSocket server on startup."""
        try:
            await obs_client.connect()
            logger.info("Connected to OBS WebSocket server")
        except Exception as e:
            logger.error(f"Failed to connect to OBS WebSocket server on startup: {e}")
            logger.error(
                "Make sure OBS is running and WebSocket server is enabled. Will connect on first tool request."
            )

    async def shutdown():
        """Close connection to OBS WebSocket server on shutdown."""
        await obs_client.close()
        logger.info("Disconnected from OBS WebSocket server")

    try:
        loop.run_until_complete(startup())
    except Exception as e:
        logger.warning(f"Startup connection warning: {e}")

    try:
        mcp.run(transport="stdio")
    finally:
        try:
            loop.run_until_complete(shutdown())
        except Exception:
            pass
