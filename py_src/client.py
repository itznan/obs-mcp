#!/usr/bin/env python3

import asyncio
import base64
import collections
import hashlib
import json
import logging
import os
from pathlib import Path
import time
import uuid
from typing import Any, Dict, List, Optional, Union

import websockets

from .safety import validate_safety


def _read_server_version() -> str:
    try:
        pkg_path = Path(__file__).resolve().parent.parent / "package.json"
        if pkg_path.exists():
            data = json.loads(pkg_path.read_text(encoding="utf-8"))
            if isinstance(data.get("version"), str):
                return data["version"]
    except Exception:
        pass
    return "1.2.0"


SERVER_VERSION = _read_server_version()

OBS_WS_URL = os.environ.get("OBS_WEBSOCKET_URL", "ws://localhost:4455")
OBS_WS_PASSWORD = os.environ.get(
    "OBS_WEBSOCKET_PASSWORD", os.environ.get("OBS_WS_PASSWORD", "")
)

# Setup logging
logger = logging.getLogger("obs_client")


class WebSocketCloseCode:
    SESSION_INVALIDATED = 4011


class EventSubscription:
    NONE = 0
    GENERAL = 1 << 0
    CONFIG = 1 << 1
    SCENES = 1 << 2
    INPUTS = 1 << 3
    TRANSITIONS = 1 << 4
    FILTERS = 1 << 5
    OUTPUTS = 1 << 6
    SCENE_ITEMS = 1 << 7
    MEDIA_INPUTS = 1 << 8
    VENDORS = 1 << 9
    UI = 1 << 10
    ALL = (1 << 11) - 1  # 2047: includes General..Ui


class EventRingBuffer:
    """Bounded circular buffer storing the last N OBS events with timestamps."""

    def __init__(self, capacity: int = 100):
        self.capacity = capacity
        self.buffer = collections.deque(maxlen=capacity)

    def push(
        self,
        event_type: str,
        event_intent: int = 0,
        event_data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        record = {
            "id": str(uuid.uuid4()),
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime()),
            "millis": int(time.time() * 1000),
            "eventType": event_type,
            "eventIntent": event_intent,
            "eventData": event_data or {},
        }
        self.buffer.append(record)
        return record

    def to_array(self) -> List[Dict[str, Any]]:
        return list(self.buffer)

    def get_recent(
        self, limit: int = 20, event_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        events = list(self.buffer)
        if event_type and event_type.strip():
            query = event_type.strip().lower()
            events = [e for e in events if query in e["eventType"].lower()]
        if limit and 0 < limit < len(events):
            events = events[-limit:]
        return events

    def clear(self) -> None:
        self.buffer.clear()

    def get_capacity(self) -> int:
        return self.capacity

    def __len__(self) -> int:
        return len(self.buffer)


_NULLABLE_FIELDS = {
    "SetProfileParameter": {"parameterValue"},
    "SetSceneSceneTransitionOverride": {"transitionName", "transitionDuration"},
}


def _clean_payload_dict(request_type: str, data: Dict[str, Any]) -> Dict[str, Any]:
    allowed_nulls = _NULLABLE_FIELDS.get(request_type, ())
    return {k: v for k, v in data.items() if v is not None or k in allowed_nulls}


class OBSWebSocketClient:
    """OBS WebSocket v5 client with full protocol support, batch requests, and event capturing."""

    def __init__(
        self,
        url: str = OBS_WS_URL,
        password: str = OBS_WS_PASSWORD,
        loop=None,
    ):
        self.url = url
        self.password = password
        self.ws = None
        self.authenticated = False
        self.loop = loop or asyncio.get_event_loop()
        self.lock = asyncio.Lock()
        self.event_buffer = EventRingBuffer(capacity=100)
        self.pending_requests: Dict[str, asyncio.Future] = {}
        self._pending_reidentify: Optional[asyncio.Future] = None
        self._listener_task: Optional[asyncio.Task] = None
        self.obs_studio_version: Optional[str] = None
        self.obs_websocket_version: Optional[str] = None
        self.negotiated_rpc_version: Optional[int] = None
        self.session_invalidated: bool = False
        self.last_close_code: Optional[int] = None
        self.scene_collection_changing: bool = False

    def is_connected(self) -> bool:
        return self.ws is not None and self.authenticated

    def get_connection_status(self) -> Dict[str, Any]:
        return {
            "connected": self.is_connected(),
            "url": self.url,
            "hasPassword": bool(self.password),
            "identified": self.authenticated,
            "obsStudioVersion": self.obs_studio_version,
            "obsWebSocketVersion": self.obs_websocket_version,
            "rpcVersion": self.negotiated_rpc_version,
            "sessionInvalidated": self.session_invalidated,
            "lastCloseCode": self.last_close_code,
            "sceneCollectionChanging": self.scene_collection_changing,
        }

    async def connect(self):
        """Connect to OBS WebSocket server and perform identification."""
        if self.session_invalidated:
            raise Exception(
                "OBS WebSocket session invalidated (close code 4011). Automatic reconnection is disabled."
            )

        if self.ws and self.authenticated:
            try:
                pong = await self.ws.ping()
                await asyncio.wait_for(pong, timeout=2.0)
                return
            except Exception:
                logger.info("Connection stale, reconnecting...")
                await self.close()

        async with self.lock:
            if self.ws and self.authenticated:
                return

            try:
                logger.info(f"Connecting to OBS WebSocket at {self.url}")
                self.session_invalidated = False
                self.last_close_code = None
                self.ws = await websockets.connect(self.url)
                await self._authenticate()
                self._listener_task = asyncio.create_task(self._listen())
                logger.info("Successfully connected and authenticated with OBS WebSocket server")
            except Exception as e:
                self.ws = None
                self.authenticated = False
                logger.error(f"Failed to connect to OBS WebSocket server: {e}")
                raise Exception(f"Failed to connect to OBS WebSocket server: {e}")

    def _generate_auth_string(self, password: str, salt: str, challenge: str) -> str:
        """Compute SHA256 challenge response for OBS WebSocket v5."""
        secret_bytes = hashlib.sha256((password + salt).encode("utf-8")).digest()
        secret = base64.b64encode(secret_bytes).decode("utf-8")
        auth_bytes = hashlib.sha256((secret + challenge).encode("utf-8")).digest()
        return base64.b64encode(auth_bytes).decode("utf-8")

    async def _authenticate(self):
        """Receive Hello (op: 0) and send Identify (op: 1)."""
        hello_raw = await self.ws.recv()
        hello_data = json.loads(hello_raw)
        logger.debug(f"Received hello: {hello_data}")

        if hello_data.get("op") != 0:
            raise Exception("Did not receive Hello message (op: 0) from OBS WebSocket server")

        d = hello_data.get("d", {})
        self.obs_studio_version = d.get("obsStudioVersion")
        self.obs_websocket_version = d.get("obsWebSocketVersion")
        self.negotiated_rpc_version = d.get("rpcVersion", 1)

        auth_req = d.get("authentication")
        auth_string = None

        if auth_req:
            if not self.password:
                raise Exception(
                    "OBS WebSocket server requires authentication, but no password was provided. Set OBS_WEBSOCKET_PASSWORD."
                )
            auth_string = self._generate_auth_string(
                self.password,
                auth_req.get("salt", ""),
                auth_req.get("challenge", ""),
            )

        identify_data: Dict[str, Any] = {
            "op": 1,
            "d": {
                "rpcVersion": d.get("rpcVersion", 1),
                "eventSubscriptions": EventSubscription.ALL,
            },
        }
        if auth_string:
            identify_data["d"]["authentication"] = auth_string

        logger.debug("Sending identification...")
        await self.ws.send(json.dumps(identify_data))

        response_raw = await self.ws.recv()
        response_data = json.loads(response_raw)
        logger.debug(f"Received auth response: {response_data}")

        if response_data.get("op") != 2:  # Identified (op: 2)
            raise Exception("Authentication/Identification failed with OBS WebSocket")

        identified_d = response_data.get("d", {})
        if "negotiatedRpcVersion" in identified_d:
            self.negotiated_rpc_version = identified_d["negotiatedRpcVersion"]
        self.authenticated = True

    async def reidentify(
        self, event_subscriptions: int = EventSubscription.ALL, timeout: float = 5.0
    ) -> None:
        """Update event subscriptions on an already-identified session (OpCode 3 Reidentify)."""
        if not self.ws or not self.authenticated:
            raise Exception("Not connected or identified with OBS WebSocket server")

        fut = self.loop.create_future()
        self._pending_reidentify = fut
        await self.ws.send(
            json.dumps({"op": 3, "d": {"eventSubscriptions": event_subscriptions}})
        )
        await asyncio.wait_for(fut, timeout=timeout)

    def _handle_incoming_message(self, message: Dict[str, Any]) -> None:
        """Process a parsed OpCode payload (extracted for testability and reuse)."""
        op = message.get("op")
        d = message.get("d", {})

        if op == 2:  # Identified (e.g. from Reidentify)
            if "negotiatedRpcVersion" in d:
                self.negotiated_rpc_version = d["negotiatedRpcVersion"]
            if self._pending_reidentify and not self._pending_reidentify.done():
                self._pending_reidentify.set_result(d)
                self._pending_reidentify = None
        elif op == 5:  # Event
            event_type = d.get("eventType", "Unknown")
            if event_type == "CurrentSceneCollectionChanging":
                self.scene_collection_changing = True
            elif event_type == "CurrentSceneCollectionChanged":
                self.scene_collection_changing = False
            self.event_buffer.push(
                event_type=event_type,
                event_intent=d.get("eventIntent", 0),
                event_data=d.get("eventData", {}),
            )
        elif op == 7:  # RequestResponse
            req_id = d.get("requestId")
            fut = self.pending_requests.pop(req_id, None)
            if fut and not fut.done():
                status = d.get("requestStatus", {})
                if status.get("result", False):
                    fut.set_result(d.get("responseData", {}))
                else:
                    code = status.get("code", 0)
                    comment = status.get("comment", "Unknown error")
                    hint = (
                        " (OBS is busy, e.g., scene collection changing - retry shortly)"
                        if code == 207
                        else ""
                    )
                    fut.set_exception(
                        Exception(f"OBS WebSocket request failed: {code} {comment}{hint}")
                    )
        elif op == 9:  # RequestBatchResponse
            req_id = d.get("requestId")
            fut = self.pending_requests.pop(req_id, None)
            if fut and not fut.done():
                fut.set_result(
                    {"requestId": req_id, "results": d.get("results", [])}
                )

    async def _listen(self):
        """Continuous background listener for incoming WebSocket messages."""
        try:
            async for raw_message in self.ws:
                try:
                    self._handle_incoming_message(json.loads(raw_message))
                except Exception as e:
                    logger.error(f"Error handling message: {e}")
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"WebSocket listener exception: {e}")
        finally:
            self.authenticated = False
            self.scene_collection_changing = False
            close_code = getattr(self.ws, "close_code", None)
            if close_code is None and getattr(self.ws, "close_rcvd", None) is not None:
                close_code = getattr(self.ws.close_rcvd, "code", None)
            self.last_close_code = close_code
            if close_code == WebSocketCloseCode.SESSION_INVALIDATED:
                self.session_invalidated = True
                logger.error(
                    "OBS WebSocket session invalidated (close code 4011). Auto-reconnect disabled."
                )
            for fut in self.pending_requests.values():
                if not fut.done():
                    fut.set_exception(Exception("WebSocket connection closed"))
            self.pending_requests.clear()
            if self._pending_reidentify and not self._pending_reidentify.done():
                self._pending_reidentify.set_exception(
                    Exception("WebSocket connection closed")
                )
            self._pending_reidentify = None

    async def send_request(
        self,
        request_type: str,
        request_data: Optional[Dict[str, Any]] = None,
        confirm: bool = False,
        timeout: float = 10.0,
    ) -> Dict[str, Any]:
        """Send a request to OBS WebSocket and wait for response."""
        is_confirmed = confirm
        clean_data = (
            _clean_payload_dict(request_type, request_data)
            if isinstance(request_data, dict)
            else {}
        )
        if "confirm" in clean_data:
            if clean_data["confirm"] is True:
                is_confirmed = True
            del clean_data["confirm"]
        clean_payload = clean_data if clean_data else None

        validate_safety(request_type, is_confirmed)

        if not self.ws or not self.authenticated:
            await self.connect()

        req_id = str(uuid.uuid4())
        fut = self.loop.create_future()
        self.pending_requests[req_id] = fut

        payload: Dict[str, Any] = {
            "op": 6,
            "d": {"requestType": request_type, "requestId": req_id},
        }
        if clean_payload is not None:
            payload["d"]["requestData"] = clean_payload

        await self.ws.send(json.dumps(payload))
        return await asyncio.wait_for(fut, timeout=timeout)

    async def send_request_batch(
        self,
        requests: List[Dict[str, Any]],
        halt_on_failure: bool = False,
        execution_type: Union[int, str] = 0,
        confirm: bool = False,
        timeout: float = 15.0,
    ) -> Dict[str, Any]:
        """Execute multiple requests as an atomic batch (OpCode 8 RequestBatch)."""
        if not requests:
            raise ValueError("send_request_batch requires a non-empty array of requests")

        exec_type_num = 0
        if isinstance(execution_type, int):
            exec_type_num = execution_type
        elif isinstance(execution_type, str):
            lower = execution_type.lower()
            if lower == "serialframe":
                exec_type_num = 1
            elif lower == "parallel":
                exec_type_num = 2
            else:
                exec_type_num = 0

        sanitized = []
        for idx, req in enumerate(requests):
            req_type = req.get("requestType")
            if not req_type:
                raise ValueError(f"Batch request at index {idx} is missing 'requestType'")
            r_data = req.get("requestData")
            is_conf = confirm
            clean_r_data = (
                _clean_payload_dict(req_type, r_data)
                if isinstance(r_data, dict)
                else {}
            )
            if "confirm" in clean_r_data:
                if clean_r_data["confirm"] is True:
                    is_conf = True
                del clean_r_data["confirm"]
            clean_sub_payload = clean_r_data if clean_r_data else None

            validate_safety(req_type, is_conf)
            item: Dict[str, Any] = {
                "requestType": req_type,
                "requestId": req.get("requestId") or f"batch_req_{idx}_{uuid.uuid4()}",
            }
            if clean_sub_payload is not None:
                item["requestData"] = clean_sub_payload
            sanitized.append(item)

        if not self.ws or not self.authenticated:
            await self.connect()

        batch_id = str(uuid.uuid4())
        fut = self.loop.create_future()
        self.pending_requests[batch_id] = fut

        payload = {
            "op": 8,
            "d": {
                "requestId": batch_id,
                "haltOnFailure": halt_on_failure,
                "executionType": exec_type_num,
                "requests": sanitized,
            },
        }

        await self.ws.send(json.dumps(payload))
        return await asyncio.wait_for(fut, timeout=timeout)

    def get_recent_events(
        self, limit: int = 20, event_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        return self.event_buffer.get_recent(limit, event_type)

    def get_event_buffer(self) -> EventRingBuffer:
        return self.event_buffer

    def clear_recent_events(self) -> None:
        self.event_buffer.clear()

    async def close(self):
        """Close WebSocket connection."""
        if self._listener_task:
            self._listener_task.cancel()
            self._listener_task = None
        if self.ws:
            logger.info("Closing connection to OBS WebSocket server")
            await self.ws.close()
            self.ws = None
            self.authenticated = False


# Default shared client instance
obs_client = OBSWebSocketClient()
