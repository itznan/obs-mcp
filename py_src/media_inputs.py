#!/usr/bin/env python3

from typing import Any, Dict, Optional

from .client import obs_client
from .server import mcp


@mcp.tool()
async def get_media_input_status(
    input_name: Optional[str] = None, input_uuid: Optional[str] = None
) -> Dict[str, Any]:
    """Gets the status of a media input."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    return await obs_client.send_request(
        "GetMediaInputStatus", {"inputName": input_name, "inputUuid": input_uuid}
    )


@mcp.tool()
async def set_media_input_cursor(
    media_cursor: int,
    input_name: Optional[str] = None,
    input_uuid: Optional[str] = None,
) -> None:
    """Sets the cursor position of a media input (ms)."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    await obs_client.send_request(
        "SetMediaInputCursor",
        {"inputName": input_name, "inputUuid": input_uuid, "mediaCursor": media_cursor},
    )


@mcp.tool()
async def offset_media_input_cursor(
    media_cursor_offset: int,
    input_name: Optional[str] = None,
    input_uuid: Optional[str] = None,
) -> None:
    """Offsets the current cursor position of a media input (ms)."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    await obs_client.send_request(
        "OffsetMediaInputCursor",
        {
            "inputName": input_name,
            "inputUuid": input_uuid,
            "mediaCursorOffset": media_cursor_offset,
        },
    )


@mcp.tool()
async def trigger_media_input_action(
    media_action: str,
    input_name: Optional[str] = None,
    input_uuid: Optional[str] = None,
) -> None:
    """Triggers an action on a media input (PLAY, PAUSE, STOP, RESTART, NEXT, PREVIOUS)."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    await obs_client.send_request(
        "TriggerMediaInputAction",
        {"inputName": input_name, "inputUuid": input_uuid, "mediaAction": media_action},
    )
