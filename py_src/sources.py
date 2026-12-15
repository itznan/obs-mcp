#!/usr/bin/env python3

from typing import Any, Dict, Optional

from .client import obs_client
from .screenshot_util import format_screenshot_content
from .server import is_tool_registered, mcp


@mcp.tool()
async def get_source_active(
    source_name: Optional[str] = None, source_uuid: Optional[str] = None
) -> Dict[str, Any]:
    """
    Gets the active and show state of a source.

    Args:
        source_name: Name of the source to get the active state of
        source_uuid: UUID of the source to get the active state of
    """
    return await obs_client.send_request(
        "GetSourceActive", {"sourceName": source_name, "sourceUuid": source_uuid}
    )


@mcp.tool()
async def get_source_screenshot(
    source_name: Optional[str] = None,
    source_uuid: Optional[str] = None,
    image_format: str = "png",
    image_width: int = 960,
    image_height: Optional[int] = None,
    image_compression_quality: int = 80,
) -> list:
    """
    Gets a screenshot of a source or current scene as native MCP multimodal ImageContent
    (see GetVersion.supportedImageFormats for supported formats).

    Args:
        source_name: Name of the source or scene (defaults to active program scene if omitted)
        source_uuid: UUID of the source to screenshot
        image_format: Image format (png, jpg, jpeg, bmp, webp)
        image_width: Width to scale screenshot to (default: 960)
        image_height: Height to scale screenshot to (optional)
        image_compression_quality: Compression quality (0-100, -1 = default, default: 80)
    """
    target_source_name = source_name
    if not target_source_name and not source_uuid:
        try:
            current_scene = await obs_client.send_request("GetCurrentProgramScene")
            target_source_name = current_scene.get(
                "currentProgramSceneName"
            ) or current_scene.get("sceneName")
        except Exception:
            pass

    payload: Dict[str, Any] = {
        "sourceName": target_source_name,
        "sourceUuid": source_uuid,
        "imageFormat": image_format,
    }
    if image_width > 0:
        payload["imageWidth"] = image_width
    if image_height is not None and image_height > 0:
        payload["imageHeight"] = image_height
    if image_compression_quality >= -1:
        payload["imageCompressionQuality"] = image_compression_quality

    response = await obs_client.send_request("GetSourceScreenshot", payload)
    return format_screenshot_content(
        response.get("imageData", ""),
        target_source_name or source_uuid,
        image_format,
        image_width,
    )


@mcp.tool()
async def save_source_screenshot(
    file_path: str,
    source_name: Optional[str] = None,
    source_uuid: Optional[str] = None,
    image_format: str = "png",
    image_width: Optional[int] = None,
    image_height: Optional[int] = None,
    image_compression_quality: int = -1,
) -> str:
    """
    Saves a screenshot of a source to a file (see GetVersion.supportedImageFormats).

    Args:
        file_path: Path to save the screenshot to
        source_name: Name of the source to take a screenshot of
        source_uuid: UUID of the source to take a screenshot of
        image_format: Image format (png, jpg, bmp, etc.)
        image_width: Screenshot width (optional)
        image_height: Screenshot height (optional)
        image_compression_quality: Compression quality (0-100, -1 = default)
    """
    payload: Dict[str, Any] = {
        "sourceName": source_name,
        "sourceUuid": source_uuid,
        "imageFormat": image_format,
        "imageFilePath": file_path,
    }
    if image_width is not None and image_width > 0:
        payload["imageWidth"] = image_width
    if image_height is not None and image_height > 0:
        payload["imageHeight"] = image_height
    if image_compression_quality >= 0:
        payload["imageCompressionQuality"] = image_compression_quality

    await obs_client.send_request("SaveSourceScreenshot", payload)
    return f"Successfully saved screenshot to: {file_path}"


@mcp.tool()
async def get_source_private_settings(
    source_name: Optional[str] = None, source_uuid: Optional[str] = None
) -> Dict[str, Any]:
    """Gets the private settings of a source."""
    return await obs_client.send_request(
        "GetSourcePrivateSettings",
        {"sourceName": source_name, "sourceUuid": source_uuid},
    )


@mcp.tool()
async def set_source_private_settings(
    source_settings: Dict[str, Any],
    source_name: Optional[str] = None,
    source_uuid: Optional[str] = None,
    overlay: Optional[bool] = None,
) -> str:
    """Sets the private settings of a source."""
    await obs_client.send_request(
        "SetSourcePrivateSettings",
        {
            "sourceSettings": source_settings,
            "sourceName": source_name,
            "sourceUuid": source_uuid,
            "overlay": overlay,
        },
    )
    return f"Successfully updated private settings for source: {source_name or source_uuid or 'specified source'}"


if not is_tool_registered("get_source_filter_list"):

    @mcp.tool()
    async def get_source_filter_list(
        source_name: Optional[str] = None, source_uuid: Optional[str] = None
    ) -> Dict[str, Any]:
        """Gets a list of filters on a source."""
        if not source_name and not source_uuid:
            raise ValueError("Either source_name or source_uuid is required")
        return await obs_client.send_request(
            "GetSourceFilterList", {"sourceName": source_name, "sourceUuid": source_uuid}
        )


if not is_tool_registered("get_source_filter_default_settings"):

    @mcp.tool()
    async def get_source_filter_default_settings(filter_kind: str) -> Dict[str, Any]:
        """Gets the default settings for a filter kind."""
        return await obs_client.send_request(
            "GetSourceFilterDefaultSettings", {"filterKind": filter_kind}
        )


if not is_tool_registered("create_source_filter"):

    @mcp.tool()
    async def create_source_filter(
        filter_name: str,
        filter_kind: str,
        source_name: Optional[str] = None,
        source_uuid: Optional[str] = None,
        filter_settings: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Creates a new filter on a source."""
        if not source_name and not source_uuid:
            raise ValueError("Either source_name or source_uuid is required")
        await obs_client.send_request(
            "CreateSourceFilter",
            {
                "sourceName": source_name,
                "sourceUuid": source_uuid,
                "filterName": filter_name,
                "filterKind": filter_kind,
                "filterSettings": filter_settings,
            },
        )
