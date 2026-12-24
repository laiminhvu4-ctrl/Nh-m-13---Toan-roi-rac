from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import HTMLResponse
from pathlib import Path
from pydantic import BaseModel

from backend.graph_engine import WaitForGraph
from backend.simulator import build_scenario, suggest_victim
from backend.static_analyzer import analyze_lock_order
from backend.banker import BankersAlgorithm

app = FastAPI(title="DeadlockWatch", version="1.0.0")
current_graph = WaitForGraph()
current_costs = {}
clients: list[WebSocket] = []


class SourceRequest(BaseModel):
    source: str


class ResourceRequest(BaseModel):
    process: str
    request: list[int]


def build_payload() -> dict:
    data = current_graph.to_dict()
    cycle = data.get("cycle", [])
    data["victim"] = suggest_victim(cycle, current_costs) if cycle else None
    data["costs"] = current_costs
    return data


async def broadcast() -> None:
    payload = build_payload()
    disconnected = []
    for ws in clients:
        try:
            await ws.send_json(payload)
        except Exception:
            disconnected.append(ws)
    for ws in disconnected:
        if ws in clients:
            clients.remove(ws)


@app.get("/", response_class=HTMLResponse)
async def index():
    html_path = Path(__file__).resolve().parent.parent / "frontend" / "index.html"
    return HTMLResponse(html_path.read_text(encoding="utf-8"))


@app.get("/health")
async def health():
    return {"status": "ok", "service": "DeadlockWatch"}


@app.get("/state")
async def state():
    return build_payload()


@app.post("/scenario/{name}")
async def load_scenario(name: str):
    global current_graph, current_costs
    try:
        current_graph, current_costs = build_scenario(name)
    except (KeyError, ValueError):
        raise HTTPException(status_code=404, detail="Kịch bản không tồn tại")
    await broadcast()
    return build_payload()


@app.post("/kill/{node}")
async def kill_node(node: str):
    if node not in current_graph.all_nodes():
        raise HTTPException(status_code=404, detail="Không tìm thấy tiến trình")
    current_graph.remove_node(node)
    current_costs.pop(node, None)
    await broadcast()
    return build_payload()


@app.post("/analyze/locks")
async def analyze_locks(payload: SourceRequest):
    try:
        conflicts = analyze_lock_order(payload.source)
        return {"conflicts": [list(pair) for pair in conflicts], "count": len(conflicts)}
    except SyntaxError as exc:
        raise HTTPException(status_code=400, detail=f"Lỗi cú pháp Python tại dòng {exc.lineno}: {exc.msg}")


@app.get("/banker/demo")
async def banker_demo():
    processes = ["P0", "P1", "P2", "P3", "P4"]
    resources = ["A", "B", "C"]
    available = [3, 3, 2]
    maximum = {"P0":[7,5,3], "P1":[3,2,2], "P2":[9,0,2], "P3":[2,2,2], "P4":[4,3,3]}
    allocation = {"P0":[0,1,0], "P1":[2,0,0], "P2":[3,0,2], "P3":[2,1,1], "P4":[0,0,2]}
    banker = BankersAlgorithm(processes, resources, available, maximum, allocation)
    safe, sequence = banker.is_safe_state()
    return {"safe": safe, "safe_sequence": sequence, "available": available,
            "need": banker.need(), "resources": resources, "processes": processes}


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
