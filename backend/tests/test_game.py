import pytest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from alpha_beta_game import AlphaBetaInterruptGame

def test_alpha_beta_pruning():
    game = AlphaBetaInterruptGame(max_depth=3)
    result = game.decide_interrupt_timing(focus_score=8.0, stress_level=7.0, urgency=3.0)
    
    assert "best_action" in result
    assert result["best_action"] in ["InterruptNow", "Wait10Min", "Wait20Min"]
    assert result["nodes_evaluated"] > 0
    assert result["branches_pruned"] >= 0
