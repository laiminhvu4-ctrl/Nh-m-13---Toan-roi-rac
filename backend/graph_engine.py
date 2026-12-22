from collections import defaultdict
from typing import Dict, List, Optional, Set, Tuple


class WaitForGraph:
    """Đồ thị chờ W trên tập tiến trình/giao dịch."""

    def __init__(self) -> None:
        # adj[u] = tập các v sao cho u đang chờ v
        self.adj: Dict[str, Set[str]] = defaultdict(set)
        # Lưu lý do/tài nguyên gây ra cạnh (u, v) để phục vụ báo cáo F3
        self.edge_meta: Dict[Tuple[str, str], str] = {}

    def add_wait(self, waiter: str, holder: str, resource: str = "") -> None:
        """Thêm cạnh waiter -> holder (waiter đang chờ khóa do holder giữ)."""
        if waiter == holder:
            # Tự chờ chính mình cũng là vòng lặp độ dài 1
            self.adj[waiter].add(holder)
            self.edge_meta[(waiter, holder)] = resource
            return
        self.adj[waiter].add(holder)
        self.edge_meta[(waiter, holder)] = resource

    def remove_wait(self, waiter: str, holder: str) -> None:
        """Xóa cạnh khi đã cấp khóa hoặc hủy giao dịch."""
        self.adj[waiter].discard(holder)
        self.edge_meta.pop((waiter, holder), None)
        if not self.adj[waiter]:
            self.adj.pop(waiter, None)

    def remove_node(self, node: str) -> None:
        """Xóa hẳn một tiến trình/giao dịch (ví dụ sau khi chọn làm nạn nhân hủy)."""
        self.adj.pop(node, None)
        for u in list(self.adj.keys()):
            self.adj[u].discard(node)
            self.edge_meta.pop((u, node), None)
            if not self.adj[u]:
                self.adj.pop(u, None)
        for k in [key for key in self.edge_meta if key[0] == node or key[1] == node]:
            self.edge_meta.pop(k, None)

    def all_nodes(self) -> List[str]:
        nodes: Set[str] = set(self.adj.keys())
        for targets in self.adj.values():
            nodes.update(targets)
        return sorted(nodes)

    def find_cycle_dfs_3_color(self) -> Optional[List[str]]:
        """
        Duyệt DFS 3 màu:
        0 = chưa thăm, 1 = đang thăm (trên stack), 2 = đã hoàn tất.
        Trả về danh sách chu trình dạng ['T1', 'T2', 'T3', 'T1'], hoặc None.
        """
        color: Dict[str, int] = {}
        parent: Dict[str, str] = {}

        def dfs(u: str) -> Optional[List[str]]:
            color[u] = 1
            for v in sorted(self.adj.get(u, ())):
                state = color.get(v, 0)
                if state == 1:
                    cycle = [v]
                    curr = u
                    while curr != v and curr in parent:
                        cycle.append(curr)
                        curr = parent[curr]
                    cycle.append(v)
                    cycle.reverse()
                    return cycle
                if state == 0:
                    parent[v] = u
                    found = dfs(v)
                    if found:
                        return found
            color[u] = 2
            return None

        for node in self.all_nodes():
            if color.get(node, 0) == 0:
                cycle = dfs(node)
                if cycle:
                    return cycle
        return None

    def tarjan_scc(self) -> List[List[str]]:
        """Tìm các thành phần liên thông mạnh (SCC) bằng thuật toán Tarjan."""
        index = 0
        indices: Dict[str, int] = {}
        lowlink: Dict[str, int] = {}
        stack: List[str] = []
        on_stack: Set[str] = set()
        sccs: List[List[str]] = []

        def strongconnect(v: str) -> None:
            nonlocal index
            indices[v] = index
            lowlink[v] = index
            index += 1
            stack.append(v)
            on_stack.add(v)

            for w in sorted(self.adj.get(v, ())):
                if w not in indices:
                    strongconnect(w)
                    lowlink[v] = min(lowlink[v], lowlink[w])
                elif w in on_stack:
                    lowlink[v] = min(lowlink[v], indices[w])

            if lowlink[v] == indices[v]:
                component: List[str] = []
                while True:
                    w = stack.pop()
                    on_stack.remove(w)
                    component.append(w)
                    if w == v:
                        break
                sccs.append(sorted(component))

        for node in self.all_nodes():
            if node not in indices:
                strongconnect(node)
        return sccs

    def deadlock_sccs(self) -> List[List[str]]:
        """Lọc các SCC không tầm thường (có thể chứa bế tắc)."""
        result: List[List[str]] = []
        for comp in self.tarjan_scc():
            if len(comp) > 1:
                result.append(comp)
            elif len(comp) == 1:
                node = comp[0]
                if node in self.adj.get(node, ()):
                    result.append(comp)
        return result

    def to_dict(self) -> dict:
        cycle = self.find_cycle_dfs_3_color() or []
        cycle_edges = set()
        for i in range(len(cycle) - 1):
            cycle_edges.add((cycle[i], cycle[i + 1]))

        edges = []
        for u in self.all_nodes():
            for v in sorted(self.adj.get(u, ())):
                edges.append(
                    {
                        "from": u,
                        "to": v,
                        "resource": self.edge_meta.get((u, v), ""),
                        "in_cycle": (u, v) in cycle_edges,
                    }
                )

        return {
            "nodes": self.all_nodes(),
            "edges": edges,
            "cycle": cycle,
            "deadlock_sccs": self.deadlock_sccs(),
        }


if __name__ == "__main__":
    g = WaitForGraph()

    # Kịch bản 1: Không bế tắc
    g.add_wait("T1", "T2", "lock_A")
    g.add_wait("T2", "T3", "lock_B")
    print("Kịch bản 1 - Chu trình:", g.find_cycle_dfs_3_color())

    # Kịch bản 2: Tạo chu trình T3 -> T1
    g.add_wait("T3", "T1", "lock_C")
    print("Kịch bản 2 - Snapshot:", g.to_dict())

    # Kịch bản 3: Phá bế tắc bằng cách hủy T2
    g.remove_node("T2")
    print("Kịch bản 3 - Sau khi hủy T2:", g.find_cycle_dfs_3_color())
