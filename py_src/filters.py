#!/usr/bin/env python3

from typing import Any, Dict, Optional

from .client import obs_client
from .server import is_tool_registered, mcp


@mcp.tool()
async def get_source_filter_kind_list() -> Dict[str, Any]:
    """Gets an array of all available source filter kinds."""
    return await obs_client.send_request("GetSourceFilterKindList")


if not is_tool_registered("get_source_filter_list"):

    @mcp.tool()
    async def get_source_filter_list(
        source_name: Optional[str] = None, source_uuid: Optional[str] = None
    ) -> Dict[str, Any]:
        """Gets an array of all of a source's filters."""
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


@mcp.tool()
async def remove_source_filter(
    filter_name: str,
    source_name: Optional[str] = None,
    source_uuid: Optional[str] = None,
) -> None:
    """Removes a filter from a source."""
    if not source_name and not source_uuid:
        raise ValueError("Either source_name or source_uuid is required")
    await obs_client.send_request(
        "RemoveSourceFilter",
        {"sourceName": source_name, "sourceUuid": source_uuid, "filterName": filter_name},
    )


@mcp.tool()
async def set_source_filter_name(
    filter_name: str,
    new_filter_name: str,
    source_name: Optional[str] = None,
    source_uuid: Optional[str] = None,
) -> None:
    """Sets the name of a source filter (rename)."""
    if not source_name and not source_uuid:
        raise ValueError("Either source_name or source_uuid is required")
    await obs_client.send_request(
        "SetSourceFilterName",
        {
            "sourceName": source_name,
            "sourceUuid": source_uuid,
            "filterName": filter_name,
            "newFilterName": new_filter_name,
        },
    )


@mcp.tool()
async def get_source_filter(
    filter_name: str,
    source_name: Optional[str] = None,
    source_uuid: Optional[str] = None,
) -> Dict[str, Any]:
    """Gets the info for a specific source filter."""
    if not source_name and not source_uuid:
        raise ValueError("Either source_name or source_uuid is required")
    return await obs_client.send_request(
        "GetSourceFilter",
        {"sourceName": source_name, "sourceUuid": source_uuid, "filterName": filter_name},
    )


@mcp.tool()
async def set_source_filter_index(
    filter_name: str,
    filter_index: int,
    source_name: Optional[str] = None,
    source_uuid: Optional[str] = None,
) -> None:
    """Sets the index position of a filter on a source."""
    if not source_name and not source_uuid:
        raise ValueError("Either source_name or source_uuid is required")
    await obs_client.send_request(
        "SetSourceFilterIndex",
        {
            "sourceName": source_name,
            "sourceUuid": source_uuid,
            "filterName": filter_name,
            "filterIndex": filter_index,
        },
    )


@mcp.tool()
async def set_source_filter_settings(
    filter_name: str,
    filter_settings: Dict[str, Any],
    source_name: Optional[str] = None,
    source_uuid: Optional[str] = None,
    overlay: Optional[bool] = None,
) -> None:
    """Sets the settings of a source filter."""
    if not source_name and not source_uuid:
        raise ValueError("Either source_name or source_uuid is required")
    await obs_client.send_request(
        "SetSourceFilterSettings",
        {
            "sourceName": source_name,
            "sourceUuid": source_uuid,
            "filterName": filter_name,
            "filterSettings": filter_settings,
            "overlay": overlay,
        },
    )


@mcp.tool()
async def set_source_filter_enabled(
    filter_name: str,
    filter_enabled: bool,
    source_name: Optional[str] = None,
    source_uuid: Optional[str] = None,
) -> None:
    """Sets the enable state of a source filter."""
    if not source_name and not source_uuid:
        raise ValueError("Either source_name or source_uuid is required")
    await obs_client.send_request(
        "SetSourceFilterEnabled",
        {
            "sourceName": source_name,
            "sourceUuid": source_uuid,
            "filterName": filter_name,
            "filterEnabled": filter_enabled,
        },
    )
