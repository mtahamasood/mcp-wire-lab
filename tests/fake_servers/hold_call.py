#!/usr/bin/env python3
"""A stdio relay that holds the cancelled call of a tour before it reaches the server.

Usage: hold_call.py <seconds> -- <server command...>

Runs the server command and passes both ways, line by line, what it is given on stdin and what
the server writes. The one frame it holds is the second `tools/call` of the long-running tool
(`trigger-long-running-operation`): the tours make that call twice, the second time to cancel
it after its first progress (C206). That frame reaches the server `seconds` after the relay read
it, so the call's first progress, which the tool sends one step after the request, arrives that
much later than it would. Every other frame passes at once.

It exists for the test that puts the first progress between the tour's default wait
(`NOTE_WAIT`, 5 s) and the longer wait for that call (`CANCEL_FIRST_WAIT`, 7 s).
"""

from __future__ import annotations

import json
import subprocess
import sys
import threading

LONG_RUNNING = "trigger-long-running-operation"


def main() -> int:
    hold = float(sys.argv[1])
    command = sys.argv[sys.argv.index("--") + 1 :]
    server = subprocess.Popen(command, stdin=subprocess.PIPE)
    assert server.stdin is not None
    lock = threading.Lock()
    timers: list[threading.Timer] = []

    def send(line: bytes) -> None:
        with lock:
            try:
                server.stdin.write(line)  # type: ignore[union-attr]
                server.stdin.flush()  # type: ignore[union-attr]
            except (BrokenPipeError, ValueError):
                pass

    def pump() -> None:
        calls = 0
        for line in sys.stdin.buffer:
            try:
                msg = json.loads(line)
            except ValueError:
                msg = None
            held = False
            if (isinstance(msg, dict) and msg.get("method") == "tools/call"
                    and isinstance(msg.get("params"), dict)
                    and msg["params"].get("name") == LONG_RUNNING):
                calls += 1
                held = calls == 2
            if held:
                timer = threading.Timer(hold, send, [line])
                timers.append(timer)
                timer.start()
            else:
                send(line)
        for timer in timers:
            timer.join()
        with lock:
            try:
                server.stdin.close()  # type: ignore[union-attr]
            except OSError:
                pass

    threading.Thread(target=pump, daemon=True).start()
    return server.wait()


if __name__ == "__main__":
    sys.exit(main())
