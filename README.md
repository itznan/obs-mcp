# OBS Studio MCP Server (`obs-mcp`)

A pure **Node.js / TypeScript** **OBS Studio MCP server** (**Model Context Protocol**) for **AI agents**, **AI automation**, **live streaming**, and **screen recording** workflows. `obs-mcp` exposes **100% of the OBS WebSocket v5 specification (146 requests)** with **MCP tools**, read-only **MCP resources**, workflow **prompts**, native **vision screenshots**, **atomic batch macros**, real-time **event buffering**, and production **safety guardrails** for **Claude Desktop**, **Cursor**, **VS Code**, and custom MCP clients.

---

## Key Features

- **100% OBS WebSocket v5 Protocol Coverage (146/146 Requests)**: Full coverage across general, scenes, sources, scene items, streaming, recording, outputs, transitions, filters, audio inputs, media inputs, config, and UI controls—updated for **OBS Studio 33**.
- **Pure Node.js / TypeScript Server (`build/index.js`)**: Zero Python runtime required; compiles cleanly to Node16 ESM (`npm run build`) and runs directly via `npx` or `node build/index.js`.
- **Context-Optimized Compound & Modular Tools**: Choose **granular mode** (`--categories` / `OBS_MCP_MODULES` to load specific categories up to **158 tools**) or **compound mode** (`--compound` / `OBS_MCP_MODE=compound` to consolidate actions into **12** unified `obs_manage_*` MCP tools).
- **Native Multimodal Vision Inspection**: Screenshot tools strip Data URI prefixes and return native MCP `[TextContent, ImageContent]` blocks (`960px` default width) so vision models can verify live layouts, framing, and black-screen issues.
- **Atomic Batch Macros (`OpCode 8/9 RequestBatch`)**: Run multi-step scene switches, audio fades, `Sleep` waits, and recording triggers in one round-trip with `SerialRealtime`, `SerialFrame`, or `Parallel` execution and `haltOnFailure`.
- **Real-Time Event Ring Buffer**: Subscribes cleanly to all OBS WebSocket events (`EventSubscription.ALL`) and stores the latest **100 events** in memory (`obs-get-recent-events` / `obs://events/recent`), with dynamic `Reidentify` (`OpCode 3`) support.
- **Production Safety Guardrails**: Prevent accidental scene/input deletion or unconfirmed live broadcasts with `OBS_READ_ONLY=true` and `OBS_PROTECT_DESTRUCTIVE=true` (covering `StartStream`, `StopStream`, `ToggleStream`, and destructive removals).
- **OBS Studio 33 & Session Lifecycle Reliability**: Supports `32–16384` px video canvas/output bounds, full `obs_transform_info` (`alignment`, `boundsType`, `boundsAlignment`, `boundsWidth`, `boundsHeight`, `cropToBounds`), 6-track audio mixing (`MAX_AUDIO_MIXES`), `-950..20000` ms audio sync offsets, Hybrid MP4/MOV chapters, `SessionInvalidated` (`4011`) handling, and `CurrentSceneCollectionChanging`/`Changed` tracking.

---

## Project Structure

```text
obs-mcp/
├── src/                # TypeScript server, WebSocket v5 client, safety, resources & prompts
│   └── tools/          # 13 granular OBS tool categories + compound.ts (170 tools total)
├── tests/              # Vitest unit & protocol parity suites
├── scripts/            # Node.js maintenance scripts (split-docs.mjs)
└── docs/               # OBS WebSocket v5 schema (protocol.json, protocol.md, protocol_split/)
```

---

## Quick Start (Claude Desktop, Cursor, VS Code)

### Install via Prompt (Copy-Paste to Any AI Agent or IDE)

Paste this prompt into **Claude**, **Cursor**, **VS Code Copilot**, **Windsurf**, **Cline**, **Antigravity**, or any MCP-capable AI engine:

```text
Install and configure the OBS Studio MCP server from https://github.com/itznan/obs-mcp in my active MCP client configuration (Claude Desktop, Cursor, VS Code, Windsurf, or CLI agent config):

1. Check that Node.js (>=18) and `npx` are installed.
2. Ask me for my OBS Studio WebSocket password (from OBS Studio > Tools > WebSocket Server Settings) and optional WebSocket URL (default: ws://localhost:4455), plus whether I want `--protect-destructive` or `--read-only` enabled.
3. Register an MCP server entry named `obs` using command `npx` and args `["-y", "github:itznan/obs-mcp", "--compound"]` (append `--protect-destructive` or `--read-only` if requested), setting `OBS_WEBSOCKET_PASSWORD` and `OBS_WEBSOCKET_URL` in `env`.
4. Reload or verify the MCP server connection by running `obs_manage_general` (`action: "status"`) and confirm OBS Studio version and current scene status.
```

### Manual MCP Client Setup

1. Open **OBS Studio** and enable the WebSocket server under **Tools > WebSocket Server Settings** (default port `4455`).
2. Copy your WebSocket password.
3. Add `obs-mcp` to your MCP client configuration (**Claude Desktop**, **Cursor**, or **VS Code**):

```json
{
  "mcpServers": {
    "obs": {
      "command": "npx",
      "args": ["-y", "github:itznan/obs-mcp", "--compound"],
      "env": {
        "OBS_WEBSOCKET_PASSWORD": "<password_from_obs>"
      }
    }
  }
}
```

> Use `--categories=scenes,inputs,record` instead of `--compound` to load specific granular modules, or omit both flags to load all **158 granular MCP tools**.

---

## Solving LLM Context Bloat

### Option 1: Compound Tools Mode (`--compound`)
Consolidates OBS operations by domain into **12 unified tools** (`obs_manage_general`, `obs_manage_scenes`, `obs_manage_sources`, `obs_manage_scene_items`, `obs_manage_streaming`, `obs_manage_recording`, `obs_manage_transitions`, `obs_manage_config`, `obs_manage_filters`, `obs_manage_inputs`, `obs_manage_outputs`, `obs_manage_ui`, with media-input actions integrated into `obs_manage_inputs`):

```json
{
  "mcpServers": {
    "obs": {
      "command": "npx",
      "args": ["-y", "github:itznan/obs-mcp", "--compound"],
      "env": {
        "OBS_WEBSOCKET_PASSWORD": "<password_from_obs>"
      }
    }
  }
}
```

### Option 2: Dynamic Module Filtering (`--categories` / `OBS_MCP_MODULES`)
Load only the categories your **AI agent** needs (`general`, `scenes`, `sources`, `scene-items`, `streaming`, `transitions`, `config`, `filters`, `inputs`, `media-inputs`, `outputs`, `record`, `ui`, `compound`):

```json
{
  "mcpServers": {
    "obs": {
      "command": "npx",
      "args": ["-y", "github:itznan/obs-mcp", "--categories=scenes,inputs,record"],
      "env": {
        "OBS_WEBSOCKET_PASSWORD": "<password_from_obs>"
      }
    }
  }
}
```

---

## Safety Guardrails (Live Streaming & Recording Protection)

### 1. Read-Only Mode (`OBS_READ_ONLY=true` or `--read-only`)
Blocks **all state-modifying requests** (scene switches, volume/filter changes, creating/removing items, recording, streaming). Only inspection and status requests (`Get*` and `Sleep`) are permitted.

### 2. Destructive & Live-Broadcast Guardrail (`OBS_PROTECT_DESTRUCTIVE=true` or `--protect-destructive`)
Requires explicit `"confirm": true` (or `OBS_ALLOW_LIVE_STREAM=true` / `--allow-live-stream` for stream-only actions) before executing:
- `StartStream`
- `StopStream`
- `ToggleStream`
- `RemoveScene`
- `RemoveInput`
- `RemoveProfile`
- `SetCurrentSceneCollection`

Every subrequest inside an atomic `RequestBatch` is validated against active safety rules **before** anything is sent over the socket.

---

## Atomic Request Batching (OpCode 8 `RequestBatch`)

Run multi-step OBS Studio automation in a single atomic call via `obs-execute-batch` or `obs_manage_general` (`action: "execute_batch"`):

```json
{
  "name": "obs-execute-batch",
  "arguments": {
    "executionType": "SerialRealtime",
    "haltOnFailure": true,
    "requests": [
      {
        "requestType": "SetCurrentProgramScene",
        "requestData": { "sceneName": "Intro" }
      },
      {
        "requestType": "SetInputMute",
        "requestData": { "inputName": "Mic/Aux", "inputMuted": false }
      },
      {
        "requestType": "Sleep",
        "requestData": { "sleepMillis": 500 }
      },
      {
        "requestType": "StartRecord"
      }
    ]
  }
}
```

- **`SerialRealtime` (0)**: Sequential execution in real time (respects `Sleep`).
- **`SerialFrame` (1)**: Sequential execution advancing one step per video frame.
- **`Parallel` (2)**: Concurrent execution.

---

## Native Multimodal Vision Screenshots

Calling `obs-get-source-screenshot` or `obs_manage_sources` (`action: "get_screenshot"`) returns both a text summary and a native MCP `ImageContent` image block:
- Strips optional Data URI headers automatically and resolves `image/png` or `image/jpeg`.
- Defaults to `imageWidth: 960` and `imageCompressionQuality: 80` to keep vision token usage low.
- Automatically targets the current Program scene when `sourceName` / `sourceUuid` is omitted.

---

## MCP Resources (Single-Call State Snapshots)

| Resource URI | Description | Contents |
| :--- | :--- | :--- |
| `obs://state/summary` | Live broadcast & system status | Connection, OBS/WebSocket versions, active Program & Preview scenes, streaming/recording status (`availableDiskSpace`, frame counters, congestion), virtual cam, replay buffer, and CPU/FPS stats |
| `obs://scenes/current` | Active scenes & visual hierarchy | Program & Preview scenes (with UUIDs), scene list, and scene items with full transform matrices, alignment/bounds, visibility, lock states, and blend modes |
| `obs://audio/mixer` | Complete audio calibration | Audio inputs (`inputUuid`), volume (`dB` and multiplier), mute states, `-950..20000` ms sync offsets, monitor types, and 6-track routing (`trackCount: 6`) |
| `obs://events/recent` | Real-time event activity buffer | Last 100 OBS WebSocket events with timestamps (`capacity: 100`) |

---

## MCP Prompts (Workflow Templates)

| Prompt | Description | Key Workflow |
| :--- | :--- | :--- |
| `go-live-checklist` | Pre-stream sanity verification | Audits connection, scene staging, audio levels, and stream output settings before going live |
| `recording-setup` | Screen recorder & local capture | Validates recording folder, `32–16384` px canvas/output video settings, FPS, Hybrid MP4/MOV chapters, and 6-track audio isolation |
| `emergency-brb` | Privacy lockdown & failsafe | Mutes mics, switches to a safe BRB scene, and pauses recording / inserts a chapter marker |
| `audio-check` | Broadcast audio calibration | Audits input levels (`-12dB` to `-6dB` speech, `-24dB` to `-18dB` background), mute states, monitor types, and sync offsets |

---

## CLI Flags & Environment Variables

| Setting | CLI Flag | Environment Variable | Description |
| :--- | :--- | :--- | :--- |
| **WebSocket URL** | — | `OBS_WEBSOCKET_URL` | OBS WebSocket URL (default: `ws://localhost:4455`) |
| **Password** | — | `OBS_WEBSOCKET_PASSWORD`, `OBS_WS_PASSWORD` | OBS WebSocket password |
| **Module Filter** | `--categories=<list>`, `--modules=<list>`, `-c <list>` | `OBS_MCP_MODULES`, `OBS_MCP_CATEGORIES` | Comma-separated categories to register |
| **Tool Mode** | `--compound`, `--mode <compound\|granular\|both>` | `OBS_MCP_MODE` | Register compound tools, granular tools, or both (default: `granular`) |
| **Read-Only** | `--read-only` | `OBS_READ_ONLY` | Blocks all state-modifying requests |
| **Protect Destructive** | `--protect-destructive` | `OBS_PROTECT_DESTRUCTIVE` | Requires `confirm: true` for stream/destructive requests |
| **Allow Live Stream** | `--allow-live-stream` | `OBS_ALLOW_LIVE_STREAM` | Permits stream start/stop/toggle without confirmation |
| **Help** | `--help`, `-h` | — | Prints CLI usage and options |

---

## Development & Verification

```bash
npm install
npm run build       # Compile src/ -> build/ and set CLI permissions
npm test            # Run Vitest suites in tests/
npm run split-docs  # Split docs/protocol.json via scripts/split-docs.mjs
```

---

## What's New in v1.3.0

- **Pure Node.js / TypeScript Architecture**: Removed all Python files (`py_src/`, `pyproject.toml`, `uv.lock`, `.python-version`) and replaced `scripts/split_docs.py` with Node.js [scripts/split-docs.mjs](scripts/split-docs.mjs).
- **Cleaner Folder Structure**: Separated all Vitest test suites into a dedicated [tests/](tests/) folder, keeping [src/](src/) strictly for runtime source code.
- **Environment Fallback**: Added `OBS_WS_PASSWORD` fallback alongside `OBS_WEBSOCKET_PASSWORD`.
- **Includes v1.2.0 Upgrades**: Full OBS Studio 33 alignment (`16384` px video bounds, extended `obs_transform_info`, 6-track audio, `-950..20000` ms sync range, Hybrid MP4/MOV chapters), `ToggleStream` safety guardrails, `SessionInvalidated` (`4011`), dynamic `Reidentify` (`OpCode 3`), and 100% v5 protocol request coverage (146/146).

---

## License & Attribution

Licensed under the **GNU General Public License v2.0 (GPL-2.0)**. See [LICENSE](LICENSE).

### Upstream Attribution & Acknowledgments
This project is an enhanced fork of [**obs-mcp**](https://github.com/royshil/obs-mcp), originally created by [Roy Shilkrot](https://github.com/royshil).

### Copyright Notices
- **Original Work**: Copyright (c) Roy Shilkrot ([https://github.com/royshil/obs-mcp](https://github.com/royshil/obs-mcp)), licensed under GPL-2.0.
- **Modifications and Expansions (2026)**: Copyright (c) Itznan ([https://github.com/itznan/obs-mcp](https://github.com/itznan/obs-mcp)), licensed under GPL-2.0.
