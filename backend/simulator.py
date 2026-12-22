from typing import Dict, List, Tuple
from backend.graph_engine import WaitForGraph


def build_scenario(name: str) -> Tuple[WaitForGraph, Dict[str, int]]:
    """
    Trả về (WaitForGraph, costs) với costs là chi phí hủy từng tiến trình (phục vụ F3).
    """
    g = WaitForGraph()
    costs: Dict[str, int] = {}

    if name == "two_way_transfer":
        g.add_wait("T1", "T2", "Account_B")
        g.add_wait("T2", "T1", "Account_A")
        costs = {"T1": 2, "T2": 5}

    elif name == "five_philosophers":
        for i in range(5):
            curr = f"P{i}"
            nxt = f"P{(i + 1) % 5}"
            g.add_wait(curr, nxt, f"Fork_{(i + 1) % 5}")
            costs[curr] = i + 1

    elif name == "three_cycle":
        g.add_wait("T1", "T2", "Lock_B")
        g.add_wait("T2", "T3", "Lock_C")
        g.add_wait("T3", "T1", "Lock_A")
        costs = {"T1": 10, "T2": 3, "T3": 7}

    elif name == "safe_chain":
        g.add_wait("T1", "T2", "Lock_B")
        g.add_wait("T2", "T3", "Lock_C")
        costs = {"T1": 2, "T2": 2, "T3": 2}

    return g, costs


def suggest_victim(cycle: List[str], costs: Dict[str, int]) -> str:
    """Chọn nạn nhân cần hủy theo chi phí nhỏ nhất (F3)."""
    if not cycle:
        return ""
    unique_nodes = set(cycle)
    return min(unique_nodes, key=lambda n: costs.get(n, 1))
