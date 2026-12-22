from collections import deque
from typing import Dict, List, Optional, Set, Tuple


class DistributedCMH:
    """Mô phỏng thuật toán Chandy-Misra-Haas trên đồ thị chờ phân tán (F6)."""

    def __init__(self, wait_for: Dict[str, Set[str]]) -> None:
        self.wait_for = wait_for

    def detect_deadlock_from(self, initiator: str) -> Tuple[bool, List[Tuple[str, str, str]]]:
        """
        Gửi thông điệp probe (initiator, sender, receiver).
        Trả về (has_deadlock, trace_probes).
        """
        trace: List[Tuple[str, str, str]] = []
        visited: Set[Tuple[str, str]] = set()
        q = deque()

        for target in sorted(self.wait_for.get(initiator, ())):
            q.append((initiator, initiator, target))

        while q:
            init, sender, receiver = q.popleft()
            trace.append((init, sender, receiver))
            if receiver == init:
                return True, trace
            if (sender, receiver) in visited:
                continue
            visited.add((sender, receiver))
            for nxt in sorted(self.wait_for.get(receiver, ())):
                q.append((init, receiver, nxt))

        return False, trace
