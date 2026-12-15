#!/usr/bin/env python3

from typing import Any, Dict

from .client import obs_client
from .server import is_tool_registered, mcp


@mcp.tool()
async def get_stream_status() -> Dict[str, Any]:
    """Gets the status of the stream output."""
    return await obs_client.send_request("GetStreamStatus")


@mcp.tool()
async def toggle_stream(confirm: bool = False) -> bool:
    """Toggles the status of the stream output."""
    response = await obs_client.send_request("ToggleStream", confirm=confirm)
    return response.get("outputActive", False)


@mcp.tool()
async def start_stream(confirm: bool = False) -> None:
    """Starts the stream output."""
    await obs_client.send_request("StartStream", confirm=confirm)


@mcp.tool()
async def stop_stream(confirm: bool = False) -> None:
    """Stops the stream output."""
    await obs_client.send_request("StopStream", confirm=confirm)


@mcp.tool()
async def send_stream_caption(caption_text: str) -> None:
    """Sends CEA-608 caption text over the stream output."""
    await obs_client.send_request("SendStreamCaption", {"captionText": caption_text})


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


if not is_tool_registered("get_virtual_cam_status"):

    @mcp.tool()
    async def get_virtual_cam_status() -> Dict[str, Any]:
        """Gets the status of the virtual camera output."""
        return await obs_client.send_request("GetVirtualCamStatus")


if not is_tool_registered("toggle_virtual_cam"):

    @mcp.tool()
    async def toggle_virtual_cam() -> bool:
        """Toggles the state of the virtual camera output."""
        response = await obs_client.send_request("ToggleVirtualCam")
        return response.get("outputActive", False)


if not is_tool_registered("start_virtual_cam"):

    @mcp.tool()
    async def start_virtual_cam() -> None:
        """Starts the virtual camera output."""
        await obs_client.send_request("StartVirtualCam")


if not is_tool_registered("stop_virtual_cam"):

    @mcp.tool()
    async def stop_virtual_cam() -> None:
        """Stops the virtual camera output."""
        await obs_client.send_request("StopVirtualCam")


if not is_tool_registered("get_replay_buffer_status"):

    @mcp.tool()
    async def get_replay_buffer_status() -> Dict[str, Any]:
        """Gets the status of the replay buffer output."""
        return await obs_client.send_request("GetReplayBufferStatus")


if not is_tool_registered("toggle_replay_buffer"):

    @mcp.tool()
    async def toggle_replay_buffer() -> bool:
        """Toggles the state of the replay buffer output."""
        response = await obs_client.send_request("ToggleReplayBuffer")
        return response.get("outputActive", False)


if not is_tool_registered("start_replay_buffer"):

    @mcp.tool()
    async def start_replay_buffer() -> None:
        """Starts the replay buffer output."""
        await obs_client.send_request("StartReplayBuffer")


if not is_tool_registered("stop_replay_buffer"):

    @mcp.tool()
    async def stop_replay_buffer() -> None:
        """Stops the replay buffer output."""
        await obs_client.send_request("StopReplayBuffer")


if not is_tool_registered("save_replay_buffer"):

    @mcp.tool()
    async def save_replay_buffer() -> None:
        """Saves the contents of the replay buffer output."""
        await obs_client.send_request("SaveReplayBuffer")


if not is_tool_registered("get_last_replay_buffer_replay"):

    @mcp.tool()
    async def get_last_replay_buffer_replay() -> Dict[str, str]:
        """Gets the filename of the last replay buffer save file."""
        return await obs_client.send_request("GetLastReplayBufferReplay")
