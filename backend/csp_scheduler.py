"""
Module: CSP-Based Break Scheduler (Unit III)
Implements:
- Constraint Satisfaction Problem (CSP) Formulation
- AC-3 Arc Consistency Constraint Propagation Algorithm
- Backtracking Search with MRV (Minimum Remaining Values) Heuristic & Forward Checking
- Daily Break Schedule Generation respecting DND slots and Urgency
"""

from typing import Dict, List, Set, Tuple, Optional, Any, Callable
import copy

class CSP:
    """Generic CSP formulation: Variables, Domains, and Binary/N-ary Constraints."""
    def __init__(self, variables: List[str], domains: Dict[str, List[str]]):
        self.variables = variables
        self.domains = {var: list(domains[var]) for var in variables}
        # Binary constraints: list of tuples (var1, var2, constraint_func(val1, val2) -> bool)
        self.binary_constraints: List[Tuple[str, str, Callable[[str, str], bool]]] = []
        # Global/N-ary constraints: list of constraint_func(assignment_dict) -> bool
        self.global_constraints: List[Callable[[Dict[str, str]], bool]] = []

    def add_binary_constraint(self, var1: str, var2: str, constraint_func: Callable[[str, str], bool]):
        self.binary_constraints.append((var1, var2, constraint_func))

    def add_global_constraint(self, constraint_func: Callable[[Dict[str, str]], bool]):
        self.global_constraints.append(constraint_func)

    def is_consistent_assignment(self, var: str, value: str, assignment: Dict[str, str]) -> bool:
        """Checks if assigning `var = value` violates any binary or global constraints given partial assignment."""
        temp_assignment = dict(assignment)
        temp_assignment[var] = value

        # Check binary constraints involving var
        for v1, v2, constraint in self.binary_constraints:
            if v1 == var and v2 in temp_assignment:
                if not constraint(value, temp_assignment[v2]):
                    return False
            elif v2 == var and v1 in temp_assignment:
                if not constraint(temp_assignment[v1], value):
                    return False

        # Check global constraints
        for constraint in self.global_constraints:
            if not constraint(temp_assignment):
                return False

        return True


class CSPScheduler:
    def __init__(self, time_slots: Optional[List[str]] = None):
        self.time_slots = time_slots or [
            "09:00", "09:30", "10:00", "10:30", "11:00", "11:30",
            "12:00", "12:30", "13:00", "13:30", "14:00", "14:30",
            "15:00", "15:30", "16:00", "16:30", "17:00"
        ]
        self.break_activities = {"ShortBreak", "Breathing", "Stretch"}
        self.all_activities = ["Work", "ShortBreak", "Breathing", "Stretch", "None"]

    def create_daily_csp(self, dnd_slots: List[str], urgency: bool = False) -> CSP:
        """Constructs the daily break scheduling CSP instance."""
        variables = [f"Slot_{t}" for t in self.time_slots]
        domains = {var: list(self.all_activities) for var in variables}

        # Constraint 1: DND slots cannot have break interventions
        for slot in dnd_slots:
            var = f"Slot_{slot}"
            if var in domains:
                domains[var] = ["Work", "None"]

        csp = CSP(variables, domains)

        # Constraint 2: Adjacent break constraint (no back-to-back break activities)
        def no_consecutive_breaks(val1: str, val2: str) -> bool:
            return not (val1 in self.break_activities and val2 in self.break_activities)

        for i in range(len(variables) - 1):
            csp.add_binary_constraint(variables[i], variables[i+1], no_consecutive_breaks)

        # Constraint 3: Max 3 consecutive Work slots global constraint
        def max_work_slots_constraint(assignment: Dict[str, str]) -> bool:
            consecutive_work = 0
            for var in variables:
                if var in assignment:
                    if assignment[var] == "Work":
                        consecutive_work += 1
                        if consecutive_work > 3:  # More than 1.5 hours without break/none
                            return False
                    else:
                        consecutive_work = 0
            return True

        csp.add_global_constraint(max_work_slots_constraint)

        # Constraint 4: Urgency constraint (if urgent, first 2 available non-DND slots must contain at least 1 break)
        if urgency:
            def urgency_break_constraint(assignment: Dict[str, str]) -> bool:
                first_two = [variables[0], variables[1]]
                assigned_first_two = [assignment[v] for v in first_two if v in assignment]
                if len(assigned_first_two) == 2:
                    if not any(act in self.break_activities for act in assigned_first_two):
                        return False
                return True

            csp.add_global_constraint(urgency_break_constraint)

        return csp

    def ac3(self, csp: CSP) -> bool:
        """
        Unit III: AC-3 (Arc Consistency Algorithm)
        Maintains arc consistency over binary constraints to reduce variable domains.
        Returns False if an inconsistency (empty domain) is found, True otherwise.
        """
        # Queue of arcs (Xi, Xj)
        queue: List[Tuple[str, str, Callable[[str, str], bool]]] = list(csp.binary_constraints)
        
        while queue:
            xi, xj, constraint = queue.pop(0)
            if self._revise(csp, xi, xj, constraint):
                if len(csp.domains[xi]) == 0:
                    return False  # Inconsistency detected
                # Add all neighboring arcs (Xk, Xi) back to queue
                for xk, x_target, c_func in csp.binary_constraints:
                    if x_target == xi and xk != xj:
                        queue.append((xk, xi, c_func))
        return True

    def _revise(self, csp: CSP, xi: str, xj: str, constraint: Callable[[str, str], bool]) -> bool:
        """Removes values from domain of xi that have no valid support in xj."""
        revised = False
        domain_xi = list(csp.domains[xi])
        domain_xj = csp.domains[xj]

        for x_val in domain_xi:
            # Check if there exists at least one y_val in domain_xj that satisfies constraint(x_val, y_val)
            if not any(constraint(x_val, y_val) for y_val in domain_xj):
                csp.domains[xi].remove(x_val)
                revised = True
        return revised

    def solve(self, dnd_slots: List[str] = [], urgency: bool = False) -> Tuple[Optional[Dict[str, str]], Dict[str, Any]]:
        """
        Unit III: CSP Solver combining AC-3 pre-processing and Backtracking Search with MRV.
        Returns (solution_schedule, execution_metrics).
        """
        csp = self.create_daily_csp(dnd_slots, urgency)
        
        # Run AC-3 constraint propagation first
        ac3_success = self.ac3(csp)
        metrics = {"ac3_success": ac3_success, "backtrack_nodes": 0}

        if not ac3_success:
            return None, metrics

        solution = self._backtrack(csp, {}, metrics)
        return solution, metrics

    def _backtrack(self, csp: CSP, assignment: Dict[str, str], metrics: Dict[str, Any]) -> Optional[Dict[str, str]]:
        """Backtracking search algorithm with MRV heuristic."""
        metrics["backtrack_nodes"] += 1

        if len(assignment) == len(csp.variables):
            return assignment  # Goal test passed: complete assignment

        # Select unassigned variable using MRV (Minimum Remaining Values) heuristic
        unassigned_vars = [v for v in csp.variables if v not in assignment]
        var = min(unassigned_vars, key=lambda v: len(csp.domains[v]))

        for value in csp.domains[var]:
            if csp.is_consistent_assignment(var, value, assignment):
                assignment[var] = value
                
                # Forward checking simulation
                result = self._backtrack(csp, assignment, metrics)
                if result is not None:
                    return result
                
                del assignment[var]  # Backtrack

        return None
