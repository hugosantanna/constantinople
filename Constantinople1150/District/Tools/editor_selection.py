"""Read selected actor paths from an already-running UE 5.9 editor for this checkout.

    python -B Tools/editor_selection.py [--port 8000] [--pid 12345]

Run from District. Only the editor selection resource is read. This client
does not start the editor, configure MCP, execute tools or open asset files.
The resource identifies actor objects, not mesh names or instance indices.
The project and process checks guard against the wrong editor, not a hostile
local process. Epic's local MCP server has no authentication.
"""
from __future__ import annotations

import argparse
from contextlib import suppress
import http.client
import json
import os
from pathlib import Path
import re
import socket
import sys
import threading
import time


PROJECT = Path(__file__).resolve().parents[1] / "Regia.uproject"
URI = "unreal://editor/selection/actors"
INSTANCE = "com.epicgames.unrealengine/instance"
# UE 5.9 implements this session-based revision alongside the newer stateless one.
VERSION = "2025-11-25"
MAX_BODY = 256 * 1024
SECONDS = 5
MESSAGES = {
    "open": {"jsonrpc": "2.0", "id": "open", "method": "initialize", "params": {
        "protocolVersion": VERSION, "capabilities": {},
        "clientInfo": {"name": "regia-selection", "version": "1.0"}}},
    "ready": {"jsonrpc": "2.0", "method": "notifications/initialized"},
    "selection": {"jsonrpc": "2.0", "id": "selection", "method": "resources/read",
                  "params": {"uri": URI}},
    "close": None,  # HTTP DELETE releases only the session created by initialize.
}


class SelectionError(Exception):
    """A connection or selection that cannot safely be used."""


def _remaining(deadline):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise SelectionError("Editor request timed out.")
    return remaining


def _interrupt(sock):
    # A socket timeout alone only bounds inactivity, not a slow stream.
    with suppress(OSError):
        sock.shutdown(socket.SHUT_RDWR)


def _object(raw):
    def unique(pairs):
        fields = dict(pairs)
        if len(fields) != len(pairs):
            raise SelectionError("Ambiguous JSON from the editor.")
        return fields

    try:
        value = json.loads(raw, object_pairs_hook=unique)
    except (ValueError, RecursionError):
        raise SelectionError("Invalid JSON from the editor.") from None
    if not isinstance(value, dict):
        raise SelectionError("Expected a JSON object from the editor.")
    return value


def _exchange(port, deadline, step, session=None):
    message = MESSAGES[step]
    headers = {"Accept": "application/json, text/event-stream", "Connection": "close"}
    body = None
    if message:
        headers["Content-Type"] = "application/json"
        body = json.dumps(message).encode("utf-8")
    if session:
        headers.update({"Mcp-Session-Id": session, "MCP-Protocol-Version": VERSION})
    # Direct connection to a literal loopback address. No environment proxies,
    # redirects, URL arguments, server-provided destinations or retry loop.
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=_remaining(deadline))
    timer = None
    try:
        connection.connect()
        timer = threading.Timer(_remaining(deadline), _interrupt, (connection.sock,))
        timer.daemon = True
        timer.start()
        connection.request("POST" if message else "DELETE", "/mcp", body, headers)
        with connection.getresponse() as response:
            if response.status != (202 if step in ("ready", "close") else 200):
                raise SelectionError(f"Editor {step} returned HTTP {response.status}.")
            declared = response.length
            if declared is not None and declared > MAX_BODY:
                raise SelectionError("Editor response too large. Select fewer actors.")
            data = response.read(MAX_BODY + 1)
            _remaining(deadline)
            if declared is not None and len(data) != declared:
                raise SelectionError("Incomplete response from the editor.")
            if len(data) > MAX_BODY:
                raise SelectionError("Editor response too large. Select fewer actors.")
            if step in ("ready", "close"):
                return None, None
            if response.headers.get_content_type() != "application/json":
                raise SelectionError("Expected a JSON response from Unreal MCP.")
            token = response.getheader("Mcp-Session-Id")
    finally:
        if timer:
            timer.cancel()
        connection.close()

    reply = _object(data)
    if reply.get("jsonrpc") != "2.0" or reply.get("id") != step:
        raise SelectionError("Mismatched JSON-RPC response.")
    if "error" in reply or not isinstance(reply.get("result"), dict):
        raise SelectionError(f"Unreal MCP could not complete {step}. Check the editor and its selection resource.")
    return reply["result"], token


def _matches(value, expected):
    # Never stat a server-supplied path, including a UNC path.
    return (isinstance(value, str) and os.path.isabs(value)
            and os.path.normcase(os.path.normpath(value)) == os.path.normcase(str(expected)))


def _editor(info, expected_pid):
    metadata = info.get("_meta")
    instance = metadata.get(INSTANCE) if isinstance(metadata, dict) else None
    if not isinstance(instance, dict):
        raise SelectionError("Unreal MCP supplied no project identity. Use the Regia UE 5.9 editor.")
    if (instance.get("projectName") != "Regia"
            or not _matches(instance.get("projectDirectory"), PROJECT.parent)
            or ("projectFile" in instance and not _matches(instance["projectFile"], PROJECT))):
        raise SelectionError("The editor is not running Regia from this checkout. Check --port.")
    pid = instance.get("processId")
    if type(pid) is not int or pid <= 0 or (expected_pid is not None and pid != expected_pid):
        raise SelectionError("Missing or unexpected editor process ID. Check --pid and --port.")
    return pid


def _snapshot(result, pid):
    contents = result.get("contents")
    if not isinstance(contents, list) or len(contents) != 1 or not isinstance(contents[0], dict):
        raise SelectionError("Expected a single selection resource.")
    item = contents[0]
    if (item.get("uri") != URI or item.get("mimeType") != "application/json"
            or not isinstance(item.get("text"), str)):
        raise SelectionError("Unexpected editor selection resource.")
    data = _object(item["text"])
    revision, actors = data.get("revision"), data.get("actors")
    if type(revision) is not int or revision < 0:
        raise SelectionError("Invalid selection revision.")
    if not isinstance(actors, list) or not all(
            isinstance(p, str) and p.startswith("/") and not p.startswith("//")
            and "\\" not in p and p.isprintable() for p in actors):
        raise SelectionError("Invalid selected actor paths.")
    return {"project": "Regia", "pid": pid, "revision": revision, "actors": actors}


def selection(port=8000, pid=None):
    if type(port) is not int or not 1 <= port <= 65535:
        raise SelectionError("Use a port between 1 and 65535.")
    if pid is not None and (type(pid) is not int or pid <= 0):
        raise SelectionError("Use a positive process ID.")
    deadline = time.monotonic() + SECONDS
    info, session = _exchange(port, deadline, "open")
    server = info.get("serverInfo")
    if (not isinstance(server, dict) or server.get("name") != "unreal-mcp"
            or info.get("protocolVersion") != VERSION):
        raise SelectionError("Expected the Unreal MCP server with protocol " + VERSION + ".")
    # UE 5.9 generates a fresh GUID in DigitsLower format for every session.
    if not session or not re.fullmatch("[a-f0-9]{32}", session):
        raise SelectionError("Missing or invalid Unreal MCP session ID.")
    try:
        actual_pid = _editor(info, pid)
        caps = info.get("capabilities")
        if not isinstance(caps, dict) or not isinstance(caps.get("resources"), dict):
            raise SelectionError("Editor does not advertise MCP resources.")
        _exchange(port, deadline, "ready", session)
        result, _ = _exchange(port, deadline, "selection", session)
        return _snapshot(result, actual_pid)
    finally:
        with suppress(OSError, http.client.HTTPException, SelectionError):
            _exchange(port, deadline, "close", session)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--port", type=int, default=8000, help="Local editor MCP port (default 8000)")
    parser.add_argument("--pid", type=int, help="Also require this editor process ID")
    args = parser.parse_args(argv)
    try:
        snapshot = selection(args.port, args.pid)
    except SelectionError as exc:
        print(f"Selection unavailable. {exc}", file=sys.stderr)
        return 1
    except (OSError, http.client.HTTPException):
        print("Cannot read the local editor. Check that Unreal MCP is running on the specified port.",
              file=sys.stderr)
        return 1
    print(json.dumps(snapshot))
    return 0


if __name__ == "__main__":
    sys.exit(main())
