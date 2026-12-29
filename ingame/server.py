"""Answers the in-game mod with the rules of my agent (picks.py), for every screen outside of fights.

Request:  int32 id, int32 length, JSON (what is on the screen, see AgentView.cs in the mod).   Reply: int32 length, JSON.
"""
import argparse
import json
import socket
import struct
import sys
import threading
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import picks  # noqa: E402
from engine.run import Run, best_way  # noqa: E402

TITLE = "我的 agent（第七版）"
NO_RULE = -10**5        # options at or below this are never suggested (potions are only for fights)


def why_selected(seen):
    """The words that Run.select_points looks for. The game says itself what the selected card is for."""
    why = seen["why"]
    if any(word in why for word in ("TO_REMOVE", "TO_TRANSFORM", "REMOVAL", "ForRemoval", "ForTransformation")):
        return ["REMOVAL"]
    if any(word in why for word in ("ForRewards", "ChooseACard", "GORGE", "SHARE_KNOWLEDGE")):
        return ["CARDS"]
    return []


def advise(seen):
    """Points for every option, exactly as in the simulated runs (engine/run.py), then the best ones first."""
    run = Run.__new__(Run)                       # only its rules, without starting the simulator
    run.boss, run.elites = seen["boss"], 0
    rooms = {(row, col): (room, following) for row, col, room, following in seen["map"]}
    options, last = seen["choices"], why_selected(seen)
    points = [run.points(option, seen, rooms, last) for option in options]
    order = sorted((i for i in range(len(options)) if points[i] > NO_RULE), key=lambda i: -points[i])
    if not order:
        return {"best": 0, "groups": [], "message": "status.no_rule"}
    kinds = {options[i][0] for i in order}
    best = points[order[0]]
    answer = {"best": order[0], "groups": []}
    event = next((option[1].partition(".pages.")[0] for option in options if option[0] == "event"), None)
    if kinds & {"bundle", "cell"} or (event and event != "NEOW" and event not in picks.EVENTS and len(order) > 1):
        return {**answer, "message": "status.no_rule"}
    if len(order) > 1 and points[order[-1]] == best and kinds != {"select"}:
        return {**answer, "message": "status.equal"}
    if kinds & {"card_reward", "map"}:           # here the points say how close the options are
        low, high = min(0, points[order[-1]]), max(1, best)
        answer["groups"] = [{"index": i, "probability": max(0.02, (points[i] - low) / (high - low)), "label": f"{points[i]:g} 分"} for i in order]
    else:                                        # otherwise only the first choice means something
        names = lambda i: options[i][:3]
        equal = [i for i in order if points[i] == best and (i == order[0] or names(i) != names(order[0]))]
        answer["groups"] = [{"index": i, "probability": 1, "label": ""} for i in equal]
    return answer


def receive(conn, size):
    data = bytearray()
    while len(data) < size:
        part = conn.recv(size - len(data))
        if not part:
            raise ConnectionError("closed")
        data += part
    return bytes(data)


def serve(conn):
    with conn:
        conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        try:
            while True:
                number, size = struct.unpack("<ii", receive(conn, 8))
                if not 0 < size < 16 << 20:
                    raise ConnectionError("bad size")
                seen = json.loads(receive(conn, size))
                try:
                    answer = advise(seen)
                except Exception:                # a screen the rules do not know must not stop the service
                    traceback.print_exc()
                    answer = {"best": 0, "groups": [], "message": "status.no_rule"}
                body = json.dumps({"id": number, "title": TITLE, **answer}).encode()
                conn.sendall(struct.pack("<i", len(body)) + body)
        except (ConnectionError, OSError):
            print("game disconnected", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--port", type=int, default=47812)
    a = ap.parse_args()
    with socket.create_server(("127.0.0.1", a.port)) as server:
        print("ready. Keep this window open while you play, close it to stop.", flush=True)
        while True:
            conn, _ = server.accept()
            print("game connected", flush=True)
            threading.Thread(target=serve, args=(conn,), daemon=True).start()
