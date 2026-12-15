#!/usr/bin/env python3

from typing import Any, Dict, Optional

from .client import obs_client
from .server import is_tool_registered, mcp


if not is_tool_registered("get_record_status"):

    @mcp.tool()
    async def get_record_status() -> Dict[str, Any]:
        """Gets the status of the record output."""
        return await obs_client.send_request("GetRecordStatus")


if not is_tool_registered("toggle_record"):

    @mcp.tool()
    async def toggle_record() -> bool:
        """Toggles the status of the record output."""
        response = await obs_client.send_request("ToggleRecord")
        return response.get("outputActive", False)


if not is_tool_registered("start_record"):

    @mcp.tool()
    async def start_record() -> None:
        """Starts the record output."""
        await obs_client.send_request("StartRecord")


if not is_tool_registered("stop_record"):

    @mcp.tool()
    async def stop_record() -> Dict[str, str]:
        """Stops the record output."""
        return await obs_client.send_request("StopRecord")


if not is_tool_registered("toggle_record_pause"):

    @mcp.tool()
    async def toggle_record_pause() -> bool:
        """Toggles pause on the record output."""
        response = await obs_client.send_request("ToggleRecordPause")
        return response.get("outputPaused", False)


if not is_tool_registered("pause_record"):

    @mcp.tool()
    async def pause_record() -> None:
        """Pauses the record output."""
        await obs_client.send_request("PauseRecord")


if not is_tool_registered("resume_record"):

    @mcp.tool()
    async def resume_record() -> None:
        """Resumes the record output."""
        await obs_client.send_request("ResumeRecord")


@mcp.tool()
async def split_record_file() -> None:
    """Splits the current file being recorded into a new file."""
    await obs_client.send_request("SplitRecordFile")


@mcp.tool()
async def create_record_chapter(chapter_name: Optional[str] = None) -> None:
    """Adds a new chapter marker to the file currently being recorded (requires Hybrid MP4/MOV container)."""
    await obs_client.send_request("CreateRecordChapter", {"chapterName": chapter_name})
