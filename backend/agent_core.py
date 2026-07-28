"""
Module: Intelligent Agent Core (Unit I)
Implements:
- PEAS Specification (Performance measure, Environment, Actuators, Sensors)
- Knowledge-Based, Goal-Driven Agent Architecture
- Sense -> Reason -> Act Loop integrating Inference, CSP, Search, and Alpha-Beta modules
"""

from dataclasses import dataclass, field
from typing import Dict, List, Set, Any, Optional

from inference_engine import KnowledgeBase
from csp_scheduler import CSPScheduler
from search_sequencer import SearchSequencer, InterventionProblem, WellnessState
from alpha_beta_game import AlphaBetaInterruptGame

@dataclass
class PEASConfig:
    performance_measure: str = "Maximize User Well-being Score & Minimize Stress/Burnout"
    environment: str = "Browser Workspace (Tabs, Keystrokes, Idle Duration, Time of Day)"
    actuators: List[str] = field(default_factory=lambda: [
        "Trigger Interruption", "Display Recommendation", "Update Break Schedule", "Show Proof Trace"
    ])
    sensors: List[str] = field(default_factory=lambda: [
        "Typing Speed Sensor", "Backspace Rate Sensor", "Idle Detector", "Tab Switch Counter", "Mood Check-in"
    ])


class WellBeingAgent:
    def __init__(self):
        self.peas = PEASConfig()
        self.kb = KnowledgeBase()
        self.csp_scheduler = CSPScheduler()
        self.alpha_beta_game = AlphaBetaInterruptGame(max_depth=3)
        self.current_derived_states: Set[str] = set()

    def sense(self, telemetry: Dict[str, Any]) -> List[str]:
        """
        Sensors -> Logical Propositional Facts Mapper
        Threshold logic:
        - typing_speed < 30 WPM -> TypingSpeedDrop
        - backspace_rate > 15% -> HighBackspaceRate
        - idle_time > 300 sec -> LongIdleTime
        - tab_switches > 10 / min -> RapidTabSwitching
        - session_duration > 60 min -> LongSession
        - mood == 'sad' or 'frustrated' or 'stressed' -> NegativeCheckIn
        """
        asserted_facts = []

        wpm = telemetry.get("typing_speed_wpm", 45)
        backspace = telemetry.get("backspace_percentage", 5)
        idle_seconds = telemetry.get("idle_seconds", 0)
        tab_switches = telemetry.get("tab_switches_per_min", 2)
        session_mins = telemetry.get("session_duration_mins", 20)
        mood = telemetry.get("user_mood", "neutral")

        if wpm < 30:
            asserted_facts.append("TypingSpeedDrop")
        if backspace > 15:
            asserted_facts.append("HighBackspaceRate")
        if idle_seconds > 300:
            asserted_facts.append("LongIdleTime")
        if tab_switches > 10:
            asserted_facts.append("RapidTabSwitching")
        if session_mins > 60:
            asserted_facts.append("LongSession")
        if mood in ["sad", "frustrated", "stressed", "fatigued"]:
            asserted_facts.append("NegativeCheckIn")

        return asserted_facts

    def reason(self, asserted_facts: List[str], extra_params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Core Reasoning Engine integrating Units I, II, III, & IV algorithms.
        """
        extra_params = extra_params or {}
        
        # 1. Unit IV: Update Knowledge Base and run Forward Chaining
        self.kb.retract_all_facts()
        for fact in asserted_facts:
            self.kb.assert_fact(fact)
            
        derived_facts = self.kb.forward_chain()
        self.current_derived_states = derived_facts

        # Determine core emotional state tag
        if "Frustrated" in derived_facts:
            state_tag = "Frustrated"
        elif "Fatigued" in derived_facts:
            state_tag = "Fatigued"
        elif "Distracted" in derived_facts:
            state_tag = "Distracted"
        elif "Stressed" in derived_facts:
            state_tag = "Stressed"
        else:
            state_tag = "Relaxed"

        # 2. Unit IV: Generate Backward Chaining Proof Trace for primary recommendation goal
        goal = "RecommendShortBreak"
        if "RecommendBreathing" in derived_facts:
            goal = "RecommendBreathing"
        elif "RecommendStretch" in derived_facts:
            goal = "RecommendStretch"

        proven, proof_tree = self.kb.backward_chain(goal)

        # 3. Unit III: Game Playing Interrupt Timing Decision (Alpha-Beta Pruning)
        focus_score = extra_params.get("focus_score", 7.0)
        stress_level = 8.0 if state_tag in ["Frustrated", "Stressed"] else (5.0 if state_tag in ["Fatigued", "Distracted"] else 2.0)
        urgency = 4.0 if "NeedsBreak" in derived_facts else 1.0

        game_decision = self.alpha_beta_game.decide_interrupt_timing(
            focus_score=focus_score,
            stress_level=stress_level,
            urgency=urgency
        )

        # 4. Unit I & II: Search-based Intervention Sequencer (A* Search)
        problem = InterventionProblem(
            initial_state=WellnessState(
                stress_level=int(stress_level),
                fatigue_level=6 if "Fatigued" in derived_facts else 2,
                time_available=20
            ),
            target_max_stress=2
        )
        sequence, path_cost, search_stats = SearchSequencer.a_star(problem)

        return {
            "asserted_facts": asserted_facts,
            "derived_facts": list(derived_facts),
            "state_tag": state_tag,
            "proven_goal": goal if proven else None,
            "proof_tree": proof_tree.to_dict() if proof_tree else None,
            "game_decision": game_decision,
            "intervention_sequence": sequence,
            "search_stats": search_stats
        }

    def act(self, reasoning_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Actuator Payload Formatter
        """
        state_tag = reasoning_result["state_tag"]
        game_decision = reasoning_result["game_decision"]
        action_name = game_decision["best_action"]

        should_interrupt = (action_name == "InterruptNow") or ("NeedsBreak" in reasoning_result["derived_facts"])

        return {
            "status": "success",
            "inferred_state": state_tag,
            "should_interrupt": should_interrupt,
            "recommended_action": reasoning_result.get("proven_goal", "MaintainFocus"),
            "interrupt_timing": action_name,
            "explanation_proof_tree": reasoning_result["proof_tree"],
            "intervention_sequence": reasoning_result["intervention_sequence"],
            "derived_facts": reasoning_result["derived_facts"],
            "game_eval_trace": game_decision
        }

    def run_agent_tick(self, telemetry: Dict[str, Any], extra_params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Single Tick Sense -> Reason -> Act Execution Loop."""
        facts = self.sense(telemetry)
        reasoning = self.reason(facts, extra_params)
        return self.act(reasoning)
