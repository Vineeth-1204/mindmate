import pytest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from csp_scheduler import CSPScheduler

def test_csp_solver():
    scheduler = CSPScheduler()
    solution, metrics = scheduler.solve(dnd_slots=["12:00", "12:30"], urgency=True)
    
    assert solution is not None
    assert metrics["ac3_success"] is True
    # DND constraint check
    assert solution["Slot_12:00"] in ["Work", "None"]
    assert solution["Slot_12:30"] in ["Work", "None"]
    
    # Check max consecutive work slots constraint
    consecutive_work = 0
    for slot, act in solution.items():
        if act == "Work":
            consecutive_work += 1
            assert consecutive_work <= 3
        else:
            consecutive_work = 0
