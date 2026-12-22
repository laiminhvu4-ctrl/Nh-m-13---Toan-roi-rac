import threading
import traceback
from typing import Callable, Dict, Optional


class TrackedLock:
    """Lớp bọc threading.Lock ghi nhận sự kiện xin/nhận/trả khóa (F1)."""

    def __init__(
        self,
        name: str,
        on_event: Optional[Callable[[dict], None]] = None,
    ) -> None:
        self.name = name
        self._lock = threading.Lock()
        self.owner: Optional[str] = None
        self.on_event = on_event

    def _emit(self, event_type: str, thread_name: str, stack: str = "") -> None:
        if self.on_event:
            self.on_event(
                {
                    "type": event_type,
                    "thread": thread_name,
                    "resource": self.name,
                    "owner": self.owner,
                    "stack": stack,
                }
            )

    def acquire(self, blocking: bool = True, timeout: float = -1) -> bool:
        tname = threading.current_thread().name
        stack = "".join(traceback.format_stack(limit=4)[:-1])
        self._emit("request", tname, stack)
        acquired = self._lock.acquire(blocking, timeout)
        if acquired:
            self.owner = tname
            self._emit("acquire", tname, stack)
        return acquired

    def release(self) -> None:
        tname = threading.current_thread().name
        self.owner = None
        self._lock.release()
        self._emit("release", tname)

    def __enter__(self):
        self.acquire()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.release()
