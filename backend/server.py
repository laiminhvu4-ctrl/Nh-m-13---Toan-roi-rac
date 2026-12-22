from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from pathlib import Path

from backend.graph_engine import WaitForGraph
from backend.simulator import build_scenario, suggest_victim

app = FastAPI(title="DeadlockWatch")

current_graph = WaitForGraph()
current_costs = {}
clients: list[WebSocket] = []


def build_payload() -> dict:
    data = current_graph.to_dict()
    cycle = data.get("cycle", [])
    data["victim"] = suggest_victim(cycle, current_costs) if cycle else None
    data["costs"] = current_costs
    return data


async def broadcast() -> None:
    payload = build_payload()
    for ws in list(clients):
        try:
            await ws.send_json(payload)
        except Exception:
            clients.remove(ws)


@app.get("/")
async def index():
    html_path = Path("frontend/index.html")
    return HTMLResponse(html_path.read_text(encoding="utf-8"))


@app.post("/scenario/{name}")
async def load_scenario(name: str):
    global current_graph, current_costs
    current_graph, current_costs = build_scenario(name)
    await broadcast()
    return build_payload()


@app.post("/kill/{node}")
async def kill_node(node: str):
    current_graph.remove_node(node)
    await broadcast()
    return build_payload()


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    clients.append(ws)
    await ws.send_json(build_payload())
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        if ws in clients:
            clients.remove(ws)
