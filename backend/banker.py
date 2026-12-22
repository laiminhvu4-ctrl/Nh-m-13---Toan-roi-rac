from copy import deepcopy
from typing import Dict, List, Optional, Tuple


class BankersAlgorithm:
    """Thuật toán Banker kiểm tra trạng thái an toàn và tránh bế tắc (F5)."""

    def __init__(
        self,
        processes: List[str],
        resources: List[str],
        available: List[int],
        max_demand: Dict[str, List[int]],
        allocation: Optional[Dict[str, List[int]]] = None,
    ) -> None:
        self.processes = list(processes)
        self.resources = list(resources)
        self.num_resources = len(resources)

        self.available = list(available)
        self.max_demand: Dict[str, List[int]] = {
            p: list(max_demand[p]) for p in self.processes
        }
        if allocation is None:
            self.allocation = {
                p: [0] * self.num_resources for p in self.processes
            }
        else:
            self.allocation = {
                p: list(allocation[p]) for p in self.processes
            }

        self._validate()

    def _validate(self) -> None:
        if len(self.available) != self.num_resources:
            raise ValueError("Độ dài available không khớp số loại tài nguyên.")
        for p in self.processes:
            if len(self.max_demand[p]) != self.num_resources:
                raise ValueError(f"max_demand của {p} sai kích thước.")
            if len(self.allocation[p]) != self.num_resources:
                raise ValueError(f"allocation của {p} sai kích thước.")
            for r in range(self.num_resources):
                if self.allocation[p][r] > self.max_demand[p][r]:
                    raise ValueError(
                        f"{p} đang giữ vượt max ở tài nguyên {self.resources[r]}."
                    )

    def need(self) -> Dict[str, List[int]]:
        """Tính ma trận Need = Max - Allocation."""
        return {
            p: [
                self.max_demand[p][r] - self.allocation[p][r]
                for r in range(self.num_resources)
            ]
            for p in self.processes
        }

    def is_safe_state(
        self,
        available: Optional[List[int]] = None,
        allocation: Optional[Dict[str, List[int]]] = None,
    ) -> Tuple[bool, List[str]]:
        """
        Kiểm tra trạng thái an toàn.
        Trả về (is_safe, safe_sequence).
        """
        work = list(self.available if available is None else available)
        alloc = (
            {p: list(v) for p, v in self.allocation.items()}
            if allocation is None
            else {p: list(v) for p, v in allocation.items()}
        )
        need_map = {
            p: [
                self.max_demand[p][r] - alloc[p][r]
                for r in range(self.num_resources)
            ]
            for p in self.processes
        }

        finish = {p: False for p in self.processes}
        safe_seq: List[str] = []

        while len(safe_seq) < len(self.processes):
            progressed = False
            for p in self.processes:
                if finish[p]:
                    continue
                if all(need_map[p][r] <= work[r] for r in range(self.num_resources)):
                    for r in range(self.num_resources):
                        work[r] += alloc[p][r]
                    finish[p] = True
                    safe_seq.append(p)
                    progressed = True
            if not progressed:
                return False, []

        return True, safe_seq

    def request_resources(self, process: str, request: List[int]) -> Tuple[bool, str, List[str]]:
        """
        Xử lý yêu cầu cấp phát tài nguyên cho tiến trình.
        Trả về (granted, reason, safe_sequence).
        """
        if process not in self.max_demand:
            return False, f"Không tồn tại tiến trình {process}", []
        if len(request) != self.num_resources:
            return False, "Kích thước request không khớp số tài nguyên", []

        need_p = self.need()[process]

        for r in range(self.num_resources):
            if request[r] < 0:
                return False, "Yêu cầu tài nguyên không được âm", []
            if request[r] > need_p[r]:
                return False, f"Vượt quá nhu cầu tối đa còn lại (Need) của {process}", []
            if request[r] > self.available[r]:
                return False, "Hoãn: chưa đủ tài nguyên khả dụng (Available)", []

        # Thử cấp phát tạm thời
        old_avail = deepcopy(self.available)
        old_alloc = deepcopy(self.allocation)

        for r in range(self.num_resources):
            self.available[r] -= request[r]
            self.allocation[process][r] += request[r]

        safe, seq = self.is_safe_state()
        if safe:
            return True, "Cấp phát thành công (trạng thái an toàn)", seq

        # Không an toàn -> hoàn tác (hoãn yêu cầu)
        self.available = old_avail
        self.allocation = old_alloc
        return False, "Hoãn yêu cầu: cấp phát sẽ đưa hệ vào trạng thái không an toàn", []

    def release_resources(self, process: str, release: List[int]) -> None:
        """Trả lại tài nguyên khi tiến trình hoàn thành hoặc bị hủy."""
        for r in range(self.num_resources):
            qty = min(release[r], self.allocation[process][r])
            self.allocation[process][r] -= qty
            self.available[r] += qty


if __name__ == "__main__":
    processes = ["P0", "P1", "P2", "P3"]
    resources = ["R0", "R1", "R2"]
    available = [3, 3, 2]
    max_demand = {
        "P0": [7, 5, 3],
        "P1": [3, 2, 2],
        "P2": [9, 0, 2],
        "P3": [2, 2, 2],
    }
    allocation = {
        "P0": [0, 1, 0],
        "P1": [2, 0, 0],
        "P2": [3, 0, 2],
        "P3": [2, 1, 1],
    }

    banker = BankersAlgorithm(processes, resources, available, max_demand, allocation)
    safe, seq = banker.is_safe_state()
    print("Trạng thái ban đầu an toàn:", safe, "| Chuỗi an toàn:", seq)

    # P1 xin thêm [1, 0, 2] -> hợp lệ và vẫn an toàn
    ok, msg, seq = banker.request_resources("P1", [1, 0, 2])
    print("Yêu cầu P1 [1,0,2]:", ok, "-", msg, "| Seq:", seq)

    # P0 xin [0, 2, 0] -> dễ dẫn tới không an toàn tùy trạng thái
    ok2, msg2, seq2 = banker.request_resources("P0", [0, 2, 0])
    print("Yêu cầu P0 [0,2,0]:", ok2, "-", msg2, "| Seq:", seq2)
