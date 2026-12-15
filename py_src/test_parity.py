#!/usr/bin/env python3

import asyncio
import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import AsyncMock, patch

from py_src.client import (
    EventRingBuffer,
    EventSubscription,
    OBSWebSocketClient,
    SERVER_VERSION,
    _clean_payload_dict,
)
from py_src.safety import SafetyConfig, SafetyViolationError, set_safety_config, validate_safety
from py_src.screenshot_util import format_screenshot_content


class TestPythonSafety(unittest.TestCase):
    def test_read_only_blocks_mutations(self):
        cfg = SafetyConfig(read_only=True)
        validate_safety("GetVersion", custom_config=cfg)
        validate_safety("GetCurrentProgramScene", custom_config=cfg)
        validate_safety("Sleep", custom_config=cfg)

        with self.assertRaises(SafetyViolationError):
            validate_safety("SetCurrentProgramScene", custom_config=cfg)
        with self.assertRaises(SafetyViolationError):
            validate_safety("StartStream", custom_config=cfg)
        with self.assertRaises(SafetyViolationError):
            validate_safety("ToggleStream", custom_config=cfg)

    def test_protect_destructive_requires_confirm(self):
        cfg = SafetyConfig(protect_destructive=True)
        with self.assertRaises(SafetyViolationError):
            validate_safety("RemoveScene", is_confirmed=False, custom_config=cfg)
        with self.assertRaises(SafetyViolationError):
            validate_safety("StartStream", is_confirmed=False, custom_config=cfg)
        with self.assertRaises(SafetyViolationError):
            validate_safety("ToggleStream", is_confirmed=False, custom_config=cfg)

        validate_safety("RemoveScene", is_confirmed=True, custom_config=cfg)
        validate_safety("StartStream", is_confirmed=True, custom_config=cfg)
        validate_safety("ToggleStream", is_confirmed=True, custom_config=cfg)

    def test_allow_live_stream_bypass(self):
        cfg = SafetyConfig(protect_destructive=True, allow_live_stream=True)
        validate_safety("StartStream", is_confirmed=False, custom_config=cfg)
        validate_safety("StopStream", is_confirmed=False, custom_config=cfg)
        validate_safety("ToggleStream", is_confirmed=False, custom_config=cfg)
        with self.assertRaises(SafetyViolationError):
            validate_safety("RemoveScene", is_confirmed=False, custom_config=cfg)


class TestEventRingBufferAndClient(unittest.TestCase):
    def test_ring_buffer_fifo_and_capacity(self):
        ring = EventRingBuffer(capacity=3)
        ring.push("Event1")
        ring.push("Event2")
        ring.push("Event3")
        self.assertEqual(len(ring), 3)

        ring.push("Event4")
        self.assertEqual(len(ring), 3)
        events = ring.get_recent(limit=10)
        self.assertEqual([e["eventType"] for e in events], ["Event2", "Event3", "Event4"])

    def test_ring_buffer_filter(self):
        ring = EventRingBuffer(capacity=10)
        ring.push("StreamStateChanged")
        ring.push("CurrentProgramSceneChanged")
        ring.push("RecordStateChanged")

        scene_events = ring.get_recent(event_type="Scene")
        self.assertEqual(len(scene_events), 1)
        self.assertEqual(scene_events[0]["eventType"], "CurrentProgramSceneChanged")

    def test_event_subscription_all_includes_ui(self):
        self.assertEqual(EventSubscription.ALL, 2047)
        self.assertTrue(EventSubscription.ALL & EventSubscription.UI)

    def test_clean_payload_dict_preserves_nullable_fields_only(self):
        cleaned = _clean_payload_dict("GetSceneItemList", {"sceneName": "Main", "sceneUuid": None})
        self.assertEqual(cleaned, {"sceneName": "Main"})

        profile_del = _clean_payload_dict(
            "SetProfileParameter",
            {"parameterCategory": "Video", "parameterName": "Foo", "parameterValue": None},
        )
        self.assertIn("parameterValue", profile_del)
        self.assertIsNone(profile_del["parameterValue"])

    def test_scene_collection_changing_tracking(self):
        loop = asyncio.new_event_loop()
        try:
            client = OBSWebSocketClient(loop=loop)
            client._handle_incoming_message(
                {"op": 5, "d": {"eventType": "CurrentSceneCollectionChanging", "eventData": {}}}
            )
            self.assertTrue(client.get_connection_status()["sceneCollectionChanging"])
            client._handle_incoming_message(
                {"op": 5, "d": {"eventType": "CurrentSceneCollectionChanged", "eventData": {}}}
            )
            self.assertFalse(client.get_connection_status()["sceneCollectionChanging"])
        finally:
            loop.close()


class TestBatchRequestsSafety(unittest.TestCase):
    def setUp(self):
        self.loop = asyncio.new_event_loop()
        self.client = OBSWebSocketClient(loop=self.loop)

    def tearDown(self):
        self.loop.close()

    def test_batch_validates_safety_before_network(self):
        async def run_test():
            set_safety_config(SafetyConfig(read_only=True))
            try:
                await self.client.send_request_batch(
                    [
                        {"requestType": "GetVersion"},
                        {"requestType": "SetCurrentProgramScene", "requestData": {"sceneName": "Gaming"}},
                    ]
                )
                self.fail("Should have raised SafetyViolationError")
            except SafetyViolationError:
                pass
            finally:
                set_safety_config(None)

        self.loop.run_until_complete(run_test())


class TestPythonParityAndMultimodal(unittest.TestCase):
    def test_multimodal_screenshot_formatting(self):
        sample = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
        blocks = format_screenshot_content(f"data:image/png;base64,{sample}", "Main", "png", 960)
        self.assertEqual(len(blocks), 2)
        self.assertEqual(blocks[0].type, "text")
        self.assertIn("Main", blocks[0].text)
        self.assertEqual(blocks[1].type, "image")
        self.assertEqual(blocks[1].data, sample)
        mime_val = getattr(blocks[1], "mime_type", getattr(blocks[1], "mimeType", None))
        self.assertEqual(mime_val, "image/png")

    def test_compound_protocol_fixes_and_parity(self):
        from py_src import compound, general, prompts, resources

        loop = asyncio.new_event_loop()
        try:
            async def run_checks():
                with patch("py_src.compound.obs_client") as mock_c, patch(
                    "py_src.general.obs_client"
                ) as mock_g:
                    mock_c.send_request = AsyncMock(return_value={})
                    mock_c.is_connected.return_value = True
                    mock_c.get_connection_status.return_value = {"connected": True}
                    mock_g.send_request = AsyncMock(return_value={})

                    await compound.obs_manage_filters(action="list_kinds")
                    mock_c.send_request.assert_any_call("GetSourceFilterKindList")

                    await compound.obs_manage_config(
                        action="get_profile_parameter",
                        parameter_category="Video",
                        parameter_name="BaseCX",
                    )
                    mock_c.send_request.assert_any_call(
                        "GetProfileParameter",
                        {"parameterCategory": "Video", "parameterName": "BaseCX"},
                    )

                    await general.trigger_hotkey_by_key_sequence(
                        key_id="OBS_KEY_A", press_cmd=True
                    )
                    mock_g.send_request.assert_any_call(
                        "TriggerHotkeyByKeySequence",
                        {
                            "keyId": "OBS_KEY_A",
                            "keyModifiers": {
                                "shift": False,
                                "control": False,
                                "alt": False,
                                "command": True,
                            },
                        },
                    )

                    status_json = json.loads(await compound.obs_manage_general(action="status"))
                    self.assertEqual(status_json["serverVersion"], SERVER_VERSION)

                    prompt_text = await prompts.recording_setup(intendedScene="Game")
                    self.assertIn("Hybrid MP4", prompt_text)
                    self.assertIn("6 audio mixes", prompt_text)

                    with patch("py_src.resources.obs_client") as mock_r:
                        mock_r.is_connected.return_value = False
                        summary = json.loads(await resources.get_state_summary())
                        self.assertFalse(summary["connected"])

            loop.run_until_complete(run_checks())
        finally:
            loop.close()

    def test_cli_filter_options(self):
        cli_path = Path(__file__).resolve().parent / "obs-mcp.py"
        spec = importlib.util.spec_from_file_location("obs_mcp_cli_test", cli_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        cats, mode = mod.parse_filter_options(["--categories=scenes,audio,record"])
        self.assertEqual(mode, "granular")
        self.assertEqual(cats, {"scenes", "inputs", "record"})
        self.assertTrue(mod.is_category_enabled("scenes", cats, mode))
        self.assertFalse(mod.is_category_enabled("ui", cats, mode))

        cats_c, mode_c = mod.parse_filter_options(["--compound"])
        self.assertEqual(mode_c, "compound")
        self.assertTrue(mod.is_category_enabled("compound", cats_c, mode_c))
        self.assertFalse(mod.is_category_enabled("scenes", cats_c, mode_c))

        active_granular = mod.register_configured_modules([])
        self.assertEqual(len(active_granular), 13)
        self.assertNotIn("compound", active_granular)

        active_compound = mod.register_configured_modules(["--compound"])
        self.assertEqual(active_compound, ["compound"])


if __name__ == "__main__":
    unittest.main()
