"""Offline Unreal MCP fixtures. No editor, listener, files or network required."""
from contextlib import ExitStack, redirect_stderr, redirect_stdout
from io import BytesIO, StringIO
import json
import unittest
from unittest.mock import patch

import editor_selection as client


SESSION = "0123456789abcdef" * 2
PID = 4521
ACTORS = [
    "/Game/OldCity/HagiaSophia.HagiaSophia:PersistentLevel.RegiaRow_42",
    "/Game/OldCity/HagiaSophia.HagiaSophia:PersistentLevel.StaticMeshActor_15",
]


def http(status, payload=b"", extra="", length=True, mime="application/json"):
    if not isinstance(payload, bytes):
        payload = json.dumps(payload).encode()
    fields = f"Content-Length: {len(payload)}\r\n" if length else ""
    return (f"HTTP/1.1 {status} Mock\r\nContent-Type: {mime}\r\n"
            f"{fields}{extra}Connection: close\r\n\r\n").encode() + payload


def envelope(name, result):
    return {"jsonrpc": "2.0", "id": name, "result": result}


def initialized(instance=None, session=SESSION, **overrides):
    values = {
        "projectName": "Regia", "projectDirectory": client.PROJECT.parent.as_posix() + "/",
        "projectFile": client.PROJECT.as_posix(), "processId": PID, "engineVersion": "5.9.0-61469031",
    }
    values.update(instance or {})
    info = {
        "serverInfo": {"name": "unreal-mcp", "version": "5.9.0-61469031"},
        "protocolVersion": "2025-11-25", "capabilities": {"resources": {}, "tools": {}},
        "_meta": {"com.epicgames.unrealengine/instance": values},
        "instructions": "Untrusted text that the reader should ignore.",
    }
    info.update(overrides)
    return http(200, envelope("open", info), f"Mcp-Session-Id: {session}\r\n" if session else "")


def selection(actors=ACTORS, revision=11, **overrides):
    item = {"uri": "unreal://editor/selection/actors", "name": "Actor selection",
            "mimeType": "application/json", "text": json.dumps({"actors": actors, "revision": revision})}
    item.update(overrides)
    return http(200, envelope("selection", {"contents": [item]}))


class Wire:
    """Let http.client parse real HTTP framing with all socket I/O in memory."""

    def __init__(self, response):
        self.response = response
        self.sent = bytearray()

    def setsockopt(self, *args):
        pass

    def sendall(self, data):
        self.sent.extend(data)

    def makefile(self, *args):
        return BytesIO(self.response)

    def close(self):
        pass

    def request(self):
        head, body = self.sent.split(b"\r\n\r\n", 1)
        first, *lines = head.decode().split("\r\n")
        headers = dict(field.split(": ", 1) for field in lines)
        return first, headers, json.loads(body) if body else None


class SelectionTests(unittest.TestCase):
    def setUp(self):
        self.wires = []
        self.port = 8000
        self.responses = []
        stack = ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(patch("socket.socket", side_effect=AssertionError("Real sockets forbidden")))
        self.connect = stack.enter_context(patch("socket.create_connection", side_effect=self.connection))
        self.timer = stack.enter_context(patch("threading.Timer"))

    def connection(self, address, timeout, *args):
        self.assertEqual(address, ("127.0.0.1", self.port))
        self.assertGreater(timeout, 0)
        self.assertLessEqual(timeout, client.SECONDS)
        wire = Wire(self.responses.pop(0))
        self.wires.append(wire)
        return wire

    def replies(self, item=None):
        self.responses = [initialized(), http(202), item or selection(), http(202)]

    def test_wire_contract(self):
        self.port = 8097
        self.replies()
        with patch.dict("os.environ", {"HTTP_PROXY": "http://example.invalid", "NO_PROXY": ""}):
            actual = client.selection(self.port, PID)
        self.assertEqual(actual, {"project": "Regia", "pid": PID, "revision": 11, "actors": ACTORS})
        self.assertEqual(len(self.wires), 4)
        opened, ready, resource, closed = [wire.request() for wire in self.wires]
        self.assertEqual([m[0] for m in (opened, ready, resource, closed)],
                         ["POST /mcp HTTP/1.1"] * 3 + ["DELETE /mcp HTTP/1.1"])
        self.assertEqual(opened[1]["Host"], "127.0.0.1:8097")
        self.assertNotIn("Mcp-Session-Id", opened[1])
        self.assertEqual(opened[2]["method"], "initialize")
        self.assertEqual(opened[2]["params"]["protocolVersion"], "2025-11-25")
        for _, headers, _ in (ready, resource, closed):
            self.assertEqual(headers["Mcp-Session-Id"], SESSION)
            self.assertEqual(headers["MCP-Protocol-Version"], "2025-11-25")
        self.assertEqual(ready[2], {"jsonrpc": "2.0", "method": "notifications/initialized"})
        self.assertEqual(resource[2]["method"], "resources/read")
        self.assertEqual(resource[2]["params"], {"uri": "unreal://editor/selection/actors"})
        self.assertIsNone(closed[2])
        self.assertEqual(self.timer.return_value.cancel.call_count, 4)

    def test_empty_selection_json(self):
        self.replies(selection([], 0))
        stdout, stderr = StringIO(), StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            self.assertEqual(client.main([]), 0)
        self.assertEqual(stderr.getvalue(), "")
        self.assertEqual(json.loads(stdout.getvalue()),
                         {"project": "Regia", "pid": PID, "revision": 0, "actors": []})

    def test_optional_project_file_and_unicode(self):
        values = {"projectName": "Regia", "projectDirectory": str(client.PROJECT.parent), "processId": PID}
        actor = "/Game/OldCity/HagiaSophia.HagiaSophia:PersistentLevel.Pátio_1"
        self.replies(selection([actor]))
        self.responses[0] = initialized(_meta={client.INSTANCE: values})
        self.assertEqual(client.selection()["actors"], [actor])

    def test_invalid_destination_never_connects(self):
        for port in [0, 65536, "example.com", "8000/path", True]:
            with self.assertRaises(client.SelectionError):
                client.selection(port)
        self.connect.assert_not_called()

    def test_no_redirect_or_other_server(self):
        for response in [http(307, extra="Location: http://example.invalid/\r\n"),
                         initialized(serverInfo={"name": "another-mcp"}),
                         initialized(session=None), initialized(session="not a GUID"),
                         initialized(protocolVersion="2026-07-28"),
                         http(200, envelope("another", {})), http(200, b"bad JSON")]:
            self.responses = [response]
            with self.assertRaises(client.SelectionError):
                client.selection()

    def test_wrong_project_or_pid_closes_before_reading(self):
        for response in [initialized({"projectName": "Elsewhere"}), initialized(_meta={}),
                         initialized({"projectDirectory": "//remote/other/District/"}),
                         initialized({"projectFile": str(client.PROJECT.with_name("Other.uproject"))}),
                         initialized({"processId": PID+1}), initialized(capabilities={})]:
            self.responses = [response, http(202)]
            with self.assertRaises(client.SelectionError):
                client.selection(pid=PID)
            self.assertEqual(self.wires[-1].request()[0], "DELETE /mcp HTTP/1.1")

    def test_reject_malformed_resources_and_close(self):
        for response in [selection(uri="unreal://different"), selection(actors=[1]),
                         selection(actors=["bad\nname"]), selection(actors=["//server/share"]), selection(revision=True),
                         selection(text='{"revision":0,"actors":[],"actors":[]}'),
                         selection(text="null"), selection(mimeType="text/html"),
                         http(200, envelope("selection", {"contents": []})),
                         http(200, {"id": "selection", "jsonrpc": "2.0", "error": {"code": -32002}}),
                         http(200, mime="text/event-stream"), http(404), http(503)]:
            self.replies(response)
            with self.assertRaises(client.SelectionError):
                client.selection()
            self.assertEqual(self.wires[-1].request()[0], "DELETE /mcp HTTP/1.1")

    def test_partial_response_and_expired_session(self):
        self.replies(selection()[:-8])
        with self.assertRaisesRegex(client.SelectionError, "Incomplete"):
            client.selection()
        self.responses = [initialized(), http(404), http(404)]
        with self.assertRaisesRegex(client.SelectionError, "ready returned HTTP 404"):
            client.selection()
        self.assertEqual(self.wires[-1].request()[0], "DELETE /mcp HTTP/1.1")
        self.assertEqual(self.responses, [])

    def test_size_bound_even_without_content_length(self):
        for length in (False, True):
            self.replies(http(200, b" " * (client.MAX_BODY + 1), length=length))
            with self.assertRaisesRegex(client.SelectionError, "too large"):
                client.selection()

    def test_elapsed_time_bound(self):
        self.responses = [initialized()]
        with patch("time.monotonic", side_effect=[0, 0, 1, client.SECONDS + 1]):
            with self.assertRaisesRegex(client.SelectionError, "timed out"):
                client.selection()
        self.assertEqual(len(self.wires), 1)

    def test_connection_failure_no_stdout_or_untrusted_details(self):
        self.connect.side_effect = ConnectionRefusedError("not for output")
        stdout, stderr = StringIO(), StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            self.assertEqual(client.main([]), 1)
        self.assertEqual(stdout.getvalue(), "")
        self.assertNotIn("not for output", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
