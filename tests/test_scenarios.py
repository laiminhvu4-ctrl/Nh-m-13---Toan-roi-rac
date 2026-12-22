from backend.simulator import build_scenario, suggest_victim
from backend.static_analyzer import analyze_lock_order
from backend.distributed_cmh import DistributedCMH


def run_all_tests():
    # N1: Kiểm thử 4 kịch bản
    for name, expect_deadlock in [
        ("two_way_transfer", True),
        ("five_philosophers", True),
        ("three_cycle", True),
        ("safe_chain", False),
    ]:
        g, costs = build_scenario(name)
        cycle = g.find_cycle_dfs_3_color()
        assert (cycle is not None) == expect_deadlock, f"Sai ở kịch bản {name}"
        if expect_deadlock:
            v = suggest_victim(cycle, costs)
            g.remove_node(v)
            print(f"[PASS] {name}: cycle={cycle} -> đề xuất hủy {v}")
        else:
            print(f"[PASS] {name}: không bế tắc")

    # F4: Phân tích tĩnh
    sample = """
def f1():
    with lock_A:
        with lock_B:
            pass
def f2():
    with lock_B:
        with lock_A:
            pass
"""
    conflicts = analyze_lock_order(sample)
    assert ("lock_A", "lock_B") in conflicts
    print(f"[PASS] F4 Static Analysis: phát hiện xung đột thứ tự {conflicts}")

    # F6: Chandy-Misra-Haas
    cmh = DistributedCMH({"P1": {"P2"}, "P2": {"P3"}, "P3": {"P1"}})
    has_dl, trace = cmh.detect_deadlock_from("P1")
    assert has_dl is True
    print(f"[PASS] F6 CMH: phát hiện bế tắc với {len(trace)} thông điệp probe")


if __name__ == "__main__":
    run_all_tests()