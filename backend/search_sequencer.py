"""
Module: Search-Based Intervention Sequencer & Local Optimizer (Units I & II)
Implements:
- Uninformed Search: Breadth-First Search (BFS), Uniform-Cost Search (UCS)
- Informed Search: A* Search with admissible heuristic h(n) = current_stress_level
- Local Search: Hill-Climbing Schedule Optimizer for schedule wellness maximization
"""

from dataclasses import dataclass
from typing import List, Tuple, Dict, Optional, Any, Set
import heapq
from collections import deque

@dataclass(frozen=True)
class WellnessState:
    stress_level: int       # 0 (relaxed) to 10 (extreme stress)
    fatigue_level: int      # 0 (fresh) to 10 (exhausted)
    time_available: int     # Minutes remaining for interventions

    def __lt__(self, other: 'WellnessState') -> bool:
        return (self.stress_level, self.fatigue_level) < (other.stress_level, other.fatigue_level)


class InterventionProblem:
    def __init__(self, initial_state: WellnessState, target_max_stress: int = 3):
        self.initial_state = initial_state
        self.target_max_stress = target_max_stress
        self.actions = ["Breathe", "Stretch", "TakeBreak", "Ignore"]

    def result(self, state: WellnessState, action: str) -> WellnessState:
        """State transition function."""
        s = state.stress_level
        f = state.fatigue_level
        t = state.time_available

        if action == "Breathe":
            return WellnessState(max(0, s - 4), max(0, f - 1), max(0, t - 5))
        elif action == "Stretch":
            return WellnessState(max(0, s - 2), max(0, f - 3), max(0, t - 5))
        elif action == "TakeBreak":
            return WellnessState(max(0, s - 3), max(0, f - 4), max(0, t - 15))
        elif action == "Ignore":
            return WellnessState(min(10, s + 1), min(10, f + 1), max(0, t - 10))
        return state

    def step_cost(self, action: str) -> int:
        """Cost of performing an action (in minutes spent)."""
        costs = {"Breathe": 5, "Stretch": 5, "TakeBreak": 15, "Ignore": 10}
        return costs.get(action, 5)

    def is_goal(self, state: WellnessState) -> bool:
        return state.stress_level <= self.target_max_stress

    def heuristic(self, state: WellnessState) -> float:
        """Admissible & Consistent Heuristic h(n) for A*: h(n) = current_stress_level"""
        return float(state.stress_level)


class SearchSequencer:
    @staticmethod
    def bfs(problem: InterventionProblem) -> Tuple[Optional[List[str]], int, Dict[str, Any]]:
        """
        Unit I: Breadth-First Search (BFS)
        Explores state space level-by-level using a FIFO queue.
        Returns (action_sequence, total_cost, search_stats).
        """
        initial_node = (problem.initial_state, [], 0)  # (state, path, cost)
        queue = deque([initial_node])
        visited: Set[WellnessState] = {problem.initial_state}
        nodes_explored = 0

        while queue:
            state, path, cost = queue.popleft()
            nodes_explored += 1

            if problem.is_goal(state):
                return path, cost, {"nodes_explored": nodes_explored, "algorithm": "BFS"}

            if state.time_available <= 0:
                continue

            for action in problem.actions:
                next_state = problem.result(state, action)
                if next_state not in visited:
                    visited.add(next_state)
                    step_c = problem.step_cost(action)
                    queue.append((next_state, path + [action], cost + step_c))

        return None, 0, {"nodes_explored": nodes_explored, "algorithm": "BFS"}

    @staticmethod
    def ucs(problem: InterventionProblem) -> Tuple[Optional[List[str]], int, Dict[str, Any]]:
        """
        Unit I: Uniform-Cost Search (UCS)
        Explores states in order of cumulative path cost g(n).
        Returns (action_sequence, total_cost, search_stats).
        """
        # Priority Queue elements: (g_cost, state, path)
        pq = [(0, problem.initial_state, [])]
        visited: Dict[WellnessState, int] = {problem.initial_state: 0}
        nodes_explored = 0

        while pq:
            cost, state, path = heapq.heappop(pq)
            nodes_explored += 1

            if problem.is_goal(state):
                return path, cost, {"nodes_explored": nodes_explored, "algorithm": "UCS"}

            if state.time_available <= 0:
                continue

            for action in problem.actions:
                next_state = problem.result(state, action)
                next_cost = cost + problem.step_cost(action)

                if next_state not in visited or next_cost < visited[next_state]:
                    visited[next_state] = next_cost
                    heapq.heappush(pq, (next_cost, next_state, path + [action]))

        return None, 0, {"nodes_explored": nodes_explored, "algorithm": "UCS"}

    @staticmethod
    def a_star(problem: InterventionProblem) -> Tuple[Optional[List[str]], float, Dict[str, Any]]:
        """
        Unit II: A* Search Algorithm
        Evaluates f(n) = g(n) + h(n) using admissible heuristic h(n) = stress_level.
        Returns (action_sequence, total_cost, search_stats).
        """
        # Priority Queue elements: (f_score, g_cost, state, path)
        start_h = problem.heuristic(problem.initial_state)
        pq = [(start_h, 0, problem.initial_state, [])]
        visited: Dict[WellnessState, float] = {problem.initial_state: 0}
        nodes_explored = 0

        while pq:
            f_score, g_cost, state, path = heapq.heappop(pq)
            nodes_explored += 1

            if problem.is_goal(state):
                return path, g_cost, {"nodes_explored": nodes_explored, "algorithm": "A*", "heuristic": "h = stress_level"}

            if state.time_available <= 0:
                continue

            for action in problem.actions:
                next_state = problem.result(state, action)
                step_c = problem.step_cost(action)
                next_g = g_cost + step_c
                next_h = problem.heuristic(next_state)
                next_f = next_g + next_h

                if next_state not in visited or next_g < visited[next_state]:
                    visited[next_state] = next_g
                    heapq.heappush(pq, (next_f, next_g, next_state, path + [action]))

        return None, 0, {"nodes_explored": nodes_explored, "algorithm": "A*"}

    @staticmethod
    def hill_climbing_schedule_optimizer(schedule: Dict[str, str], max_iterations: int = 100) -> Tuple[Dict[str, str], float, List[float]]:
        """
        Unit II: Hill-Climbing Local Search Algorithm
        Optimizes a daily CSP schedule by maximizing a Wellness Score objective function.
        Objective: Balance work productivity and wellness breaks (penalizes consecutive work > 3, rewards breaks).
        """
        def evaluate_wellness_score(sched: Dict[str, str]) -> float:
            score = 100.0
            consecutive_work = 0
            break_count = 0

            for slot, act in sorted(sched.items()):
                if act == "Work":
                    consecutive_work += 1
                    if consecutive_work > 3:
                        score -= 15.0  # Fatigue penalty
                elif act in {"ShortBreak", "Breathing", "Stretch"}:
                    consecutive_work = 0
                    break_count += 1
                    score += 5.0   # Wellness bonus
                else:
                    consecutive_work = 0

            # Penalty for zero breaks or excessive breaks (> 6)
            if break_count == 0:
                score -= 40.0
            elif break_count > 6:
                score -= 10.0

            return max(0.0, score)

        current_schedule = dict(schedule)
        current_score = evaluate_wellness_score(current_schedule)
        score_history = [current_score]
        slots = list(current_schedule.keys())

        for _ in range(max_iterations):
            # Generate neighbors by swapping non-work activities or inserting gentle breaks
            neighbors = []
            for i in range(len(slots) - 1):
                neighbor = dict(current_schedule)
                s1, s2 = slots[i], slots[i+1]
                # Swap neighboring activities
                neighbor[s1], neighbor[s2] = neighbor[s2], neighbor[s1]
                neighbors.append(neighbor)

            # Find best neighbor
            best_neighbor = None
            best_neighbor_score = current_score

            for n in neighbors:
                score = evaluate_wellness_score(n)
                if score > best_neighbor_score:
                    best_neighbor_score = score
                    best_neighbor = n

            # If no neighbor improves score, local maximum reached
            if best_neighbor is None or best_neighbor_score <= current_score:
                break

            current_schedule = best_neighbor
            current_score = best_neighbor_score
            score_history.append(current_score)

        return current_schedule, current_score, score_history
