import pytest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from inference_engine import KnowledgeBase

def test_forward_chaining():
    kb = KnowledgeBase()
    kb.assert_fact("TypingSpeedDrop")
    kb.assert_fact("HighBackspaceRate")
    
    derived = kb.forward_chain()
    assert "Frustrated" in derived
    assert "NeedsBreak" in derived
    assert "RecommendShortBreak" in derived

def test_backward_chaining_proof_tree():
    kb = KnowledgeBase()
    kb.assert_fact("TypingSpeedDrop")
    kb.assert_fact("HighBackspaceRate")
    
    proven, tree = kb.backward_chain("RecommendShortBreak")
    assert proven is True
    assert tree is not None
    assert tree.fact == "RecommendShortBreak"
    
    tree_dict = tree.to_dict()
    assert "fact" in tree_dict
    assert tree_dict["fact"] == "RecommendShortBreak"

def test_resolution_proof():
    kb = KnowledgeBase()
    kb.assert_fact("NegativeCheckIn")
    
    derived = kb.forward_chain()
    assert "Stressed" in derived
    
    proven, trace = kb.prove_by_resolution("Stressed")
    assert proven is True
    assert any("Contradiction Derived" in line for line in trace)
