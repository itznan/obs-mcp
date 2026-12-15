#!/usr/bin/env python3

from typing import Any, Dict, Optional

from .client import obs_client
from .server import mcp


@mcp.tool()
async def get_input_list(input_kind: Optional[str] = None) -> Dict[str, Any]:
    """Gets an array of all inputs in OBS."""
    return await obs_client.send_request("GetInputList", {"inputKind": input_kind})


@mcp.tool()
async def get_input_kind_list(unversioned: Optional[bool] = None) -> Dict[str, Any]:
    """Gets an array of all available input kinds in OBS."""
    return await obs_client.send_request("GetInputKindList", {"unversioned": unversioned})


@mcp.tool()
async def get_special_inputs() -> Dict[str, Any]:
    """Gets the names of all special inputs (desktop1/2, mic1..4)."""
    return await obs_client.send_request("GetSpecialInputs")


@mcp.tool()
async def create_input(
    input_name: str,
    input_kind: str,
    scene_name: Optional[str] = None,
    scene_uuid: Optional[str] = None,
    input_settings: Optional[Dict[str, Any]] = None,
    scene_item_enabled: Optional[bool] = None,
) -> Dict[str, Any]:
    """Creates a new input, adding it as a scene item to the specified scene."""
    if not scene_name and not scene_uuid:
        raise ValueError("Either scene_name or scene_uuid is required")
    return await obs_client.send_request(
        "CreateInput",
        {
            "sceneName": scene_name,
            "sceneUuid": scene_uuid,
            "inputName": input_name,
            "inputKind": input_kind,
            "inputSettings": input_settings,
            "sceneItemEnabled": scene_item_enabled,
        },
    )


@mcp.tool()
async def remove_input(
    input_name: Optional[str] = None,
    input_uuid: Optional[str] = None,
    confirm: bool = False,
) -> None:
    """Removes an existing input."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    await obs_client.send_request(
        "RemoveInput", {"inputName": input_name, "inputUuid": input_uuid}, confirm=confirm
    )


@mcp.tool()
async def set_input_name(
    new_input_name: str,
    input_name: Optional[str] = None,
    input_uuid: Optional[str] = None,
) -> None:
    """Sets the name of an input (rename)."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    await obs_client.send_request(
        "SetInputName",
        {"inputName": input_name, "inputUuid": input_uuid, "newInputName": new_input_name},
    )


@mcp.tool()
async def get_input_default_settings(input_kind: str) -> Dict[str, Any]:
    """Gets the default settings for an input kind."""
    return await obs_client.send_request(
        "GetInputDefaultSettings", {"inputKind": input_kind}
    )


@mcp.tool()
async def get_input_settings(
    input_name: Optional[str] = None, input_uuid: Optional[str] = None
) -> Dict[str, Any]:
    """Gets the settings of an input."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    return await obs_client.send_request(
        "GetInputSettings", {"inputName": input_name, "inputUuid": input_uuid}
    )


@mcp.tool()
async def set_input_settings(
    input_settings: Dict[str, Any],
    input_name: Optional[str] = None,
    input_uuid: Optional[str] = None,
    overlay: Optional[bool] = None,
) -> None:
    """Sets the settings of an input."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    await obs_client.send_request(
        "SetInputSettings",
        {
            "inputName": input_name,
            "inputUuid": input_uuid,
            "inputSettings": input_settings,
            "overlay": overlay,
        },
    )


@mcp.tool()
async def get_input_mute(
    input_name: Optional[str] = None, input_uuid: Optional[str] = None
) -> Dict[str, Any]:
    """Gets the audio mute state of an input."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    return await obs_client.send_request(
        "GetInputMute", {"inputName": input_name, "inputUuid": input_uuid}
    )


@mcp.tool()
async def set_input_mute(
    input_muted: bool,
    input_name: Optional[str] = None,
    input_uuid: Optional[str] = None,
) -> None:
    """Sets the audio mute state of an input."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    await obs_client.send_request(
        "SetInputMute",
        {"inputName": input_name, "inputUuid": input_uuid, "inputMuted": input_muted},
    )


@mcp.tool()
async def toggle_input_mute(
    input_name: Optional[str] = None, input_uuid: Optional[str] = None
) -> Dict[str, Any]:
    """Toggles the audio mute state of an input."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    return await obs_client.send_request(
        "ToggleInputMute", {"inputName": input_name, "inputUuid": input_uuid}
    )


@mcp.tool()
async def get_input_volume(
    input_name: Optional[str] = None, input_uuid: Optional[str] = None
) -> Dict[str, Any]:
    """Gets the current volume setting of an input."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    return await obs_client.send_request(
        "GetInputVolume", {"inputName": input_name, "inputUuid": input_uuid}
    )


@mcp.tool()
async def set_input_volume(
    input_name: Optional[str] = None,
    input_uuid: Optional[str] = None,
    input_volume_mul: Optional[float] = None,
    input_volume_db: Optional[float] = None,
) -> None:
    """Sets the volume setting of an input (mul 0-20 or dB -100 to 26)."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    if input_volume_mul is None and input_volume_db is None:
        raise ValueError("Either input_volume_mul or input_volume_db must be provided")
    await obs_client.send_request(
        "SetInputVolume",
        {
            "inputName": input_name,
            "inputUuid": input_uuid,
            "inputVolumeMul": input_volume_mul,
            "inputVolumeDb": input_volume_db,
        },
    )


@mcp.tool()
async def get_input_audio_balance(
    input_name: Optional[str] = None, input_uuid: Optional[str] = None
) -> Dict[str, Any]:
    """Gets the audio balance of an input."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    return await obs_client.send_request(
        "GetInputAudioBalance", {"inputName": input_name, "inputUuid": input_uuid}
    )


@mcp.tool()
async def set_input_audio_balance(
    input_audio_balance: float,
    input_name: Optional[str] = None,
    input_uuid: Optional[str] = None,
) -> None:
    """Sets the audio balance of an input (0.0 to 1.0)."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    await obs_client.send_request(
        "SetInputAudioBalance",
        {
            "inputName": input_name,
            "inputUuid": input_uuid,
            "inputAudioBalance": input_audio_balance,
        },
    )


@mcp.tool()
async def get_input_audio_sync_offset(
    input_name: Optional[str] = None, input_uuid: Optional[str] = None
) -> Dict[str, Any]:
    """Gets the audio sync offset of an input (ms)."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    return await obs_client.send_request(
        "GetInputAudioSyncOffset", {"inputName": input_name, "inputUuid": input_uuid}
    )


@mcp.tool()
async def set_input_audio_sync_offset(
    input_audio_sync_offset: int,
    input_name: Optional[str] = None,
    input_uuid: Optional[str] = None,
) -> None:
    """Sets the audio sync offset of an input (-950ms to 20000ms)."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    await obs_client.send_request(
        "SetInputAudioSyncOffset",
        {
            "inputName": input_name,
            "inputUuid": input_uuid,
            "inputAudioSyncOffset": input_audio_sync_offset,
        },
    )


@mcp.tool()
async def get_input_audio_monitor_type(
    input_name: Optional[str] = None, input_uuid: Optional[str] = None
) -> Dict[str, Any]:
    """Gets the audio monitor type of an input."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    return await obs_client.send_request(
        "GetInputAudioMonitorType", {"inputName": input_name, "inputUuid": input_uuid}
    )


@mcp.tool()
async def set_input_audio_monitor_type(
    monitor_type: str,
    input_name: Optional[str] = None,
    input_uuid: Optional[str] = None,
) -> None:
    """Sets the audio monitor type of an input."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    await obs_client.send_request(
        "SetInputAudioMonitorType",
        {"inputName": input_name, "inputUuid": input_uuid, "monitorType": monitor_type},
    )


@mcp.tool()
async def get_input_audio_tracks(
    input_name: Optional[str] = None, input_uuid: Optional[str] = None
) -> Dict[str, Any]:
    """Gets the enable state of all 6 audio tracks (MAX_AUDIO_MIXES) of an input."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    return await obs_client.send_request(
        "GetInputAudioTracks", {"inputName": input_name, "inputUuid": input_uuid}
    )


@mcp.tool()
async def set_input_audio_tracks(
    input_audio_tracks: Dict[str, bool],
    input_name: Optional[str] = None,
    input_uuid: Optional[str] = None,
) -> None:
    """Sets the enable state of audio tracks ('1' through '6') of an input."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    await obs_client.send_request(
        "SetInputAudioTracks",
        {
            "inputName": input_name,
            "inputUuid": input_uuid,
            "inputAudioTracks": input_audio_tracks,
        },
    )


@mcp.tool()
async def get_input_deinterlace_mode(
    input_name: Optional[str] = None, input_uuid: Optional[str] = None
) -> Dict[str, Any]:
    """Gets the deinterlace mode of an input (async inputs only)."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    return await obs_client.send_request(
        "GetInputDeinterlaceMode", {"inputName": input_name, "inputUuid": input_uuid}
    )


@mcp.tool()
async def set_input_deinterlace_mode(
    deinterlace_mode: str,
    input_name: Optional[str] = None,
    input_uuid: Optional[str] = None,
) -> None:
    """Sets the deinterlace mode of an input (async inputs only)."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    await obs_client.send_request(
        "SetInputDeinterlaceMode",
        {
            "inputName": input_name,
            "inputUuid": input_uuid,
            "inputDeinterlaceMode": deinterlace_mode,
        },
    )


@mcp.tool()
async def get_input_deinterlace_field_order(
    input_name: Optional[str] = None, input_uuid: Optional[str] = None
) -> Dict[str, Any]:
    """Gets the deinterlace field order of an input (async inputs only)."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    return await obs_client.send_request(
        "GetInputDeinterlaceFieldOrder",
        {"inputName": input_name, "inputUuid": input_uuid},
    )


@mcp.tool()
async def set_input_deinterlace_field_order(
    field_order: str,
    input_name: Optional[str] = None,
    input_uuid: Optional[str] = None,
) -> None:
    """Sets the deinterlace field order of an input (async inputs only)."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    await obs_client.send_request(
        "SetInputDeinterlaceFieldOrder",
        {
            "inputName": input_name,
            "inputUuid": input_uuid,
            "inputDeinterlaceFieldOrder": field_order,
        },
    )


@mcp.tool()
async def get_input_properties_list_property_items(
    property_name: str,
    input_name: Optional[str] = None,
    input_uuid: Optional[str] = None,
) -> Dict[str, Any]:
    """Gets the items of a list property from an input's properties."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    return await obs_client.send_request(
        "GetInputPropertiesListPropertyItems",
        {"inputName": input_name, "inputUuid": input_uuid, "propertyName": property_name},
    )


@mcp.tool()
async def press_input_properties_button(
    property_name: str,
    input_name: Optional[str] = None,
    input_uuid: Optional[str] = None,
) -> None:
    """Presses a button in the properties of an input (e.g. 'refreshnocache')."""
    if not input_name and not input_uuid:
        raise ValueError("Either input_name or input_uuid is required")
    await obs_client.send_request(
        "PressInputPropertiesButton",
        {"inputName": input_name, "inputUuid": input_uuid, "propertyName": property_name},
    )
