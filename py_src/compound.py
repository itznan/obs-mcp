#!/usr/bin/env python3

import json
import logging
from typing import Any, Dict, List, Optional, Union

from .client import SERVER_VERSION, obs_client
from .screenshot_util import format_screenshot_content
from .server import mcp

logger = logging.getLogger("obs_compound")


@mcp.tool()
async def obs_manage_recording(
    action: str, chapter_name: Optional[str] = None, confirm: bool = False
) -> str:
    """Consolidated tool for managing OBS recording.
    Actions: status | get_status | start | stop | toggle | pause | resume | toggle_pause | split | split_file | create_chapter
    """
    try:
        result = None
        if action in ("status", "get_status"):
            result = await obs_client.send_request("GetRecordStatus")
        elif action == "start":
            result = await obs_client.send_request("StartRecord", confirm=confirm)
        elif action == "stop":
            result = await obs_client.send_request("StopRecord", confirm=confirm)
        elif action == "toggle":
            result = await obs_client.send_request("ToggleRecord", confirm=confirm)
        elif action == "pause":
            result = await obs_client.send_request("PauseRecord")
        elif action == "resume":
            result = await obs_client.send_request("ResumeRecord")
        elif action == "toggle_pause":
            result = await obs_client.send_request("ToggleRecordPause")
        elif action in ("split", "split_file"):
            result = await obs_client.send_request("SplitRecordFile")
        elif action == "create_chapter":
            result = await obs_client.send_request(
                "CreateRecordChapter", {"chapterName": chapter_name}
            )
        else:
            raise ValueError(f"Unknown recording action: {action}")

        return json.dumps(
            result or {"status": f"Successfully executed recording action '{action}'"},
            indent=2,
        )
    except Exception as e:
        return f"Error executing recording action '{action}': {e}"


@mcp.tool()
async def obs_manage_streaming(
    action: str, caption_text: Optional[str] = None, confirm: bool = False
) -> str:
    """Consolidated tool for managing live streaming.
    Actions: status | get_status | start | stop | toggle | send_caption
    """
    try:
        result = None
        if action in ("status", "get_status"):
            result = await obs_client.send_request("GetStreamStatus")
        elif action == "start":
            result = await obs_client.send_request("StartStream", confirm=confirm)
        elif action == "stop":
            result = await obs_client.send_request("StopStream", confirm=confirm)
        elif action == "toggle":
            result = await obs_client.send_request("ToggleStream", confirm=confirm)
        elif action == "send_caption":
            if not caption_text:
                raise ValueError("caption_text is required for send_caption")
            result = await obs_client.send_request(
                "SendStreamCaption", {"captionText": caption_text}
            )
        else:
            raise ValueError(f"Unknown streaming action: {action}")

        return json.dumps(
            result or {"status": f"Successfully executed streaming action '{action}'"},
            indent=2,
        )
    except Exception as e:
        return f"Error executing streaming action '{action}': {e}"


@mcp.tool()
async def obs_manage_scenes(
    action: str,
    scene_name: Optional[str] = None,
    scene_uuid: Optional[str] = None,
    new_scene_name: Optional[str] = None,
    transition_name: Optional[str] = None,
    transition_duration: Optional[int] = None,
    confirm: bool = False,
) -> str:
    """Consolidated tool for managing scenes, preview, groups, and transition overrides.
    Actions: list | get_current | set_current | get_preview | set_preview | create | remove | rename | list_groups | get_transition_override | set_transition_override | studio_transition
    """
    try:
        result = None
        if action == "list":
            result = await obs_client.send_request("GetSceneList")
        elif action == "get_current":
            result = await obs_client.send_request("GetCurrentProgramScene")
        elif action == "set_current":
            if not scene_name and not scene_uuid:
                raise ValueError("scene_name or scene_uuid is required")
            result = await obs_client.send_request(
                "SetCurrentProgramScene", {"sceneName": scene_name, "sceneUuid": scene_uuid}
            )
        elif action == "get_preview":
            result = await obs_client.send_request("GetCurrentPreviewScene")
        elif action == "set_preview":
            if not scene_name and not scene_uuid:
                raise ValueError("scene_name or scene_uuid is required")
            result = await obs_client.send_request(
                "SetCurrentPreviewScene", {"sceneName": scene_name, "sceneUuid": scene_uuid}
            )
        elif action == "create":
            if not scene_name:
                raise ValueError("scene_name required for create")
            result = await obs_client.send_request("CreateScene", {"sceneName": scene_name})
        elif action == "remove":
            if not scene_name and not scene_uuid:
                raise ValueError("scene_name or scene_uuid is required")
            result = await obs_client.send_request(
                "RemoveScene",
                {"sceneName": scene_name, "sceneUuid": scene_uuid},
                confirm=confirm,
            )
        elif action == "rename":
            if not new_scene_name:
                raise ValueError("new_scene_name required for rename")
            result = await obs_client.send_request(
                "SetSceneName",
                {
                    "sceneName": scene_name,
                    "sceneUuid": scene_uuid,
                    "newSceneName": new_scene_name,
                },
            )
        elif action == "list_groups":
            result = await obs_client.send_request("GetGroupList")
        elif action == "get_transition_override":
            result = await obs_client.send_request(
                "GetSceneSceneTransitionOverride",
                {"sceneName": scene_name, "sceneUuid": scene_uuid},
            )
        elif action == "set_transition_override":
            result = await obs_client.send_request(
                "SetSceneSceneTransitionOverride",
                {
                    "sceneName": scene_name,
                    "sceneUuid": scene_uuid,
                    "transitionName": transition_name,
                    "transitionDuration": transition_duration,
                },
            )
        elif action == "studio_transition":
            result = await obs_client.send_request("TriggerStudioModeTransition")
        else:
            raise ValueError(f"Unknown scene action: {action}")

        return json.dumps(
            result or {"status": f"Successfully executed scene action '{action}'"}, indent=2
        )
    except Exception as e:
        return f"Error executing scene action '{action}': {e}"


@mcp.tool()
async def obs_manage_scene_items(
    action: str,
    scene_name: Optional[str] = None,
    scene_uuid: Optional[str] = None,
    scene_item_id: Optional[int] = None,
    source_name: Optional[str] = None,
    source_uuid: Optional[str] = None,
    group_name: Optional[str] = None,
    search_offset: Optional[int] = None,
    destination_scene_name: Optional[str] = None,
    destination_scene_uuid: Optional[str] = None,
    scene_item_enabled: Optional[bool] = None,
    scene_item_locked: Optional[bool] = None,
    scene_item_index: Optional[int] = None,
    scene_item_transform: Optional[Dict[str, Any]] = None,
    scene_item_blend_mode: Optional[str] = None,
    private_settings: Optional[Dict[str, Any]] = None,
    overlay: Optional[bool] = None,
    confirm: bool = False,
) -> str:
    """Consolidated tool for managing scene items: lists, transforms, visibility, locking, ordering, blend modes, groups, and private settings.
    Actions: list | get_id | create | duplicate | remove | get_source | get_transform | set_transform | get_enabled | set_enabled | get_locked | set_locked | get_index | set_index | get_blend_mode | set_blend_mode | list_group_items | get_private_settings | set_private_settings
    """
    try:
        data: Dict[str, Any] = {}
        if scene_name:
            data["sceneName"] = scene_name
        if scene_uuid:
            data["sceneUuid"] = scene_uuid
        if scene_item_id is not None:
            data["sceneItemId"] = scene_item_id

        result = None
        if action == "list":
            result = await obs_client.send_request("GetSceneItemList", data)
        elif action == "get_id":
            if not source_name:
                raise ValueError("source_name is required for get_id")
            data["sourceName"] = source_name
            if search_offset is not None:
                data["searchOffset"] = search_offset
            result = await obs_client.send_request("GetSceneItemId", data)
        elif action == "create":
            if not source_name and not source_uuid:
                raise ValueError("source_name or source_uuid is required for create")
            if source_name:
                data["sourceName"] = source_name
            if source_uuid:
                data["sourceUuid"] = source_uuid
            if scene_item_enabled is not None:
                data["sceneItemEnabled"] = scene_item_enabled
            result = await obs_client.send_request("CreateSceneItem", data)
        elif action == "duplicate":
            if scene_item_id is None:
                raise ValueError("scene_item_id is required")
            if destination_scene_name:
                data["destinationSceneName"] = destination_scene_name
            if destination_scene_uuid:
                data["destinationSceneUuid"] = destination_scene_uuid
            result = await obs_client.send_request("DuplicateSceneItem", data)
        elif action == "remove":
            if scene_item_id is None:
                raise ValueError("scene_item_id is required")
            result = await obs_client.send_request("RemoveSceneItem", data, confirm=confirm)
        elif action == "get_source":
            if scene_item_id is None:
                raise ValueError("scene_item_id is required")
            result = await obs_client.send_request("GetSceneItemSource", data)
        elif action == "get_transform":
            if scene_item_id is None:
                raise ValueError("scene_item_id is required")
            result = await obs_client.send_request("GetSceneItemTransform", data)
        elif action == "set_transform":
            if scene_item_id is None or scene_item_transform is None:
                raise ValueError("scene_item_id and scene_item_transform are required")
            data["sceneItemTransform"] = scene_item_transform
            result = await obs_client.send_request("SetSceneItemTransform", data)
        elif action == "get_enabled":
            if scene_item_id is None:
                raise ValueError("scene_item_id is required")
            result = await obs_client.send_request("GetSceneItemEnabled", data)
        elif action == "set_enabled":
            if scene_item_id is None or scene_item_enabled is None:
                raise ValueError("scene_item_id and scene_item_enabled are required")
            data["sceneItemEnabled"] = scene_item_enabled
            result = await obs_client.send_request("SetSceneItemEnabled", data)
        elif action == "get_locked":
            if scene_item_id is None:
                raise ValueError("scene_item_id is required")
            result = await obs_client.send_request("GetSceneItemLocked", data)
        elif action == "set_locked":
            if scene_item_id is None or scene_item_locked is None:
                raise ValueError("scene_item_id and scene_item_locked are required")
            data["sceneItemLocked"] = scene_item_locked
            result = await obs_client.send_request("SetSceneItemLocked", data)
        elif action == "get_index":
            if scene_item_id is None:
                raise ValueError("scene_item_id is required")
            result = await obs_client.send_request("GetSceneItemIndex", data)
        elif action == "set_index":
            if scene_item_id is None or scene_item_index is None:
                raise ValueError("scene_item_id and scene_item_index are required")
            data["sceneItemIndex"] = scene_item_index
            result = await obs_client.send_request("SetSceneItemIndex", data)
        elif action == "get_blend_mode":
            if scene_item_id is None:
                raise ValueError("scene_item_id is required")
            result = await obs_client.send_request("GetSceneItemBlendMode", data)
        elif action == "set_blend_mode":
            if scene_item_id is None or not scene_item_blend_mode:
                raise ValueError("scene_item_id and scene_item_blend_mode are required")
            data["sceneItemBlendMode"] = scene_item_blend_mode
            result = await obs_client.send_request("SetSceneItemBlendMode", data)
        elif action == "list_group_items":
            if group_name and "sceneName" not in data:
                data["sceneName"] = group_name
            result = await obs_client.send_request("GetGroupSceneItemList", data)
        elif action == "get_private_settings":
            if scene_item_id is None:
                raise ValueError("scene_item_id is required")
            result = await obs_client.send_request("GetSceneItemPrivateSettings", data)
        elif action == "set_private_settings":
            if scene_item_id is None or private_settings is None:
                raise ValueError("scene_item_id and private_settings are required")
            data["sceneItemSettings"] = private_settings
            if overlay is not None:
                data["overlay"] = overlay
            result = await obs_client.send_request("SetSceneItemPrivateSettings", data)
        else:
            raise ValueError(f"Unknown scene item action: {action}")

        return json.dumps(
            result or {"status": f"Successfully executed scene item action '{action}'"},
            indent=2,
        )
    except Exception as e:
        return f"Error executing scene item action '{action}': {e}"


@mcp.tool()
async def obs_manage_inputs(
    action: str,
    input_name: Optional[str] = None,
    input_uuid: Optional[str] = None,
    new_input_name: Optional[str] = None,
    input_kind: Optional[str] = None,
    input_settings: Optional[Dict[str, Any]] = None,
    overlay: Optional[bool] = None,
    scene_name: Optional[str] = None,
    scene_uuid: Optional[str] = None,
    input_muted: Optional[bool] = None,
    input_volume_db: Optional[float] = None,
    input_volume_mul: Optional[float] = None,
    input_audio_balance: Optional[float] = None,
    input_audio_sync_offset: Optional[int] = None,
    monitor_type: Optional[str] = None,
    audio_tracks: Optional[Dict[str, bool]] = None,
    deinterlace_mode: Optional[str] = None,
    deinterlace_field_order: Optional[str] = None,
    property_name: Optional[str] = None,
    confirm: bool = False,
) -> str:
    """Consolidated tool for managing audio/video inputs: creation, settings, volume, mute, balance, sync, monitoring, tracks, deinterlacing, and properties.
    Actions: list | list_kinds | list_special | get_default_settings | get_settings | set_settings | create | remove | rename | get_mute | set_mute | toggle_mute | get_volume | set_volume | get_balance | set_balance | get_sync_offset | set_sync_offset | get_monitor_type | set_monitor_type | get_audio_tracks | set_audio_tracks | get_deinterlace_mode | set_deinterlace_mode | get_deinterlace_field_order | set_deinterlace_field_order | get_property_items | press_button
    """
    try:
        data: Dict[str, Any] = {}
        if input_name:
            data["inputName"] = input_name
        if input_uuid:
            data["inputUuid"] = input_uuid

        result = None
        if action == "list":
            if input_kind:
                data["inputKind"] = input_kind
            result = await obs_client.send_request("GetInputList", data if data else None)
        elif action == "list_kinds":
            result = await obs_client.send_request("GetInputKindList")
        elif action == "list_special":
            result = await obs_client.send_request("GetSpecialInputs")
        elif action == "get_default_settings":
            if not input_kind:
                raise ValueError("input_kind is required")
            result = await obs_client.send_request(
                "GetInputDefaultSettings", {"inputKind": input_kind}
            )
        elif action == "get_settings":
            result = await obs_client.send_request("GetInputSettings", data)
        elif action == "set_settings":
            if input_settings is None:
                raise ValueError("input_settings is required")
            data["inputSettings"] = input_settings
            if overlay is not None:
                data["overlay"] = overlay
            result = await obs_client.send_request("SetInputSettings", data)
        elif action == "create":
            if not input_name or not input_kind or (not scene_name and not scene_uuid):
                raise ValueError("input_name, input_kind, and scene_name/scene_uuid are required")
            data["inputKind"] = input_kind
            if scene_name:
                data["sceneName"] = scene_name
            if scene_uuid:
                data["sceneUuid"] = scene_uuid
            if input_settings is not None:
                data["inputSettings"] = input_settings
            result = await obs_client.send_request("CreateInput", data)
        elif action == "remove":
            result = await obs_client.send_request("RemoveInput", data, confirm=confirm)
        elif action == "rename":
            if not new_input_name:
                raise ValueError("new_input_name is required")
            data["newInputName"] = new_input_name
            result = await obs_client.send_request("SetInputName", data)
        elif action == "get_mute":
            result = await obs_client.send_request("GetInputMute", data)
        elif action == "set_mute":
            if input_muted is None:
                raise ValueError("input_muted is required")
            data["inputMuted"] = input_muted
            result = await obs_client.send_request("SetInputMute", data)
        elif action == "toggle_mute":
            result = await obs_client.send_request("ToggleInputMute", data)
        elif action == "get_volume":
            result = await obs_client.send_request("GetInputVolume", data)
        elif action == "set_volume":
            if input_volume_db is None and input_volume_mul is None:
                raise ValueError("input_volume_db or input_volume_mul is required")
            if input_volume_db is not None:
                data["inputVolumeDb"] = input_volume_db
            if input_volume_mul is not None:
                data["inputVolumeMul"] = input_volume_mul
            result = await obs_client.send_request("SetInputVolume", data)
        elif action == "get_balance":
            result = await obs_client.send_request("GetInputAudioBalance", data)
        elif action == "set_balance":
            if input_audio_balance is None:
                raise ValueError("input_audio_balance is required")
            data["inputAudioBalance"] = input_audio_balance
            result = await obs_client.send_request("SetInputAudioBalance", data)
        elif action == "get_sync_offset":
            result = await obs_client.send_request("GetInputAudioSyncOffset", data)
        elif action == "set_sync_offset":
            if input_audio_sync_offset is None:
                raise ValueError("input_audio_sync_offset is required")
            data["inputAudioSyncOffset"] = input_audio_sync_offset
            result = await obs_client.send_request("SetInputAudioSyncOffset", data)
        elif action == "get_monitor_type":
            result = await obs_client.send_request("GetInputAudioMonitorType", data)
        elif action == "set_monitor_type":
            if not monitor_type:
                raise ValueError("monitor_type is required")
            data["monitorType"] = monitor_type
            result = await obs_client.send_request("SetInputAudioMonitorType", data)
        elif action == "get_audio_tracks":
            result = await obs_client.send_request("GetInputAudioTracks", data)
        elif action == "set_audio_tracks":
            if audio_tracks is None:
                raise ValueError("audio_tracks is required")
            data["inputAudioTracks"] = audio_tracks
            result = await obs_client.send_request("SetInputAudioTracks", data)
        elif action == "get_deinterlace_mode":
            result = await obs_client.send_request("GetInputDeinterlaceMode", data)
        elif action == "set_deinterlace_mode":
            if not deinterlace_mode:
                raise ValueError("deinterlace_mode is required")
            data["inputDeinterlaceMode"] = deinterlace_mode
            result = await obs_client.send_request("SetInputDeinterlaceMode", data)
        elif action == "get_deinterlace_field_order":
            result = await obs_client.send_request("GetInputDeinterlaceFieldOrder", data)
        elif action == "set_deinterlace_field_order":
            if not deinterlace_field_order:
                raise ValueError("deinterlace_field_order is required")
            data["inputDeinterlaceFieldOrder"] = deinterlace_field_order
            result = await obs_client.send_request("SetInputDeinterlaceFieldOrder", data)
        elif action == "get_property_items":
            if not property_name:
                raise ValueError("property_name is required")
            data["propertyName"] = property_name
            result = await obs_client.send_request("GetInputPropertiesListPropertyItems", data)
        elif action == "press_button":
            if not property_name:
                raise ValueError("property_name is required")
            data["propertyName"] = property_name
            result = await obs_client.send_request("PressInputPropertiesButton", data)
        else:
            raise ValueError(f"Unknown input action: {action}")

        return json.dumps(
            result or {"status": f"Successfully executed input action '{action}'"}, indent=2
        )
    except Exception as e:
        return f"Error executing input action '{action}': {e}"


@mcp.tool()
async def obs_manage_filters(
    action: str,
    source_name: Optional[str] = None,
    source_uuid: Optional[str] = None,
    filter_name: Optional[str] = None,
    new_filter_name: Optional[str] = None,
    filter_kind: Optional[str] = None,
    filter_settings: Optional[Dict[str, Any]] = None,
    filter_index: Optional[int] = None,
    filter_enabled: Optional[bool] = None,
    overlay: Optional[bool] = None,
) -> str:
    """Consolidated tool for managing audio and video filters.
    Actions: list | list_kinds | get_default_settings | get | create | remove | rename | set_name | set_settings | set_index | set_enabled
    """
    try:
        data: Dict[str, Any] = {}
        if source_name:
            data["sourceName"] = source_name
        if source_uuid:
            data["sourceUuid"] = source_uuid
        if filter_name:
            data["filterName"] = filter_name

        result = None
        if action == "list":
            result = await obs_client.send_request("GetSourceFilterList", data)
        elif action == "list_kinds":
            result = await obs_client.send_request("GetSourceFilterKindList")
        elif action == "get_default_settings":
            if not filter_kind:
                raise ValueError("filter_kind is required")
            result = await obs_client.send_request(
                "GetSourceFilterDefaultSettings", {"filterKind": filter_kind}
            )
        elif action == "get":
            result = await obs_client.send_request("GetSourceFilter", data)
        elif action == "create":
            if not filter_kind or not filter_name:
                raise ValueError("filter_name and filter_kind are required")
            data["filterKind"] = filter_kind
            if filter_settings is not None:
                data["filterSettings"] = filter_settings
            result = await obs_client.send_request("CreateSourceFilter", data)
        elif action == "remove":
            result = await obs_client.send_request("RemoveSourceFilter", data)
        elif action in ("rename", "set_name"):
            if not new_filter_name:
                raise ValueError("new_filter_name is required")
            data["newFilterName"] = new_filter_name
            result = await obs_client.send_request("SetSourceFilterName", data)
        elif action == "set_settings":
            if filter_settings is None:
                raise ValueError("filter_settings is required")
            data["filterSettings"] = filter_settings
            if overlay is not None:
                data["overlay"] = overlay
            result = await obs_client.send_request("SetSourceFilterSettings", data)
        elif action == "set_index":
            if filter_index is None:
                raise ValueError("filter_index is required")
            data["filterIndex"] = filter_index
            result = await obs_client.send_request("SetSourceFilterIndex", data)
        elif action == "set_enabled":
            if filter_enabled is None:
                raise ValueError("filter_enabled is required")
            data["filterEnabled"] = filter_enabled
            result = await obs_client.send_request("SetSourceFilterEnabled", data)
        else:
            raise ValueError(f"Unknown filter action: {action}")

        return json.dumps(
            result or {"status": f"Successfully executed filter action '{action}'"}, indent=2
        )
    except Exception as e:
        return f"Error executing filter action '{action}': {e}"


@mcp.tool()
async def obs_manage_transitions(
    action: str,
    transition_name: Optional[str] = None,
    transition_duration: Optional[int] = None,
    transition_settings: Optional[Dict[str, Any]] = None,
    overlay: Optional[bool] = None,
    tbar_position: Optional[float] = None,
    tbar_release: Optional[bool] = None,
) -> str:
    """Consolidated tool for managing scene transitions and T-Bar controls.
    Actions: list | list_kinds | get_current | set_current | set_duration | get_cursor | trigger | set_settings | set_tbar
    """
    try:
        result = None
        if action == "list":
            result = await obs_client.send_request("GetSceneTransitionList")
        elif action == "list_kinds":
            result = await obs_client.send_request("GetTransitionKindList")
        elif action == "get_current":
            result = await obs_client.send_request("GetCurrentSceneTransition")
        elif action == "set_current":
            if not transition_name:
                raise ValueError("transition_name is required")
            result = await obs_client.send_request(
                "SetCurrentSceneTransition", {"transitionName": transition_name}
            )
        elif action == "set_duration":
            if transition_duration is None:
                raise ValueError("transition_duration is required")
            result = await obs_client.send_request(
                "SetCurrentSceneTransitionDuration",
                {"transitionDuration": transition_duration},
            )
        elif action == "get_cursor":
            result = await obs_client.send_request("GetCurrentSceneTransitionCursor")
        elif action == "trigger":
            result = await obs_client.send_request("TriggerStudioModeTransition")
        elif action == "set_settings":
            if transition_settings is None:
                raise ValueError("transition_settings is required")
            result = await obs_client.send_request(
                "SetCurrentSceneTransitionSettings",
                {"transitionSettings": transition_settings, "overlay": overlay},
            )
        elif action == "set_tbar":
            if tbar_position is None:
                raise ValueError("tbar_position is required")
            result = await obs_client.send_request(
                "SetTBarPosition", {"position": tbar_position, "release": tbar_release}
            )
        else:
            raise ValueError(f"Unknown transition action: {action}")

        return json.dumps(
            result or {"status": f"Successfully executed transition action '{action}'"},
            indent=2,
        )
    except Exception as e:
        return f"Error executing transition action '{action}': {e}"


@mcp.tool()
async def obs_manage_outputs(
    action: str,
    output_name: Optional[str] = None,
    output_settings: Optional[Dict[str, Any]] = None,
) -> str:
    """Consolidated tool for managing OBS outputs, Virtual Camera, and Replay Buffer.
    Actions: list | status | get_status | start | stop | toggle | get_settings | set_settings | virtual_cam_status | virtual_cam_start | virtual_cam_stop | virtual_cam_toggle | get_virtual_cam_status | start_virtual_cam | stop_virtual_cam | toggle_virtual_cam | replay_buffer_status | replay_buffer_start | replay_buffer_stop | replay_buffer_toggle | replay_buffer_save | replay_buffer_last | get_replay_buffer_status | start_replay_buffer | stop_replay_buffer | toggle_replay_buffer | save_replay_buffer | get_last_replay
    """
    try:
        data: Dict[str, Any] = {}
        if output_name:
            data["outputName"] = output_name

        result = None
        if action == "list":
            result = await obs_client.send_request("GetOutputList")
        elif action in ("status", "get_status"):
            if not output_name:
                raise ValueError("output_name is required")
            result = await obs_client.send_request("GetOutputStatus", data)
        elif action == "start":
            if not output_name:
                raise ValueError("output_name is required")
            result = await obs_client.send_request("StartOutput", data)
        elif action == "stop":
            if not output_name:
                raise ValueError("output_name is required")
            result = await obs_client.send_request("StopOutput", data)
        elif action == "toggle":
            if not output_name:
                raise ValueError("output_name is required")
            result = await obs_client.send_request("ToggleOutput", data)
        elif action == "get_settings":
            if not output_name:
                raise ValueError("output_name is required")
            result = await obs_client.send_request("GetOutputSettings", data)
        elif action == "set_settings":
            if not output_name or output_settings is None:
                raise ValueError("output_name and output_settings are required")
            result = await obs_client.send_request(
                "SetOutputSettings",
                {"outputName": output_name, "outputSettings": output_settings},
            )
        elif action in ("virtual_cam_status", "get_virtual_cam_status"):
            result = await obs_client.send_request("GetVirtualCamStatus")
        elif action in ("virtual_cam_start", "start_virtual_cam"):
            result = await obs_client.send_request("StartVirtualCam")
        elif action in ("virtual_cam_stop", "stop_virtual_cam"):
            result = await obs_client.send_request("StopVirtualCam")
        elif action in ("virtual_cam_toggle", "toggle_virtual_cam"):
            result = await obs_client.send_request("ToggleVirtualCam")
        elif action in ("replay_buffer_status", "get_replay_buffer_status"):
            result = await obs_client.send_request("GetReplayBufferStatus")
        elif action in ("replay_buffer_start", "start_replay_buffer"):
            result = await obs_client.send_request("StartReplayBuffer")
        elif action in ("replay_buffer_stop", "stop_replay_buffer"):
            result = await obs_client.send_request("StopReplayBuffer")
        elif action in ("replay_buffer_toggle", "toggle_replay_buffer"):
            result = await obs_client.send_request("ToggleReplayBuffer")
        elif action in ("replay_buffer_save", "save_replay_buffer"):
            result = await obs_client.send_request("SaveReplayBuffer")
        elif action in ("replay_buffer_last", "get_last_replay"):
            result = await obs_client.send_request("GetLastReplayBufferReplay")
        else:
            raise ValueError(f"Unknown output action: {action}")

        return json.dumps(
            result or {"status": f"Successfully executed output action '{action}'"}, indent=2
        )
    except Exception as e:
        return f"Error executing output action '{action}': {e}"


@mcp.tool()
async def obs_manage_media(
    action: str,
    input_name: Optional[str] = None,
    input_uuid: Optional[str] = None,
    media_action: Optional[str] = None,
    media_cursor: Optional[int] = None,
) -> str:
    """Consolidated tool for managing media playback inputs.
    Actions: get_status | set_cursor | offset_cursor | trigger_action
    """
    try:
        data: Dict[str, Any] = {}
        if input_name:
            data["inputName"] = input_name
        if input_uuid:
            data["inputUuid"] = input_uuid

        result = None
        if action == "get_status":
            result = await obs_client.send_request("GetMediaInputStatus", data)
        elif action == "set_cursor":
            if media_cursor is None:
                raise ValueError("media_cursor is required")
            data["mediaCursor"] = media_cursor
            result = await obs_client.send_request("SetMediaInputCursor", data)
        elif action == "offset_cursor":
            if media_cursor is None:
                raise ValueError("media_cursor offset is required")
            data["mediaCursorOffset"] = media_cursor
            result = await obs_client.send_request("OffsetMediaInputCursor", data)
        elif action == "trigger_action":
            if not media_action:
                raise ValueError("media_action is required")
            data["mediaAction"] = media_action
            result = await obs_client.send_request("TriggerMediaInputAction", data)
        else:
            raise ValueError(f"Unknown media action: {action}")

        return json.dumps(
            result or {"status": f"Successfully executed media action '{action}'"}, indent=2
        )
    except Exception as e:
        return f"Error executing media action '{action}': {e}"


@mcp.tool()
async def obs_manage_sources(
    action: str,
    source_name: Optional[str] = None,
    source_uuid: Optional[str] = None,
    image_format: Optional[str] = None,
    image_file_path: Optional[str] = None,
    image_width: Optional[int] = None,
    image_height: Optional[int] = None,
    image_compression_quality: Optional[int] = None,
    source_settings: Optional[Dict[str, Any]] = None,
    overlay: Optional[bool] = None,
) -> Any:
    """Consolidated tool for source utility (active state, multimodal screenshots, private settings).
    Actions: get_active | get_screenshot | save_screenshot | get_private_settings | set_private_settings
    """
    try:
        result = None
        if action == "get_active":
            result = await obs_client.send_request(
                "GetSourceActive", {"sourceName": source_name, "sourceUuid": source_uuid}
            )
        elif action == "get_screenshot":
            target_source_name = source_name
            if not target_source_name and not source_uuid:
                try:
                    current_scene = await obs_client.send_request("GetCurrentProgramScene")
                    target_source_name = current_scene.get(
                        "currentProgramSceneName"
                    ) or current_scene.get("sceneName")
                except Exception:
                    pass
            fmt = image_format or "png"
            width = image_width or 960
            quality = image_compression_quality if image_compression_quality is not None else 80
            response = await obs_client.send_request(
                "GetSourceScreenshot",
                {
                    "sourceName": target_source_name,
                    "sourceUuid": source_uuid,
                    "imageFormat": fmt,
                    "imageWidth": width,
                    "imageHeight": image_height,
                    "imageCompressionQuality": quality,
                },
            )
            return format_screenshot_content(
                response.get("imageData", ""),
                target_source_name or source_uuid,
                fmt,
                width,
            )
        elif action == "save_screenshot":
            if not image_format or not image_file_path:
                raise ValueError("image_format and image_file_path are required")
            result = await obs_client.send_request(
                "SaveSourceScreenshot",
                {
                    "sourceName": source_name,
                    "sourceUuid": source_uuid,
                    "imageFormat": image_format,
                    "imageFilePath": image_file_path,
                    "imageWidth": image_width,
                    "imageHeight": image_height,
                    "imageCompressionQuality": image_compression_quality,
                },
            )
        elif action == "get_private_settings":
            result = await obs_client.send_request(
                "GetSourcePrivateSettings",
                {"sourceName": source_name, "sourceUuid": source_uuid},
            )
        elif action == "set_private_settings":
            if source_settings is None:
                raise ValueError("source_settings is required")
            result = await obs_client.send_request(
                "SetSourcePrivateSettings",
                {
                    "sourceName": source_name,
                    "sourceUuid": source_uuid,
                    "sourceSettings": source_settings,
                    "overlay": overlay,
                },
            )
        else:
            raise ValueError(f"Unknown source action: {action}")

        return json.dumps(
            result or {"status": f"Successfully executed source action '{action}'"}, indent=2
        )
    except Exception as e:
        return f"Error executing source action '{action}': {e}"


@mcp.tool()
async def obs_manage_config(
    action: str,
    parameter_category: Optional[str] = None,
    parameter_name: Optional[str] = None,
    parameter_value: Optional[str] = None,
    profile_name: Optional[str] = None,
    scene_collection_name: Optional[str] = None,
    realm: Optional[str] = None,
    slot_name: Optional[str] = None,
    slot_value: Any = None,
    video_settings: Optional[Dict[str, Any]] = None,
    stream_service_type: Optional[str] = None,
    stream_service_settings: Optional[Dict[str, Any]] = None,
    record_directory: Optional[str] = None,
    confirm: bool = False,
) -> str:
    """Consolidated tool for OBS configuration: profiles, scene collections, video parameters, stream service, record directory, and persistent settings.
    Actions: get_persistent_data | set_persistent_data | list_scene_collections | get_current_scene_collection | set_current_scene_collection | set_scene_collection | create_scene_collection | list_profiles | get_current_profile | set_current_profile | set_profile | create_profile | remove_profile | get_profile_parameter | set_profile_parameter | get_video_settings | set_video_settings | get_stream_service_settings | set_stream_service_settings | get_record_directory | set_record_directory
    """
    try:
        result = None
        if action == "get_persistent_data":
            if not realm or not slot_name:
                raise ValueError("realm and slot_name are required")
            result = await obs_client.send_request(
                "GetPersistentData", {"realm": realm, "slotName": slot_name}
            )
        elif action == "set_persistent_data":
            if not realm or not slot_name or slot_value is None:
                raise ValueError("realm, slot_name, and slot_value are required")
            result = await obs_client.send_request(
                "SetPersistentData",
                {"realm": realm, "slotName": slot_name, "slotValue": slot_value},
            )
        elif action == "list_scene_collections":
            result = await obs_client.send_request("GetSceneCollectionList")
        elif action == "get_current_scene_collection":
            res = await obs_client.send_request("GetSceneCollectionList")
            result = {
                "currentSceneCollectionName": res.get("currentSceneCollectionName")
            }
        elif action in ("set_current_scene_collection", "set_scene_collection"):
            if not scene_collection_name:
                raise ValueError("scene_collection_name is required")
            result = await obs_client.send_request(
                "SetCurrentSceneCollection",
                {"sceneCollectionName": scene_collection_name},
                confirm=confirm,
            )
        elif action == "create_scene_collection":
            if not scene_collection_name:
                raise ValueError("scene_collection_name is required")
            result = await obs_client.send_request(
                "CreateSceneCollection", {"sceneCollectionName": scene_collection_name}
            )
        elif action == "list_profiles":
            result = await obs_client.send_request("GetProfileList")
        elif action == "get_current_profile":
            res = await obs_client.send_request("GetProfileList")
            result = {"currentProfileName": res.get("currentProfileName")}
        elif action in ("set_current_profile", "set_profile"):
            if not profile_name:
                raise ValueError("profile_name is required")
            result = await obs_client.send_request(
                "SetCurrentProfile", {"profileName": profile_name}
            )
        elif action == "create_profile":
            if not profile_name:
                raise ValueError("profile_name is required")
            result = await obs_client.send_request(
                "CreateProfile", {"profileName": profile_name}
            )
        elif action == "remove_profile":
            if not profile_name:
                raise ValueError("profile_name is required")
            result = await obs_client.send_request(
                "RemoveProfile", {"profileName": profile_name}, confirm=confirm
            )
        elif action == "get_profile_parameter":
            if not parameter_category or not parameter_name:
                raise ValueError("parameter_category and parameter_name are required")
            result = await obs_client.send_request(
                "GetProfileParameter",
                {
                    "parameterCategory": parameter_category,
                    "parameterName": parameter_name,
                },
            )
        elif action == "set_profile_parameter":
            if not parameter_category or not parameter_name:
                raise ValueError("parameter_category and parameter_name are required")
            result = await obs_client.send_request(
                "SetProfileParameter",
                {
                    "parameterCategory": parameter_category,
                    "parameterName": parameter_name,
                    "parameterValue": parameter_value,
                },
            )
        elif action == "get_video_settings":
            result = await obs_client.send_request("GetVideoSettings")
        elif action == "set_video_settings":
            if video_settings is None:
                raise ValueError("video_settings is required")
            result = await obs_client.send_request("SetVideoSettings", video_settings)
        elif action == "get_stream_service_settings":
            result = await obs_client.send_request("GetStreamServiceSettings")
        elif action == "set_stream_service_settings":
            if not stream_service_type or stream_service_settings is None:
                raise ValueError(
                    "stream_service_type and stream_service_settings are required"
                )
            result = await obs_client.send_request(
                "SetStreamServiceSettings",
                {
                    "streamServiceType": stream_service_type,
                    "streamServiceSettings": stream_service_settings,
                },
            )
        elif action == "get_record_directory":
            result = await obs_client.send_request("GetRecordDirectory")
        elif action == "set_record_directory":
            if not record_directory:
                raise ValueError("record_directory is required")
            result = await obs_client.send_request(
                "SetRecordDirectory", {"recordDirectory": record_directory}
            )
        else:
            raise ValueError(f"Unknown config action: {action}")

        return json.dumps(
            result or {"status": f"Successfully executed config action '{action}'"}, indent=2
        )
    except Exception as e:
        return f"Error executing config action '{action}': {e}"


@mcp.tool()
async def obs_manage_ui(
    action: str,
    studio_mode_enabled: Optional[bool] = None,
    input_name: Optional[str] = None,
    input_uuid: Optional[str] = None,
    video_mix_type: Optional[str] = None,
    monitor_index: Optional[int] = None,
    projector_geometry: Optional[str] = None,
    source_name: Optional[str] = None,
    source_uuid: Optional[str] = None,
) -> str:
    """Consolidated tool for managing OBS Studio UI: Studio Mode, dialogs, projectors, and monitor lists.
    Actions: get_studio_mode | get_studio_mode_enabled | set_studio_mode | set_studio_mode_enabled | open_input_properties | open_input_filters | open_input_interact | list_monitors | open_video_projector | open_source_projector
    """
    try:
        result = None
        if action in ("get_studio_mode", "get_studio_mode_enabled"):
            result = await obs_client.send_request("GetStudioModeEnabled")
        elif action in ("set_studio_mode", "set_studio_mode_enabled"):
            if studio_mode_enabled is None:
                raise ValueError("studio_mode_enabled is required")
            result = await obs_client.send_request(
                "SetStudioModeEnabled", {"studioModeEnabled": studio_mode_enabled}
            )
        elif action == "open_input_properties":
            result = await obs_client.send_request(
                "OpenInputPropertiesDialog",
                {"inputName": input_name, "inputUuid": input_uuid},
            )
        elif action == "open_input_filters":
            result = await obs_client.send_request(
                "OpenInputFiltersDialog",
                {"inputName": input_name, "inputUuid": input_uuid},
            )
        elif action == "open_input_interact":
            result = await obs_client.send_request(
                "OpenInputInteractDialog",
                {"inputName": input_name, "inputUuid": input_uuid},
            )
        elif action == "list_monitors":
            result = await obs_client.send_request("GetMonitorList")
        elif action == "open_video_projector":
            if not video_mix_type:
                raise ValueError("video_mix_type is required")
            result = await obs_client.send_request(
                "OpenVideoMixProjector",
                {
                    "videoMixType": video_mix_type,
                    "monitorIndex": monitor_index,
                    "projectorGeometry": projector_geometry,
                },
            )
        elif action == "open_source_projector":
            result = await obs_client.send_request(
                "OpenSourceProjector",
                {
                    "sourceName": source_name,
                    "sourceUuid": source_uuid,
                    "monitorIndex": monitor_index,
                    "projectorGeometry": projector_geometry,
                },
            )
        else:
            raise ValueError(f"Unknown UI action: {action}")

        return json.dumps(
            result or {"status": f"Successfully executed UI action '{action}'"}, indent=2
        )
    except Exception as e:
        return f"Error executing UI action '{action}': {e}"


@mcp.tool()
async def obs_manage_general(
    action: str,
    hotkey_name: Optional[str] = None,
    context_name: Optional[str] = None,
    key_id: Optional[str] = None,
    key_modifiers: Optional[Dict[str, bool]] = None,
    event_data: Optional[Dict[str, Any]] = None,
    vendor_name: Optional[str] = None,
    request_type: Optional[str] = None,
    request_data: Optional[Dict[str, Any]] = None,
    sleep_millis: Optional[int] = None,
    sleep_frames: Optional[int] = None,
    requests: Optional[List[Dict[str, Any]]] = None,
    halt_on_failure: bool = False,
    execution_type: Union[int, str] = 0,
    limit: int = 20,
    event_type: Optional[str] = None,
    confirm: bool = False,
) -> str:
    """Consolidated tool for server status, version, session stats, hotkeys, custom events, batch requests, and recent event ring buffer.
    Actions: status | version | stats | test_connection | list_hotkeys | trigger_hotkey | trigger_hotkey_by_key_sequence | broadcast_custom_event | call_vendor_request | sleep | execute_batch | get_recent_events
    """
    try:
        result = None
        if action == "status":
            result = {
                "obsConnected": obs_client.is_connected(),
                "serverVersion": SERVER_VERSION,
                "status": obs_client.get_connection_status(),
            }
        elif action == "version":
            result = await obs_client.send_request("GetVersion")
        elif action == "stats":
            result = await obs_client.send_request("GetStats")
        elif action == "test_connection":
            result = {
                "connected": obs_client.is_connected(),
                "status": "Connection test successful"
                if obs_client.is_connected()
                else "Disconnected",
            }
        elif action == "list_hotkeys":
            result = await obs_client.send_request("GetHotkeyList")
        elif action == "trigger_hotkey":
            if not hotkey_name:
                raise ValueError("hotkey_name is required")
            result = await obs_client.send_request(
                "TriggerHotkeyByName",
                {"hotkeyName": hotkey_name, "contextName": context_name},
            )
        elif action == "trigger_hotkey_by_key_sequence":
            result = await obs_client.send_request(
                "TriggerHotkeyByKeySequence",
                {"keyId": key_id, "keyModifiers": key_modifiers},
            )
        elif action == "broadcast_custom_event":
            result = await obs_client.send_request(
                "BroadcastCustomEvent", {"eventData": event_data or {}}
            )
        elif action == "call_vendor_request":
            if not vendor_name or not request_type:
                raise ValueError("vendor_name and request_type are required")
            result = await obs_client.send_request(
                "CallVendorRequest",
                {
                    "vendorName": vendor_name,
                    "requestType": request_type,
                    "requestData": request_data or {},
                },
            )
        elif action == "sleep":
            result = await obs_client.send_request(
                "Sleep", {"sleepMillis": sleep_millis, "sleepFrames": sleep_frames}
            )
        elif action == "execute_batch":
            if not requests:
                raise ValueError("requests list is required for execute_batch")
            result = await obs_client.send_request_batch(
                requests=requests,
                halt_on_failure=halt_on_failure,
                execution_type=execution_type,
                confirm=confirm,
            )
        elif action == "get_recent_events":
            events = obs_client.get_recent_events(limit=limit, event_type=event_type)
            result = {"total": len(events), "events": events}
        else:
            raise ValueError(f"Unknown general action: {action}")

        return json.dumps(
            result or {"status": f"Successfully executed general action '{action}'"}, indent=2
        )
    except Exception as e:
        return f"Error executing general action '{action}': {e}"
