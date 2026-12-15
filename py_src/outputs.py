#!/usr/bin/env python3

from typing import Any, Dict

from .client import obs_client
from .server import is_tool_registered, mcp


if not is_tool_registered("get_virtual_cam_status"):

    @mcp.tool()
    async def get_virtual_cam_status() -> Dict[str, Any]:
        """Gets the status of the virtualcam output."""
        return await obs_client.send_request("GetVirtualCamStatus")


if not is_tool_registered("toggle_virtual_cam"):

    @mcp.tool()
    async def toggle_virtual_cam() -> bool:
        """Toggles the state of the virtualcam output."""
        response = await obs_client.send_request("ToggleVirtualCam")
        return response.get("outputActive", False)


if not is_tool_registered("start_virtual_cam"):

    @mcp.tool()
    async def start_virtual_cam() -> None:
        """Starts the virtualcam output."""
        await obs_client.send_request("StartVirtualCam")


if not is_tool_registered("stop_virtual_cam"):

    @mcp.tool()
    async def stop_virtual_cam() -> None:
        """Stops the virtualcam output."""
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


@mcp.tool()
async def get_output_list() -> Dict[str, Any]:
    """Gets the list of available outputs."""
    return await obs_client.send_request("GetOutputList")


@mcp.tool()
async def get_output_status(output_name: str) -> Dict[str, Any]:
    """Gets the status of an output."""
    return await obs_client.send_request("GetOutputStatus", {"outputName": output_name})


@mcp.tool()
async def toggle_output(output_name: str) -> Dict[str, Any]:
    """Toggles the status of an output."""
    return await obs_client.send_request("ToggleOutput", {"outputName": output_name})


@mcp.tool()
async def start_output(output_name: str) -> None:
    """Starts an output."""
    await obs_client.send_request("StartOutput", {"outputName": output_name})


@mcp.tool()
async def stop_output(output_name: str) -> None:
    """Stops an output."""
    await obs_client.send_request("StopOutput", {"outputName": output_name})


@mcp.tool()
async def get_output_settings(output_name: str) -> Dict[str, Any]:
    """Gets the settings of an output."""
    return await obs_client.send_request("GetOutputSettings", {"outputName": output_name})


@mcp.tool()
async def set_output_settings(
    output_name: str, output_settings: Dict[str, Any]
) -> None:
    """Sets the settings of an output."""
    await obs_client.send_request(
        "SetOutputSettings",
        {"outputName": output_name, "outputSettings": output_settings},
    )
