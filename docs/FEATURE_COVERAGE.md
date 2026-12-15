# OBS-MCP Feature Coverage & OBS Studio 33 Source Audit

**Codebases Audited**
- `obs-mcp` **v1.3.0** (`src/`, `tests/`, `docs/protocol.json`)
- `obs-studio` **33.0.1-79-g95befa2a6** (`libobs/`, `frontend/`, `plugins/`)

---

## 1. Executive Summary

| Layer / Scope | Implemented / Added | Missing / Remaining | Notes |
| :--- | :---: | :---: | :--- |
| **Granular MCP Tools (`src/tools/*.ts`)** | **158** tools across **13** modules | **0** protocol requests missing | Covers **146 / 146 (100%)** of `docs/protocol.json` requests + **12** wrapper/split tools |
| **Upstream Fork Expansion** | **+31** granular tools above 127 baseline | — | Expanded from `127` tools (`LICENSE` / commit `ec57ce6`) to **158** granular + **12** compound |
| **Compound MCP Tools (`src/tools/compound.ts`)** | **12** tools (**151** actions) | **4** protocol requests missing | Covers **142 / 146 (97.3%)** requests; **4 Media Inputs** requests are missing from compound mode |
| **Protocol Events (`docs/protocol.json`)** | **53 / 57** subscribed via `EventSubscription.All` (`2047`) | **4** high-volume subscription flags missing in `EventSubscription` enum | Client receives all non-high-volume events into `EventRingBuffer(100)`; misses `(1<<16)..(1<<19)` constants |
| **MCP Resources & Prompts** | **4** resources, **4** prompts | 0 protocol gaps | Single-call snapshots & operational workflows |
| **Architecture & Safety Middleware** | **7** major systems added | — | Filtering, Read-Only, Destructive+`ToggleStream` confirmation, Batch (`OpCode 8/9`), `SessionInvalidated` (`4011`), `Reidentify` (`OpCode 3`), Multimodal `ImageContent` |
| **OBS Studio 33 C/Frontend Features** | Core single-canvas scene/input/output/filter/transition/UI control | **12** major OBS 33 subsystems unexposed | Primarily gated by `obs-websocket` v5 itself; requires companion OBS plugin (`CallVendorRequest`) or upstream `obs-websocket` changes |

---

## 2. Features Added in `obs-mcp` (v1.0 → v1.3.0)

### A. Protocol Expansion (146 / 146 Official OBS WebSocket v5 Requests)

All **13** OBS WebSocket v5 request categories in `docs/protocol.json` are implemented with **0 missing requests** in granular mode:

| Category | Protocol Requests | Granular File & Count | Compound Tool & Action Count | Gap in Compound Mode |
| :--- | :---: | :--- | :--- | :---: |
| `config` | 17 | `config.ts` (**17**) | `obs_manage_config` (**17**) | 0 |
| `filters` | 10 | `filters.ts` (**10**) | `obs_manage_filters` (**10**) | 0 |
| `general` | 8 | `general.ts` (**12**) | `obs_manage_general` (**12**) | 0 |
| `inputs` | 28 | `inputs.ts` (**28**) | `obs_manage_inputs` (**28**) | 0 |
| `media inputs` | 4 | `media-inputs.ts` (**4**) | *(None)* (**0**) | **4 missing** (`GetMediaInputStatus`, `SetMediaInputCursor`, `OffsetMediaInputCursor`, `TriggerMediaInputAction`) |
| `outputs` | 17 | `outputs.ts` (**17**) | `obs_manage_outputs` (**17**) | 0 |
| `record` | 9 | `record.ts` (**9**) | `obs_manage_recording` (**9**) | 0 |
| `scene items` | 17 | `scene-items.ts` (**19**) | `obs_manage_scene_items` (**19**) | 0 |
| `scenes` | 11 | `scenes.ts` (**12**) | `obs_manage_scenes` (**12**) | 0 |
| `sources` | 3 | `sources.ts` (**5**) | `obs_manage_sources` (**5**) | 0 |
| `stream` | 5 | `streaming.ts` (**5**) | `obs_manage_streaming` (**5**) | 0 |
| `transitions` | 9 | `transitions.ts` (**12**) | `obs_manage_transitions` (**9**) | **3 granular convenience tools merged** (`obs-get-transition-duration/kind/settings` all map to `GetCurrentSceneTransition` in `get_current`) |
| `ui` | 8 | `ui.ts` (**8**) | `obs_manage_ui` (**8**) | 0 |
| **Total** | **146** | **158 tools** | **12 tools (151 actions)** | **4 official requests missing in compound mode** |

### B. Value-Add MCP Systems Added Beyond Raw `obs-websocket` Wrappers

1. **Dynamic Context Filtering (`src/filter.ts`)**: `--categories`, `--modules`, `-c`, `--compound`, `--mode <compound|granular|both>`, `OBS_MCP_MODULES`, `OBS_MCP_CATEGORIES`, `OBS_MCP_MODE`.
2. **Compound Tools Consolidation (`src/tools/compound.ts`)**: Reduces default 158 tools down to 12 `obs_manage_*` tools.
3. **Production Safety Guardrails (`src/safety.ts`)**:
   - `OBS_READ_ONLY=true` / `--read-only`: Blocks state-mutating requests (allows `Get*` + `Sleep`).
   - `OBS_PROTECT_DESTRUCTIVE=true` / `--protect-destructive`: Requires explicit `confirm: true` for `StartStream`, `StopStream`, `ToggleStream`, `RemoveScene`, `RemoveInput`, `RemoveProfile`, and `SetCurrentSceneCollection` (`--allow-live-stream` / `OBS_ALLOW_LIVE_STREAM=true` bypasses stream-only confirmation).
   - Pre-validates every subrequest inside `RequestBatch` before network dispatch.
4. **Atomic Batch Execution (`src/client.ts`, `obs-execute-batch`)**: `OpCode 8/9` (`RequestBatch` / `RequestBatchResponse`) supporting `SerialRealtime`, `SerialFrame`, and `Parallel` execution modes plus `haltOnFailure`.
5. **Real-Time Event Ring Buffer (`EventRingBuffer`, capacity 100)**: Stores live `OpCode 5` events with timestamps, exposed via `obs-get-recent-events` and `obs://events/recent`.
6. **Multimodal Vision Screenshots (`src/screenshot-util.ts`)**: Returns `[TextContent, ImageContent]`, strips Data URI prefixes, defaults to `960px` width / quality `80`, and falls back to active Program scene.
7. **Consolidated Read-Only Resources (`src/resources.ts`)**:
   - `obs://state/summary` (version, scene staging, streaming/recording metrics including `availableDiskSpace`, congestion, frames, CPU/FPS)
   - `obs://scenes/current` (Program & Preview scenes + UUIDs + scene item hierarchy & transform bounds)
   - `obs://audio/mixer` (inputs + UUIDs, volume dB/multiplier, mute, sync offset, monitor type, 6-track routing)
   - `obs://events/recent` (last 100 events)
8. **Workflow MCP Prompts (`src/prompts.ts`)**: `go-live-checklist`, `recording-setup`, `emergency-brb`, `audio-check`.
9. **OBS Studio 33 Alignment & Lifecycle Hardening**:
   - Video canvas/output limits updated to `32–16384` px (`OBSBasicSettings.cpp`) in `obs-set-video-settings`.
   - Extended `obs_transform_info` (`alignment`, `boundsType`, `boundsAlignment`, `boundsWidth`, `boundsHeight`, `cropToBounds`) in `scene-items.ts` & `compound.ts`.
   - 6-track audio mixer bounds (`MAX_AUDIO_MIXES = 6`) and `-950..20000` ms sync offset bounds (`OBSAdvAudioCtrl.cpp`), plus Hybrid MP4/MOV chapter notes (`AdvancedOutput.cpp` / `SimpleOutput.cpp`).
   - Added `WebSocketCloseCode.SessionInvalidated` (`4011`) handling, dynamic `reidentify(eventSubscriptions)` (`OpCode 3`), `CurrentSceneCollectionChanging`/`Changed` tracking, `NotReady` (`207`) diagnostics, and `stderr`-only logging (`src/index.ts`).

---

## 3. Remaining Gaps Inside `obs-mcp` (Directly Fixable in TypeScript)

| Gap | Exact Missing Pieces | Impact | Fix Location |
| :--- | :--- | :--- | :--- |
| **Compound mode missing Media Inputs** | `GetMediaInputStatus`, `SetMediaInputCursor`, `OffsetMediaInputCursor`, `TriggerMediaInputAction` | Users running `--compound` alone cannot play/pause/restart/seek media sources | Add `media_*` actions to `obs_manage_inputs` (or restore `obs_manage_media`) in `src/tools/compound.ts` |
| **High-volume `EventSubscription` flags missing** | `InputVolumeMeters` (`1 << 16`), `InputActiveStateChanged` (`1 << 17`), `InputShowStateChanged` (`1 << 18`), `SceneItemTransformChanged` (`1 << 19`) | Cannot subscribe cleanly by enum name via `reidentify()` or build live audio meter monitors | Add enum members to `EventSubscription` in `src/client.ts` |
| **Non-standard legacy wrapper tools** | `obs-get-source-private-settings`, `obs-set-source-private-settings`, `obs-get-scene-item-private-settings`, `obs-set-scene-item-private-settings` | Kept for backwards compatibility, but these 4 request types are not in `docs/protocol.json` and fail against vanilla `obs-websocket` v5 unless a plugin handles them | Document or remove in a breaking release |
| **Compound transition read-granularity** | Separate `get_kind` / `get_duration` / `get_settings` enum actions on `obs_manage_transitions` | Already returned together inside `get_current`, so functionality exists (`transitions.ts` exposes all 3 individually) | Optional |

---

## 4. Remaining Gaps vs `obs-studio` 33 Source Code (`obs-studio/`)

Reading `obs-studio` (`33.0.1-79-g95befa2a6`) across `libobs/`, `frontend/`, and `plugins/` identifies **12 OBS Studio subsystems** not yet controllable from `obs-mcp`. Most are **not exposed by `obs-websocket` v5** either and would require an OBS companion C++/Lua/Python plugin responding to `CallVendorRequest` or upstream `obs-websocket` additions.

| OBS Studio Subsystem | Exact Source References in `obs-studio/` | What OBS Can Do That `obs-mcp` Cannot Yet Do | Requires OBS Plugin (`CallVendorRequest`) or Pure `obs-mcp`? |
| :--- | :--- | :--- | :--- |
| **1. Multi-Canvas Management (OBS 33)** | `libobs/obs.h` (`obs_canvas_create`, `obs_enum_canvases`, `obs_canvas_scene_create`, `obs_canvas_move_scene`, `obs_canvas_reset_video`, `obs_source_get_canvas`), `frontend/api/obs-frontend-api.h` (`obs_frontend_get_canvases`, `obs_frontend_add_canvas`, `obs_frontend_remove_canvas`, `OBS_FRONTEND_EVENT_CANVAS_ADDED/REMOVED`), `frontend/utility/OBSCanvas.*` | Create/remove/list extra canvases (vertical/portrait + horizontal simultaneously), configure per-canvas video/FPS, move scenes between canvases | Companion plugin / upstream `obs-websocket` |
| **2. Scene Item Show/Hide Transitions, Scale Filters, Blending Method & Group Ops** | `libobs/obs-scene.h` (`show_transition`, `hide_transition`, durations), `libobs/obs.h` (`obs_sceneitem_set_scale_filter`, `obs_sceneitem_set_blending_method`, `obs_sceneitem_set_crop`, `obs_sceneitem_group_ungroup`, `obs_sceneitem_group_add_item`, `obs_sceneitem_group_remove_item`) | Set per-source show/hide transitions & durations, scale filter (`Area`, `Bicubic`, `Lanczos`, `Point`), sRGB/linear blending method, group/ungroup existing items | Companion plugin / upstream `obs-websocket` |
| **3. Video/Audio Encoders & ROI Maps** | `libobs/obs.h` (`obs_enum_encoders`, `obs_video_encoder_create`, `obs_audio_encoder_create`, `obs_encoder_add_roi`, `obs_encoder_clear_roi`, `obs_output_set_video_encoder2`, `obs_output_set_mixers`) | Enumerate active encoders, inspect/switch live encoder properties, manage ROI encoding regions, inspect bitrate/FPS/codec assignments beyond INI profile text | Companion plugin / upstream `obs-websocket` |
| **4. Enhanced Broadcasting / Multitrack Video / WHIP** | `frontend/utility/MultitrackVideoOutput.*`, `WHIPSimulcastEncoders.hpp`, `plugins/obs-webrtc/` (`whip-output.*`, `whip-service.*`) | Start/manage Twitch Enhanced Broadcasting multitrack simulcast encoding, WebRTC WHIP simulcast ladders, auto-quality ingest negotiation | Companion plugin / upstream `obs-websocket` |
| **5. Programmatic Source Input Injection** | `libobs/obs-interaction.h`, `libobs/obs.h` (`obs_source_send_mouse_click`, `obs_source_send_mouse_move`, `obs_source_send_mouse_wheel`, `obs_source_send_focus`, `obs_source_send_key_click`) | Click, scroll, focus, and send keystrokes to Browser Sources or interactive inputs programmatically (`obs-mcp` can only open the GUI dialog via `OpenInputInteractDialog`) | Companion plugin / upstream `obs-websocket` |
| **6. Live Audio Peak Meters & Monitoring Devices** | `libobs/obs-audio-controls.h` (`obs_volmeter_t`, `SAMPLE_PEAK_METER`, `TRUE_PEAK_METER`, `obs_fader_t`), `libobs/obs.h` (`obs_enum_audio_monitoring_devices`, `obs_set_audio_monitoring_device`) | Inspect live audio dB peaks/clipping in real time (high-volume `InputVolumeMeters` event) and switch global audio monitoring hardware device | **Partial in `obs-mcp`** (`InputVolumeMeters` subscription + snapshot resource); device switching needs companion plugin |
| **7. Recording Remuxing (MKV/Hybrid → MP4)** | `libobs/media-io/media-remux.h`, `frontend/utility/RemuxWorker.*`, `RemuxQueueModel.*` | Queue and run batch remux jobs on recorded media files | Companion plugin / Node `ffmpeg` tool |
| **8. Missing Media Files Detection & Relinking** | `libobs/obs-missing-files.h`, `frontend/utility/MissingFilesModel.*`, `obs_source_get_missing_files`, `obs_source_replace_missing_file` | Audit broken file paths across all scenes/inputs/scripts and relink them cleanly | Companion plugin / upstream `obs-websocket` |
| **9. Undo / Redo Stack, Copy/Paste & Preview Controls** | `frontend/utility/undo_stack.*`, `frontend/api/obs-frontend-api.h` (`obs_frontend_add_undo_redo_action`, `copy_sceneitem`, `paste_sceneitem`, `set_preview_enabled`, `duplicate_profile`, `reset_video`, `get_last_recording/replay/screenshot`, `open_sceneitem_edit_transform`, `is_theme_dark`, `is_safe_mode_enabled`), `QuickTransition.*` | Undo/redo UI edits, copy/paste scene items across scenes, toggle preview rendering on/off, duplicate profiles, delete/rename scene collections, trigger quick transitions, check last output paths without saving state manually | Companion plugin / upstream `obs-websocket` |
| **10. Built-In Frontend Tools (`frontend-tools`)** | `plugins/frontend-tools/` (`auto-scene-switcher*.cpp`, `output-timer.cpp`, `captions*.cpp`, `scripts.cpp`) | Configure Auto Scene Switcher window/title rules, Output Timer auto-stop countdowns, Speech-to-Text Captions settings, and loaded Lua/Python scripts | Companion plugin / `CallVendorRequest` |
| **11. Plugin & Browser / VST Extensions** | `frontend/plugin-manager/` (`PluginManager.*`), `frontend/docks/` (`BrowserDock.*`, `YouTube*Dock.*`), `frontend/utility/ExtraBrowsersModel.*`, `plugins/obs-vst/`, `plugins/obs-vst3/`, `plugins/obs-browser` | List installed/loaded OBS plugins, manage custom Browser Docks, load/edit VST2/VST3 plugin UIs & presets, execute JS/cache refresh on Browser sources (`obs-mcp` only edits source settings JSON / `PressInputPropertiesButton`) | Companion plugin / `CallVendorRequest` |
| **12. Setup Wizards, Scene Importers & Deinterlace/Color Calibration** | `frontend/wizards/AutoConfig.*`, `frontend/importers/` (`sl.cpp`, `studio.cpp`, `classic.cpp`, `xsplit.cpp`) | Run bandwidth/hardware Auto-Configuration tests, import Streamlabs/XSplit/OBS Classic collections, or inspect safe mode & crash logs | Companion plugin / external CLI helpers |

### Architecture Layer Coverage vs `obs-mermaid.txt`

| Mermaid Subgraph | Nodes Mapped in `obs-mermaid.txt` | Coverage in `obs-mcp` | Gap Detail |
| :--- | :--- | :---: | :--- |
| **Qt Frontend** | `OBSApp.cpp`, `OBSBasic.hpp`, `SceneCollection.cpp`, `OBSBasicPreview.cpp`, `OBSQTDisplay.hpp`, `ThumbnailManager.cpp`, `BasicOutputHandler.cpp`, `PluginManager.cpp`, `PluginManagerWindow.cpp` | **Partial** | `SceneCollection` & `BasicOutputHandler` are covered via scene/profile/stream/record/output tools; `ThumbnailManager`, `OBSQTDisplay`/`OBSBasicPreview` toggle, and `PluginManager` have no `obs-websocket` API |
| **LibOBS Core** | `obs.h`, `obs-internal.h`, `effect-parser.c`, `video-io.h`, `obs-service.c` | **Partial** | `obs.h` core scenes/sources/filters/transitions, `video-io` settings/stats, and `obs-service` settings are covered; custom `.effect` shaders (`effect-parser.c`) and encoders (`obs-internal.h`) are unexposed |
| **Graphics Backends** | `MetalDevice.swift` (Metal), `d3d11-subsystem.cpp` (D3D11), `gl-shaderparser.c` (OpenGL) | **None** | Active GPU backend, adapter telemetry, and shader compilation status are not exposed by `obs-websocket` v5 (`GetStats` exposes timing/FPS only) |
| **Plugins & Integrations** | `game-capture.c`, `texture-amf.cpp`, `rtmp-services-main.c`, `service-ingest.c`, `aja-card-manager.cpp` | **Partial** | `game-capture` & AMF inputs are configured via generic `Get/SetInputSettings`; RTMP ingest server directory (`service-ingest.c`) and `aja-card-manager` are not exposed |

---

## 5. Recommended Next Priorities

1. **Quick Win in `obs-mcp` (Pure TypeScript, No OBS Plugin Needed)**:
   - Add the **4 Media Input actions** (`media_status`, `media_set_cursor`, `media_offset_cursor`, `media_action`) to `obs_manage_inputs` in `src/tools/compound.ts` so compound mode also reaches **146 / 146 (100%)** of `protocol.json`.
   - Add high-volume subscription flags (`InputVolumeMeters`, `InputActiveStateChanged`, `InputShowStateChanged`, `SceneItemTransformChanged`) to `EventSubscription` in `src/client.ts`, enabling a live `obs://audio/meters` snapshot or clipping-detection tool.
2. **OBS Studio 33 Companion Plugin (Unlocks Everything Else)**:
   - A small native OBS C++ plugin registering an `obs_websocket_vendor` (`CallVendorRequest`) can expose Multi-Canvas (`obs_frontend_get_canvases` / `add_canvas`), Programmatic Mouse/Key Input (`obs_source_send_*`), Show/Hide Transitions, Scale Filters, Missing Files, Remuxing, Undo/Redo, and Audio Monitoring Device switching—with zero changes to upstream OBS Studio.
