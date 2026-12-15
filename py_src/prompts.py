#!/usr/bin/env python3
"""Structured MCP Prompts matching src/prompts.ts."""

from typing import Optional
from .server import mcp


@mcp.prompt(
    name="go-live-checklist",
    title="Go-Live Checklist",
    description="Pre-stream checklist and automated sanity checks before going live",
)
async def go_live_checklist(
    targetScene: Optional[str] = None, eventName: Optional[str] = None
) -> str:
    """Pre-stream verification checklist to validate OBS readiness before broadcasting."""
    target = targetScene or "Starting Soon"
    event = eventName or "Live Stream"
    return (
        f'You are the OBS Broadcast Director. Please execute the pre-stream "Go-Live Checklist" '
        f'for broadcast "{event}" (Target Starting Scene: "{target}"):\n\n'
        "1. **Connection & Health Check**: Read resource `obs://state/summary` to ensure OBS is connected, "
        "verify current FPS (aim for stable 60/30), check CPU usage, and confirm 0 dropped frames.\n"
        "2. **Scene Setup**: Read resource `obs://scenes/current` to verify the program scene is properly staged. "
        f'If not set to "{target}", offer to switch or preview it.\n'
        "3. **Audio Mixer Verification**: Read resource `obs://audio/mixer` to confirm:\n"
        "   - Primary microphone is UNMUTED and volume is calibrated between -12dB and -6dB.\n"
        "   - Desktop/music audio is balanced between -24dB and -18dB.\n"
        "   - Streaming audio track (Track 1) is assigned to the necessary inputs.\n"
        "4. **Output Confirmation**: Check that recording/streaming output settings are clean.\n"
        "5. **Final Sanity Confirmation**: Provide a structured summary table of the checks and explicitly ask "
        "the broadcaster for confirmation before triggering the stream via tool `obs_manage_streaming` "
        '(action: "start") or `obs-start-stream`.'
    )


@mcp.prompt(
    name="recording-setup",
    title="Recording Setup",
    description="Structured setup and validation workflow for local video recording",
)
async def recording_setup(
    intendedScene: Optional[str] = None, sessionTitle: Optional[str] = None
) -> str:
    """Local recording setup, multi-track audio validation, and video resolution checks."""
    scene = intendedScene or "Current Scene"
    title = sessionTitle or "Local Recording"
    return (
        f'You are the OBS Recording Engineer. Please perform the "Recording Setup & Validation" '
        f'for session "{title}" (Intended Scene: "{scene}"):\n\n'
        "1. **Storage & Settings**: Check the configured recording output directory using `get_record_directory` "
        "(or `obs_manage_config`) and verify canvas/output video resolutions using `get_video_settings` "
        "(OBS Studio supports 32-16384px dimensions; dimensions must be updated in pairs).\n"
        "2. **Audio Track Isolation**: Read `obs://audio/mixer` to verify multi-track audio routing across "
        "OBS's 6 audio mixes (tracks 1-6):\n"
        "   - Ensure Microphone is routed to Track 1 (or dedicated track) for voice isolation.\n"
        "   - Ensure Game/Desktop sound is routed to Track 2 (or dedicated track) to facilitate clean post-production editing.\n"
        "3. **Visual Staging**: Read `obs://scenes/current` to check scene items, camera overlays, and ensure "
        "no unintended sources are disabled or hidden.\n"
        "4. **Recording State**: Confirm recording is currently idle using `obs://state/summary` and verify available disk space.\n"
        "5. **Readiness Summary**: Output a concise preparation summary and offer to start the recording or insert "
        "opening chapter markers (note: chapter markers via `create_record_chapter` require Hybrid MP4 or Hybrid MOV container format)."
    )


@mcp.prompt(
    name="emergency-brb",
    title="Emergency BRB",
    description="Immediate emergency protocol: mute mic, switch to BRB scene, and protect recording",
)
async def emergency_brb(
    brbScene: Optional[str] = None, muteAllAudio: Optional[str] = None
) -> str:
    """Immediate emergency privacy protocol: mute microphone inputs and switch to BRB scene."""
    should_mute = muteAllAudio != "false"
    scene = brbScene or "BRB"
    mute_step = (
        "Mute all microphone, auxiliary, and headset inputs using tool `set_input_mute` or `obs_manage_inputs` to ensure broadcaster privacy."
        if should_mute
        else "Keep audio as-is."
    )
    return (
        "EMERGENCY BROADCAST FAILSAFE TRIGGERED! Execute the following privacy and safeguard actions immediately:\n\n"
        f"1. **Mute Audio Immediately**: {mute_step}\n"
        f'2. **Switch to Safe Scene**: Switch the current program scene immediately to "{scene}" '
        '(or "Be Right Back" / "Intermission") using tool `set_current_program_scene` or `obs_manage_scenes`.\n'
        "3. **Recording Protection**: Read `obs://state/summary` to see if recording is active. "
        'If recording is active, pause recording or insert a chapter marker "BRB Break" using `create_record_chapter`.\n'
        "4. **Privacy Status Confirmation**: Report to the user with a confirmation that privacy lockdown is active, "
        "listing which audio sources were muted and which scene is currently live on stream."
    )


@mcp.prompt(
    name="audio-check",
    title="Audio Check",
    description="Comprehensive audio diagnostic and calibration audit across all inputs",
)
async def audio_check(targetInput: Optional[str] = None) -> str:
    """Complete audio diagnostic and calibration audit across all OBS audio sources."""
    scope = (
        f'specifically for input "{targetInput}"'
        if targetInput
        else "across all active OBS audio sources"
    )
    return (
        f'You are the OBS Audio Engineer. Run a comprehensive "Audio Check" audit {scope}:\n\n'
        "1. **Mixer Snapshot**: Read the consolidated audio resource `obs://audio/mixer`.\n"
        "2. **Mute & Signal Audit**: Check for unintended mute states (e.g. mic muted or desktop muted).\n"
        "3. **Level Calibration**: Compare current volume dB settings against broadcast standards:\n"
        "   - Voice / Host Dialogue: Peak target between -12dB and -6dB (comfortably in yellow zone).\n"
        "   - Game / Desktop Audio: Peak target between -24dB and -18dB (ambient, below dialogue).\n"
        "   - Alerts & Media: Target around -15dB.\n"
        "4. **Sync & Latency Review**: Check sync offsets (valid range: -950ms to 20000ms on capture cards and webcams) "
        "to verify lip-sync timing.\n"
        "5. **Routing & Monitor**: Check audio monitoring types (None, Monitor Only, Monitor & Output) to prevent echoes "
        "or missing stream audio.\n"
        "6. **Diagnostic Report**: Present a clear Markdown audit table summarizing Input Name, Muted State, Volume (dB), "
        "Monitor Type, and Actionable Recommendations. Offer to adjust any miscalibrated inputs immediately."
    )
