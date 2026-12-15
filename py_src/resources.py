#!/usr/bin/env python3

import asyncio
import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from .server import mcp, obs_client

logger = logging.getLogger("obs_resources")


def _iso_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _val(res: Any) -> Any:
    return None if isinstance(res, Exception) else res


@mcp.resource("obs://state/summary", mime_type="application/json")
async def get_state_summary() -> str:
    """Consolidated real-time snapshot of OBS connection, active scenes, streaming/recording, outputs, and performance stats."""
    if not obs_client.is_connected():
        return json.dumps(
            {
                "connected": False,
                "timestamp": _iso_now(),
                "message": "OBS WebSocket client is disconnected. Please ensure OBS is running with WebSocket enabled on port 4455.",
            },
            indent=2,
        )

    (
        version_res,
        program_scene_res,
        preview_scene_res,
        stream_status_res,
        record_status_res,
        virtual_cam_res,
        replay_buffer_res,
        stats_res,
    ) = await asyncio.gather(
        obs_client.send_request("GetVersion"),
        obs_client.send_request("GetCurrentProgramScene"),
        obs_client.send_request("GetCurrentPreviewScene"),
        obs_client.send_request("GetStreamStatus"),
        obs_client.send_request("GetRecordStatus"),
        obs_client.send_request("GetVirtualCamStatus"),
        obs_client.send_request("GetReplayBufferStatus"),
        obs_client.send_request("GetStats"),
        return_exceptions=True,
    )

    version = _val(version_res)
    program_scene = _val(program_scene_res)
    preview_scene = _val(preview_scene_res)
    stream_status = _val(stream_status_res)
    record_status = _val(record_status_res)
    virtual_cam = _val(virtual_cam_res)
    replay_buffer = _val(replay_buffer_res)
    stats = _val(stats_res)

    summary = {
        "timestamp": _iso_now(),
        "connection": {
            "connected": True,
            "obsVersion": version.get("obsVersion") if version else None,
            "obsWebSocketVersion": version.get("obsWebSocketVersion") if version else None,
            "rpcVersion": version.get("rpcVersion") if version else None,
            "platform": version.get("platform") if version else None,
            "platformDescription": version.get("platformDescription") if version else None,
            "supportedImageFormats": version.get("supportedImageFormats") if version else None,
            "sceneCollectionChanging": obs_client.get_connection_status().get(
                "sceneCollectionChanging", False
            ),
        },
        "scenes": {
            "currentProgramScene": (
                program_scene.get("currentProgramSceneName") or program_scene.get("sceneName")
                if program_scene
                else None
            ),
            "currentProgramSceneUuid": (
                program_scene.get("currentProgramSceneUuid") or program_scene.get("sceneUuid")
                if program_scene
                else None
            ),
            "currentPreviewScene": (
                preview_scene.get("currentPreviewSceneName") or preview_scene.get("sceneName")
                if preview_scene
                else None
            ),
            "currentPreviewSceneUuid": (
                preview_scene.get("currentPreviewSceneUuid") or preview_scene.get("sceneUuid")
                if preview_scene
                else None
            ),
            "studioMode": preview_scene is not None,
        },
        "streaming": (
            {
                "outputActive": stream_status.get("outputActive"),
                "outputReconnecting": stream_status.get("outputReconnecting"),
                "outputTimecode": stream_status.get("outputTimecode"),
                "outputDuration": stream_status.get("outputDuration"),
                "outputCongestion": stream_status.get("outputCongestion"),
                "outputBytes": stream_status.get("outputBytes"),
                "outputSkippedFrames": stream_status.get("outputSkippedFrames"),
                "outputTotalFrames": stream_status.get("outputTotalFrames"),
            }
            if stream_status
            else None
        ),
        "recording": (
            {
                "outputActive": record_status.get("outputActive"),
                "outputPaused": record_status.get("outputPaused"),
                "outputTimecode": record_status.get("outputTimecode"),
                "outputDuration": record_status.get("outputDuration"),
                "outputBytes": record_status.get("outputBytes"),
            }
            if record_status
            else None
        ),
        "outputs": {
            "virtualCamActive": virtual_cam.get("outputActive") if virtual_cam else None,
            "replayBufferActive": replay_buffer.get("outputActive") if replay_buffer else None,
        },
        "stats": (
            {
                "cpuUsage": stats.get("cpuUsage"),
                "memoryUsage": stats.get("memoryUsage"),
                "availableDiskSpace": stats.get("availableDiskSpace"),
                "activeFps": stats.get("activeFps"),
                "averageFrameRenderTime": stats.get("averageFrameRenderTime"),
                "renderSkippedFrames": stats.get("renderSkippedFrames"),
                "renderTotalFrames": stats.get("renderTotalFrames"),
                "outputSkippedFrames": stats.get("outputSkippedFrames"),
                "outputTotalFrames": stats.get("outputTotalFrames"),
                "webSocketSessionIncomingMessages": stats.get(
                    "webSocketSessionIncomingMessages"
                ),
                "webSocketSessionOutgoingMessages": stats.get(
                    "webSocketSessionOutgoingMessages"
                ),
            }
            if stats
            else None
        ),
    }
    return json.dumps(summary, indent=2)


@mcp.resource("obs://scenes/current", mime_type="application/json")
async def get_scenes_current() -> str:
    """Consolidated snapshot of active program scene, preview scene, available scenes, and current scene items."""
    if not obs_client.is_connected():
        return json.dumps(
            {"connected": False, "message": "OBS WebSocket client is disconnected."},
            indent=2,
        )

    scene_list_res, program_scene_res, preview_scene_res = await asyncio.gather(
        obs_client.send_request("GetSceneList"),
        obs_client.send_request("GetCurrentProgramScene"),
        obs_client.send_request("GetCurrentPreviewScene"),
        return_exceptions=True,
    )

    scene_list = _val(scene_list_res)
    program_scene = _val(program_scene_res)
    preview_scene = _val(preview_scene_res)

    current_program_scene_name = (
        (program_scene.get("currentProgramSceneName") or program_scene.get("sceneName"))
        if program_scene
        else (scene_list.get("currentProgramSceneName") if scene_list else None)
    )

    scene_items: List[Dict[str, Any]] = []
    if current_program_scene_name:
        try:
            items_res = await obs_client.send_request(
                "GetSceneItemList", {"sceneName": current_program_scene_name}
            )
            scene_items = (items_res or {}).get("sceneItems", [])
        except Exception:
            scene_items = []

    payload = {
        "timestamp": _iso_now(),
        "currentProgramScene": current_program_scene_name,
        "currentProgramSceneUuid": (
            (program_scene.get("currentProgramSceneUuid") or program_scene.get("sceneUuid"))
            if program_scene
            else (scene_list.get("currentProgramSceneUuid") if scene_list else None)
        ),
        "currentPreviewScene": (
            (preview_scene.get("currentPreviewSceneName") or preview_scene.get("sceneName"))
            if preview_scene
            else None
        ),
        "currentPreviewSceneUuid": (
            (preview_scene.get("currentPreviewSceneUuid") or preview_scene.get("sceneUuid"))
            if preview_scene
            else None
        ),
        "studioModeEnabled": preview_scene is not None,
        "availableScenes": [s.get("sceneName") for s in (scene_list or {}).get("scenes", [])],
        "itemCount": len(scene_items),
        "items": [
            {
                "sceneItemId": item.get("sceneItemId"),
                "sourceName": item.get("sourceName"),
                "sourceType": item.get("sourceType"),
                "inputKind": item.get("inputKind"),
                "sceneItemEnabled": item.get("sceneItemEnabled"),
                "sceneItemLocked": item.get("sceneItemLocked"),
                "sceneItemIndex": item.get("sceneItemIndex"),
                "sceneItemBlendMode": item.get("sceneItemBlendMode"),
                "sceneItemTransform": item.get("sceneItemTransform"),
            }
            for item in scene_items
        ],
    }
    return json.dumps(payload, indent=2)


@mcp.resource("obs://audio/mixer", mime_type="application/json")
async def get_audio_mixer() -> str:
    """Consolidated audio mixer snapshot of inputs, volume levels, mute states, sync offsets, monitor types, and track routing."""
    if not obs_client.is_connected():
        return json.dumps(
            {"connected": False, "message": "OBS WebSocket client is disconnected."},
            indent=2,
        )

    input_list_res, special_inputs_res = await asyncio.gather(
        obs_client.send_request("GetInputList"),
        obs_client.send_request("GetSpecialInputs"),
        return_exceptions=True,
    )

    input_list_val = _val(input_list_res)
    inputs = (input_list_val or {}).get("inputs", []) if isinstance(input_list_val, dict) else []
    special_inputs = _val(special_inputs_res) or {}

    async def fetch_input_audio(inp: Dict[str, Any]) -> Dict[str, Any]:
        input_name = inp.get("inputName")
        mute_r, vol_r, bal_r, sync_r, mon_r, tracks_r = await asyncio.gather(
            obs_client.send_request("GetInputMute", {"inputName": input_name}),
            obs_client.send_request("GetInputVolume", {"inputName": input_name}),
            obs_client.send_request("GetInputAudioBalance", {"inputName": input_name}),
            obs_client.send_request("GetInputAudioSyncOffset", {"inputName": input_name}),
            obs_client.send_request("GetInputAudioMonitorType", {"inputName": input_name}),
            obs_client.send_request("GetInputAudioTracks", {"inputName": input_name}),
            return_exceptions=True,
        )
        mute_v = _val(mute_r)
        vol_v = _val(vol_r)
        bal_v = _val(bal_r)
        sync_v = _val(sync_r)
        mon_v = _val(mon_r)
        tracks_v = _val(tracks_r)

        return {
            "inputName": input_name,
            "inputKind": inp.get("inputKind"),
            "unversionedInputKind": inp.get("unversionedInputKind"),
            "muted": mute_v.get("inputMuted") if isinstance(mute_v, dict) else None,
            "volumeDb": vol_v.get("inputVolumeDb") if isinstance(vol_v, dict) else None,
            "volumeMul": vol_v.get("inputVolumeMul") if isinstance(vol_v, dict) else None,
            "balance": bal_v.get("inputAudioBalance") if isinstance(bal_v, dict) else None,
            "syncOffsetMs": (
                sync_v.get("inputAudioSyncOffset") if isinstance(sync_v, dict) else None
            ),
            "monitorType": mon_v.get("monitorType") if isinstance(mon_v, dict) else None,
            "audioTracks": (
                tracks_v.get("inputAudioTracks") if isinstance(tracks_v, dict) else None
            ),
        }

    input_audios = await asyncio.gather(*(fetch_input_audio(inp) for inp in inputs))

    payload = {
        "timestamp": _iso_now(),
        "trackCount": 6,
        "specialInputs": special_inputs,
        "totalInputs": len(input_audios),
        "inputs": list(input_audios),
    }
    return json.dumps(payload, indent=2)


@mcp.resource("obs://events/recent", mime_type="application/json")
async def get_events_recent() -> str:
    """Recent OBS WebSocket events captured in real-time (last 100 events circular ring buffer)."""
    events = obs_client.get_recent_events(limit=100)
    status = obs_client.get_connection_status()
    payload = {
        "timestamp": _iso_now(),
        "capacity": obs_client.get_event_buffer().get_capacity(),
        "sceneCollectionChanging": status.get("sceneCollectionChanging", False),
        "totalCaptured": len(events),
        "events": events,
    }
    return json.dumps(payload, indent=2)
