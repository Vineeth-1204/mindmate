import pytest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from search_sequencer import SearchSequencer, InterventionProblem, WellnessState

def test_search_algorithms():
    problem = InterventionProblem(
        initial_state=WellnessState(stress_level=8, fatigue_level=6, time_available=30),
        target_max_stress=3
    )

    bfs_seq, bfs_cost, bfs_stats = SearchSequencer.bfs(problem)
    ucs_seq, ucs_cost, ucs_stats = SearchSequencer.ucs(problem)
    astar_seq, astar_cost, astar_stats = SearchSequencer.a_star(problem)

    assert bfs_seq is not None
    assert ucs_seq is not None
    assert astar_seq is not None
    assert astar_cost <= ucs_cost or len(astar_seq) <= len(ucs_seq)

def test_hill_climbing_optimizer():
    initial_schedule = {
        "Slot_09:00": "Work",
        "Slot_09:30": "Work",
        "Slot_10:00": "Work",
        "Slot_10:30": "Work",
        "Slot_11:00": "Work"
    }
    opt_sched, score, history = SearchSequencer.hill_climbing_schedule_optimizer(initial_schedule)
    assert score >= history[0]
