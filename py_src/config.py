#!/usr/bin/env python3

from typing import Any, Dict, Optional

from .client import obs_client
from .server import mcp


@mcp.tool()
async def get_persistent_data(realm: str, slot_name: str) -> Dict[str, Any]:
    """Gets the value of a slot from the selected persistent data realm."""
    return await obs_client.send_request(
        "GetPersistentData", {"realm": realm, "slotName": slot_name}
    )


@mcp.tool()
async def set_persistent_data(realm: str, slot_name: str, slot_value: Any) -> None:
    """Sets the value of a slot from the selected persistent data realm."""
    await obs_client.send_request(
        "SetPersistentData",
        {"realm": realm, "slotName": slot_name, "slotValue": slot_value},
    )


@mcp.tool()
async def get_scene_collection_list() -> Dict[str, Any]:
    """Gets an array of all scene collections."""
    return await obs_client.send_request("GetSceneCollectionList")


@mcp.tool()
async def set_current_scene_collection(
    scene_collection_name: str, confirm: bool = False
) -> None:
    """Switches to a scene collection."""
    await obs_client.send_request(
        "SetCurrentSceneCollection",
        {"sceneCollectionName": scene_collection_name},
        confirm=confirm,
    )


@mcp.tool()
async def create_scene_collection(scene_collection_name: str) -> None:
    """Creates a new scene collection, switching to it in the process."""
    await obs_client.send_request(
        "CreateSceneCollection", {"sceneCollectionName": scene_collection_name}
    )


@mcp.tool()
async def get_profile_list() -> Dict[str, Any]:
    """Gets an array of all profiles."""
    return await obs_client.send_request("GetProfileList")


@mcp.tool()
async def set_current_profile(profile_name: str) -> None:
    """Switches to a profile."""
    await obs_client.send_request("SetCurrentProfile", {"profileName": profile_name})


@mcp.tool()
async def create_profile(profile_name: str) -> None:
    """Creates a new profile, switching to it in the process."""
    await obs_client.send_request("CreateProfile", {"profileName": profile_name})


@mcp.tool()
async def remove_profile(profile_name: str, confirm: bool = False) -> None:
    """Removes a profile."""
    await obs_client.send_request(
        "RemoveProfile", {"profileName": profile_name}, confirm=confirm
    )


@mcp.tool()
async def get_profile_parameter(
    parameter_category: str, parameter_name: str
) -> Dict[str, Any]:
    """Gets a parameter from the current profile's configuration."""
    return await obs_client.send_request(
        "GetProfileParameter",
        {"parameterCategory": parameter_category, "parameterName": parameter_name},
    )


@mcp.tool()
async def set_profile_parameter(
    parameter_category: str,
    parameter_name: str,
    parameter_value: Optional[str] = None,
) -> None:
    """Sets the value of a parameter in the current profile's configuration (None to delete)."""
    await obs_client.send_request(
        "SetProfileParameter",
        {
            "parameterCategory": parameter_category,
            "parameterName": parameter_name,
            "parameterValue": parameter_value,
        },
    )


@mcp.tool()
async def get_video_settings() -> Dict[str, Any]:
    """Gets the current video settings."""
    return await obs_client.send_request("GetVideoSettings")


@mcp.tool()
async def set_video_settings(
    fps_numerator: Optional[int] = None,
    fps_denominator: Optional[int] = None,
    base_width: Optional[int] = None,
    base_height: Optional[int] = None,
    output_width: Optional[int] = None,
    output_height: Optional[int] = None,
) -> None:
    """Sets the current video settings (specify dimensions in pairs; OBS Studio supports 32-16384px)."""
    await obs_client.send_request(
        "SetVideoSettings",
        {
            "fpsNumerator": fps_numerator,
            "fpsDenominator": fps_denominator,
            "baseWidth": base_width,
            "baseHeight": base_height,
            "outputWidth": output_width,
            "outputHeight": output_height,
        },
    )


@mcp.tool()
async def get_stream_service_settings() -> Dict[str, Any]:
    """Gets the current stream service settings."""
    return await obs_client.send_request("GetStreamServiceSettings")


@mcp.tool()
async def set_stream_service_settings(
    stream_service_type: str, stream_service_settings: Dict[str, Any]
) -> None:
    """Sets the current stream service settings."""
    await obs_client.send_request(
        "SetStreamServiceSettings",
        {
            "streamServiceType": stream_service_type,
            "streamServiceSettings": stream_service_settings,
        },
    )


@mcp.tool()
async def get_record_directory() -> Dict[str, Any]:
    """Gets the current directory that the record output is set to."""
    return await obs_client.send_request("GetRecordDirectory")


@mcp.tool()
async def set_record_directory(record_directory: str) -> None:
    """Sets the current directory that the record output writes files to."""
    await obs_client.send_request(
        "SetRecordDirectory", {"recordDirectory": record_directory}
    )
