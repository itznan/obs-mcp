#!/usr/bin/env python3

from typing import Any, Dict, Optional

from .client import obs_client
from .server import mcp


@mcp.tool()
async def get_studio_mode_enabled() -> Dict[str, Any]:
    """Gets whether studio mode is enabled."""
    return await obs_client.send_request("GetStudioModeEnabled")


@mcp.tool()
async def set_studio_mode_enabled(studio_mode_enabled: bool) -> None:
    """Enables or disables studio mode."""
    await obs_client.send_request(
        "SetStudioModeEnabled", {"studioModeEnabled": studio_mode_enabled}
    )


@mcp.tool()
async def open_input_properties_dialog(
    input_name: Optional[str] = None, input_uuid: Optional[str] = None
) -> None:
    """Opens the properties dialog of an input."""
    await obs_client.send_request(
        "OpenInputPropertiesDialog", {"inputName": input_name, "inputUuid": input_uuid}
    )


@mcp.tool()
async def open_input_filters_dialog(
    input_name: Optional[str] = None, input_uuid: Optional[str] = None
) -> None:
    """Opens the filters dialog of an input."""
    await obs_client.send_request(
        "OpenInputFiltersDialog", {"inputName": input_name, "inputUuid": input_uuid}
    )


@mcp.tool()
async def open_input_interact_dialog(
    input_name: Optional[str] = None, input_uuid: Optional[str] = None
) -> None:
    """Opens the interact dialog of an input."""
    await obs_client.send_request(
        "OpenInputInteractDialog", {"inputName": input_name, "inputUuid": input_uuid}
    )


@mcp.tool()
async def get_monitor_list() -> Dict[str, Any]:
    """Gets a list of connected monitors and information about them."""
    return await obs_client.send_request("GetMonitorList")


@mcp.tool()
async def open_video_mix_projector(
    video_mix_type: str,
    monitor_index: Optional[int] = None,
    projector_geometry: Optional[str] = None,
) -> None:
    """Opens a projector for a specific output video mix (PREVIEW, PROGRAM, MULTIVIEW)."""
    await obs_client.send_request(
        "OpenVideoMixProjector",
        {
            "videoMixType": video_mix_type,
            "monitorIndex": monitor_index,
            "projectorGeometry": projector_geometry,
        },
    )


@mcp.tool()
async def open_source_projector(
    source_name: Optional[str] = None,
    source_uuid: Optional[str] = None,
    monitor_index: Optional[int] = None,
    projector_geometry: Optional[str] = None,
) -> None:
    """Opens a projector for a source."""
    await obs_client.send_request(
        "OpenSourceProjector",
        {
            "sourceName": source_name,
            "sourceUuid": source_uuid,
            "monitorIndex": monitor_index,
            "projectorGeometry": projector_geometry,
        },
    )
