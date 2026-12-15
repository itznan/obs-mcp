#!/usr/bin/env python3

from typing import Any, Dict, List, Optional

from .client import obs_client
from .server import mcp


@mcp.tool()
async def get_scene_item_list(
    scene_name: Optional[str] = None, scene_uuid: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Gets a list of all scene items in a scene.

    Args:
        scene_name: Name of the scene to get the items of
        scene_uuid: UUID of the scene to get the items of
    """
    if not scene_name and not scene_uuid:
        raise ValueError("Either scene_name or scene_uuid is required")
    response = await obs_client.send_request(
        "GetSceneItemList", {"sceneName": scene_name, "sceneUuid": scene_uuid}
    )
    return response.get("sceneItems", [])


@mcp.tool()
async def get_group_item_list(
    scene_name: Optional[str] = None,
    group_name: Optional[str] = None,
    scene_uuid: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Gets a list of all scene items in a group (Note: OBS recommends nested scenes over groups where possible).

    Args:
        scene_name: Name of the group (preferred OBS WebSocket field)
        group_name: Legacy alias for group name
        scene_uuid: UUID of the group
    """
    target_name = group_name or scene_name
    if not target_name and not scene_uuid:
        raise ValueError("Either scene_name/group_name or scene_uuid is required")
    response = await obs_client.send_request(
        "GetGroupSceneItemList", {"sceneName": target_name, "sceneUuid": scene_uuid}
    )
    return response.get("sceneItems", [])


@mcp.tool()
async def get_scene_item_source(
    scene_item_id: int,
    scene_name: Optional[str] = None,
    scene_uuid: Optional[str] = None,
) -> Dict[str, Any]:
    """Gets the source associated with a scene item."""
    if not scene_name and not scene_uuid:
        raise ValueError("Either scene_name or scene_uuid is required")
    return await obs_client.send_request(
        "GetSceneItemSource",
        {"sceneName": scene_name, "sceneUuid": scene_uuid, "sceneItemId": scene_item_id},
    )


@mcp.tool()
async def create_scene_item(
    scene_name: Optional[str] = None,
    scene_uuid: Optional[str] = None,
    source_name: Optional[str] = None,
    source_uuid: Optional[str] = None,
    enabled: bool = True,
) -> int:
    """Creates a new scene item in a scene."""
    if not scene_name and not scene_uuid:
        raise ValueError("Either scene_name or scene_uuid is required")
    if not source_name and not source_uuid:
        raise ValueError("Either source_name or source_uuid is required")
    response = await obs_client.send_request(
        "CreateSceneItem",
        {
            "sceneName": scene_name,
            "sceneUuid": scene_uuid,
            "sourceName": source_name,
            "sourceUuid": source_uuid,
            "sceneItemEnabled": enabled,
        },
    )
    return response.get("sceneItemId", 0)


@mcp.tool()
async def remove_scene_item(
    scene_item_id: int,
    scene_name: Optional[str] = None,
    scene_uuid: Optional[str] = None,
) -> None:
    """Removes a scene item from a scene."""
    if not scene_name and not scene_uuid:
        raise ValueError("Either scene_name or scene_uuid is required")
    await obs_client.send_request(
        "RemoveSceneItem",
        {"sceneName": scene_name, "sceneUuid": scene_uuid, "sceneItemId": scene_item_id},
    )


@mcp.tool()
async def duplicate_scene_item(
    scene_item_id: int,
    scene_name: Optional[str] = None,
    scene_uuid: Optional[str] = None,
    destination_scene_name: Optional[str] = None,
    destination_scene_uuid: Optional[str] = None,
) -> int:
    """Duplicates a scene item in a scene."""
    if not scene_name and not scene_uuid:
        raise ValueError("Either scene_name or scene_uuid is required")
    response = await obs_client.send_request(
        "DuplicateSceneItem",
        {
            "sceneName": scene_name,
            "sceneUuid": scene_uuid,
            "sceneItemId": scene_item_id,
            "destinationSceneName": destination_scene_name,
            "destinationSceneUuid": destination_scene_uuid,
        },
    )
    return response.get("sceneItemId", 0)


@mcp.tool()
async def get_scene_item_id(
    source_name: str,
    scene_name: Optional[str] = None,
    scene_uuid: Optional[str] = None,
    search_offset: int = 0,
) -> int:
    """Gets the ID of a scene item in a scene."""
    if not scene_name and not scene_uuid:
        raise ValueError("Either scene_name or scene_uuid is required")
    response = await obs_client.send_request(
        "GetSceneItemId",
        {
            "sceneName": scene_name,
            "sceneUuid": scene_uuid,
            "sourceName": source_name,
            "searchOffset": search_offset,
        },
    )
    return response.get("sceneItemId", 0)


@mcp.tool()
async def get_scene_item_enabled(
    scene_item_id: int,
    scene_name: Optional[str] = None,
    scene_uuid: Optional[str] = None,
) -> bool:
    """Gets the enabled state of a scene item."""
    if not scene_name and not scene_uuid:
        raise ValueError("Either scene_name or scene_uuid is required")
    response = await obs_client.send_request(
        "GetSceneItemEnabled",
        {"sceneName": scene_name, "sceneUuid": scene_uuid, "sceneItemId": scene_item_id},
    )
    return response.get("sceneItemEnabled", False)


@mcp.tool()
async def set_scene_item_enabled(
    scene_item_id: int,
    enabled: bool,
    scene_name: Optional[str] = None,
    scene_uuid: Optional[str] = None,
) -> None:
    """Sets the enabled state of a scene item."""
    if not scene_name and not scene_uuid:
        raise ValueError("Either scene_name or scene_uuid is required")
    await obs_client.send_request(
        "SetSceneItemEnabled",
        {
            "sceneName": scene_name,
            "sceneUuid": scene_uuid,
            "sceneItemId": scene_item_id,
            "sceneItemEnabled": enabled,
        },
    )


@mcp.tool()
async def get_scene_item_locked(
    scene_item_id: int,
    scene_name: Optional[str] = None,
    scene_uuid: Optional[str] = None,
) -> bool:
    """Gets the locked state of a scene item."""
    if not scene_name and not scene_uuid:
        raise ValueError("Either scene_name or scene_uuid is required")
    response = await obs_client.send_request(
        "GetSceneItemLocked",
        {"sceneName": scene_name, "sceneUuid": scene_uuid, "sceneItemId": scene_item_id},
    )
    return response.get("sceneItemLocked", False)


@mcp.tool()
async def set_scene_item_locked(
    scene_item_id: int,
    locked: bool,
    scene_name: Optional[str] = None,
    scene_uuid: Optional[str] = None,
) -> None:
    """Sets the locked state of a scene item."""
    if not scene_name and not scene_uuid:
        raise ValueError("Either scene_name or scene_uuid is required")
    await obs_client.send_request(
        "SetSceneItemLocked",
        {
            "sceneName": scene_name,
            "sceneUuid": scene_uuid,
            "sceneItemId": scene_item_id,
            "sceneItemLocked": locked,
        },
    )


@mcp.tool()
async def get_scene_item_index(
    scene_item_id: int,
    scene_name: Optional[str] = None,
    scene_uuid: Optional[str] = None,
) -> int:
    """Gets the index position of a scene item in a scene."""
    if not scene_name and not scene_uuid:
        raise ValueError("Either scene_name or scene_uuid is required")
    response = await obs_client.send_request(
        "GetSceneItemIndex",
        {"sceneName": scene_name, "sceneUuid": scene_uuid, "sceneItemId": scene_item_id},
    )
    return response.get("sceneItemIndex", 0)


@mcp.tool()
async def set_scene_item_index(
    scene_item_id: int,
    index: int,
    scene_name: Optional[str] = None,
    scene_uuid: Optional[str] = None,
) -> None:
    """Sets the index position of a scene item in a scene."""
    if not scene_name and not scene_uuid:
        raise ValueError("Either scene_name or scene_uuid is required")
    await obs_client.send_request(
        "SetSceneItemIndex",
        {
            "sceneName": scene_name,
            "sceneUuid": scene_uuid,
            "sceneItemId": scene_item_id,
            "sceneItemIndex": index,
        },
    )


@mcp.tool()
async def get_scene_item_transform(
    scene_item_id: int,
    scene_name: Optional[str] = None,
    scene_uuid: Optional[str] = None,
) -> Dict[str, Any]:
    """Gets the transform/crop info of a scene item."""
    if not scene_name and not scene_uuid:
        raise ValueError("Either scene_name or scene_uuid is required")
    return await obs_client.send_request(
        "GetSceneItemTransform",
        {"sceneName": scene_name, "sceneUuid": scene_uuid, "sceneItemId": scene_item_id},
    )


@mcp.tool()
async def set_scene_item_transform(
    scene_item_id: int,
    transform: Optional[Dict[str, Any]] = None,
    scene_name: Optional[str] = None,
    scene_uuid: Optional[str] = None,
    position_x: Optional[float] = None,
    position_y: Optional[float] = None,
    rotation: Optional[float] = None,
    scale_x: Optional[float] = None,
    scale_y: Optional[float] = None,
    alignment: Optional[int] = None,
    bounds_type: Optional[str] = None,
    bounds_alignment: Optional[int] = None,
    bounds_width: Optional[float] = None,
    bounds_height: Optional[float] = None,
    crop_to_bounds: Optional[bool] = None,
    crop_top: Optional[int] = None,
    crop_bottom: Optional[int] = None,
    crop_left: Optional[int] = None,
    crop_right: Optional[int] = None,
) -> None:
    """Sets the transform/alignment/bounds/cropToBounds/crop info of a scene item (matches libobs obs_transform_info)."""
    if not scene_name and not scene_uuid:
        raise ValueError("Either scene_name or scene_uuid is required")

    payload_transform: Dict[str, Any] = dict(transform) if transform else {}
    field_map = {
        "positionX": position_x,
        "positionY": position_y,
        "rotation": rotation,
        "scaleX": scale_x,
        "scaleY": scale_y,
        "alignment": alignment,
        "boundsType": bounds_type,
        "boundsAlignment": bounds_alignment,
        "boundsWidth": bounds_width,
        "boundsHeight": bounds_height,
        "cropToBounds": crop_to_bounds,
        "cropTop": crop_top,
        "cropBottom": crop_bottom,
        "cropLeft": crop_left,
        "cropRight": crop_right,
    }
    for k, v in field_map.items():
        if v is not None:
            payload_transform[k] = v

    await obs_client.send_request(
        "SetSceneItemTransform",
        {
            "sceneName": scene_name,
            "sceneUuid": scene_uuid,
            "sceneItemId": scene_item_id,
            "sceneItemTransform": payload_transform,
        },
    )


@mcp.tool()
async def get_scene_item_blend_mode(
    scene_item_id: int,
    scene_name: Optional[str] = None,
    scene_uuid: Optional[str] = None,
) -> str:
    """Gets the blend mode of a scene item."""
    if not scene_name and not scene_uuid:
        raise ValueError("Either scene_name or scene_uuid is required")
    response = await obs_client.send_request(
        "GetSceneItemBlendMode",
        {"sceneName": scene_name, "sceneUuid": scene_uuid, "sceneItemId": scene_item_id},
    )
    return response.get("sceneItemBlendMode", "")


@mcp.tool()
async def set_scene_item_blend_mode(
    scene_item_id: int,
    blend_mode: str,
    scene_name: Optional[str] = None,
    scene_uuid: Optional[str] = None,
) -> None:
    """Sets the blend mode of a scene item (OBS_BLEND_NORMAL, ADDITIVE, SUBTRACT, SCREEN, MULTIPLY, LIGHTEN, DARKEN)."""
    if not scene_name and not scene_uuid:
        raise ValueError("Either scene_name or scene_uuid is required")
    await obs_client.send_request(
        "SetSceneItemBlendMode",
        {
            "sceneName": scene_name,
            "sceneUuid": scene_uuid,
            "sceneItemId": scene_item_id,
            "sceneItemBlendMode": blend_mode,
        },
    )


@mcp.tool()
async def get_scene_item_private_settings(
    scene_item_id: int,
    scene_name: Optional[str] = None,
    scene_uuid: Optional[str] = None,
) -> Dict[str, Any]:
    """Gets the private settings of a scene item."""
    return await obs_client.send_request(
        "GetSceneItemPrivateSettings",
        {"sceneName": scene_name, "sceneUuid": scene_uuid, "sceneItemId": scene_item_id},
    )


@mcp.tool()
async def set_scene_item_private_settings(
    scene_item_id: int,
    scene_item_settings: Dict[str, Any],
    scene_name: Optional[str] = None,
    scene_uuid: Optional[str] = None,
    overlay: Optional[bool] = None,
) -> None:
    """Sets the private settings of a scene item."""
    await obs_client.send_request(
        "SetSceneItemPrivateSettings",
        {
            "sceneName": scene_name,
            "sceneUuid": scene_uuid,
            "sceneItemId": scene_item_id,
            "sceneItemSettings": scene_item_settings,
            "overlay": overlay,
        },
    )
