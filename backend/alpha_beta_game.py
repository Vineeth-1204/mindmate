"""
Module: Alpha-Beta Interrupt-Timing Game (Unit III)
Implements:
- 3-Ply Game Tree Modeling: Focus-Agent (MIN player) vs Wellness-Agent (MAX player)
- Utility Function: Wellness Gain vs. Productivity Loss
- Minimax Algorithm with Alpha-Beta (α-β) Pruning
"""

from typing import Tuple, Dict, Any, List, Optional
import math

class GameNode:
    """Represents a node in the interrupt timing game tree."""
    def __init__(self, focus_score: float, stress_level: float, urgency: float, time_elapsed: int, is_max_player: bool, depth: int):
        self.focus_score = focus_score          # 0.0 (unfocused) to 10.0 (deep focus)
        self.stress_level = stress_level        # 0.0 (relaxed) to 10.0 (overwhelmed)
        self.urgency = urgency                  # 0.0 to 5.0 urgency multiplier
        self.time_elapsed = time_elapsed        # Minutes waited so far (0, 10, 20)
        self.is_max_player = is_max_player      # True for Wellness Agent (MAX), False for Focus Agent (MIN)
        self.depth = depth

    def evaluate_utility(self) -> float:
        """
        Utility Function:
        Utility = Wellness Gain - Productivity Penalty
        """
        # Delay increases accumulated stress, so intervening later yields higher wellness gain if stress was high,
        # but high focus score makes early interruption costly for productivity.
        effective_stress = self.stress_level + (self.time_elapsed * 0.2)
        wellness_gain = effective_stress * (1.0 + 0.2 * self.urgency)
        
        # Interrupting during high focus causes high productivity loss; loss decays as wait time increases
        productivity_loss = self.focus_score * (8.0 / (1.0 + 0.1 * self.time_elapsed))
        
        return round(wellness_gain - productivity_loss, 2)

    def get_children(self) -> List[Tuple[str, 'GameNode']]:
        """Generates child state nodes for actions: InterruptNow, Wait10Min, Wait20Min."""
        actions = [("InterruptNow", 0), ("Wait10Min", 10), ("Wait20Min", 20)]
        children = []

        for action_name, delta_t in actions:
            next_focus = max(0.0, self.focus_score - (delta_t * 0.15))  # Focus naturally decays over time
            next_stress = min(10.0, self.stress_level + (delta_t * 0.1)) # Stress slightly accumulates over time
            next_node = GameNode(
                focus_score=next_focus,
                stress_level=next_stress,
                urgency=self.urgency,
                time_elapsed=self.time_elapsed + delta_t,
                is_max_player=not self.is_max_player,
                depth=self.depth + 1
            )
            children.append((action_name, next_node))

        return children


class AlphaBetaInterruptGame:
    def __init__(self, max_depth: int = 3):
        self.max_depth = max_depth
        self.nodes_evaluated = 0
        self.branches_pruned = 0

    def minimax_alpha_beta(
        self, node: GameNode, alpha: float, beta: float
    ) -> Tuple[float, Optional[str]]:
        """
        Unit III: Minimax Algorithm with Alpha-Beta (α-β) Pruning
        Returns (utility_score, best_action_at_root).
        """
        self.nodes_evaluated += 1

        # Terminal state test (max depth reached)
        if node.depth >= self.max_depth:
            return node.evaluate_utility(), None

        best_action = None

        if node.is_max_player:
            max_eval = -math.inf
            for action_name, child in node.get_children():
                eval_score, _ = self.minimax_alpha_beta(child, alpha, beta)
                if eval_score > max_eval:
                    max_eval = eval_score
                    best_action = action_name

                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    self.branches_pruned += 1
                    break  # β-cutoff (pruning)

            return max_eval, best_action

        else:
            min_eval = math.inf
            for action_name, child in node.get_children():
                eval_score, _ = self.minimax_alpha_beta(child, alpha, beta)
                if eval_score < min_eval:
                    min_eval = eval_score
                    best_action = action_name

                beta = min(beta, eval_score)
                if beta <= alpha:
                    self.branches_pruned += 1
                    break  # α-cutoff (pruning)

            return min_eval, best_action

    def decide_interrupt_timing(self, focus_score: float, stress_level: float, urgency: float) -> Dict[str, Any]:
        """Runs Alpha-Beta decision algorithm for root state."""
        self.nodes_evaluated = 0
        self.branches_pruned = 0

        root = GameNode(
            focus_score=focus_score,
            stress_level=stress_level,
            urgency=urgency,
            time_elapsed=0,
            is_max_player=True,  # Wellness Agent starts (MAX)
            depth=0
        )

        utility, best_action = self.minimax_alpha_beta(root, -math.inf, math.inf)

        return {
            "best_action": best_action or "InterruptNow",
            "utility_score": utility,
            "nodes_evaluated": self.nodes_evaluated,
            "branches_pruned": self.branches_pruned,
            "max_depth": self.max_depth
        }
