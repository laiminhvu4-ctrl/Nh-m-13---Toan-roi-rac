import ast
from collections import defaultdict
from typing import Dict, List, Set, Tuple


def analyze_lock_order(source_code: str) -> List[Tuple[str, str]]:
    """
    Quét mã nguồn Python tìm thứ tự xin khóa lồng nhau:
    Trả về danh sách các cặp khóa có nguy cơ đảo thứ tự (ví dụ ('lock_A', 'lock_B')).
    """
    tree = ast.parse(source_code)
    order_graph: Dict[str, Set[str]] = defaultdict(set)

    class LockVisitor(ast.NodeVisitor):
        def __init__(self) -> None:
            self.stack: List[str] = []

        def _extract_lock_name(self, node: ast.AST) -> str:
            if isinstance(node, ast.Name):
                return node.id
            if isinstance(node, ast.Attribute):
                return node.attr
            return ""

        def visit_With(self, node: ast.With) -> None:
            pushed = []
            for item in node.items:
                name = self._extract_lock_name(item.context_expr)
                if name:
                    for prev in self.stack:
                        if prev != name:
                            order_graph[prev].add(name)
                    self.stack.append(name)
                    pushed.append(name)
            self.generic_visit(node)
            for _ in pushed:
                self.stack.pop()

    LockVisitor().visit(tree)

    conflicts: List[Tuple[str, str]] = []
    seen = set()
    for a, nexts in order_graph.items():
        for b in nexts:
            if a in order_graph.get(b, set()):
                pair = tuple(sorted((a, b)))
                if pair not in seen:
                    seen.add(pair)
                    conflicts.append(pair)
    return conflicts
