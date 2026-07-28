"""
REST API Backend Server (Flask)
Exposes REST endpoints for the Chrome Extension side panel UI and classical AI execution engines.
"""

from flask import Flask, request, jsonify
from datetime import datetime

from agent_core import WellBeingAgent
from inference_engine import KnowledgeBase
from csp_scheduler import CSPScheduler
from search_sequencer import SearchSequencer, InterventionProblem, WellnessState
from alpha_beta_game import AlphaBetaInterruptGame
from template_chat import TemplateChatEngine
import database

app = Flask(__name__)

@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

# Initialize Global Agent & AI Modules
agent = WellBeingAgent()
kb = KnowledgeBase()
csp_scheduler = CSPScheduler()
alpha_beta_game = AlphaBetaInterruptGame(max_depth=3)
chat_engine = TemplateChatEngine()

# Initialize Database
database.init_db()


@app.route("/", methods=["GET"])
def health_check():
    return jsonify({
        "status": "online",
        "system": "Emotion-Aware AI Classical Browser Extension Backend",
        "units_implemented": ["Unit I (Agents & Uninformed Search)", "Unit II (Informed & Local Search)", "Unit III (Games & CSP)", "Unit IV (Logic & Inference)"]
    })


@app.route("/facts", methods=["POST"])
def process_telemetry():
    """
    POST /facts
    Receives sensor telemetry from browser extension, runs Agent Sense-Reason-Act loop,
    and returns derived emotional state + recommendations.
    """
    data = request.json or {}
    telemetry = data.get("telemetry", {})
    extra_params = data.get("extra_params", {})

    agent_actuator_output = agent.run_agent_tick(telemetry, extra_params)
    
    # Save log to database
    database.log_telemetry(
        telemetry=telemetry,
        state=agent_actuator_output["inferred_state"],
        facts=agent_actuator_output["derived_facts"]
    )

    return jsonify(agent_actuator_output)


@app.route("/explain/<goal>", methods=["GET"])
def explain_goal(goal):
    """
    GET /explain/:goal
    Runs Unit IV Backward Chaining to generate proof tree & Propositional Resolution proof.
    """
    proven_bc, proof_tree = agent.kb.backward_chain(goal)
    proven_res, res_trace = agent.kb.prove_by_resolution(goal)

    return jsonify({
        "goal": goal,
        "backward_chaining": {
            "proven": proven_bc,
            "proof_tree": proof_tree.to_dict() if proof_tree else None
        },
        "propositional_resolution": {
            "proven": proven_res,
            "resolution_steps": res_trace
        }
    })


@app.route("/schedule", methods=["POST"])
def generate_schedule():
    """
    POST /schedule
    Solves CSP daily break scheduler using AC-3 & Backtracking, then applies Hill-Climbing local optimization.
    """
    data = request.json or {}
    dnd_slots = data.get("dnd_slots", ["12:00", "12:30"])  # Lunch DND default
    urgency = data.get("urgency", False)
    date_str = datetime.now().strftime("%Y-%m-%d")

    solution, metrics = csp_scheduler.solve(dnd_slots, urgency)
    
    if solution is None:
        return jsonify({"status": "error", "message": "CSP unsolvable under given constraints"}), 400

    # Apply Hill-Climbing Optimization to smooth schedule
    opt_schedule, wellness_score, score_history = SearchSequencer.hill_climbing_schedule_optimizer(solution)

    database.save_schedule(date_str, opt_schedule, wellness_score)

    return jsonify({
        "status": "success",
        "csp_raw_schedule": solution,
        "optimized_schedule": opt_schedule,
        "wellness_score": wellness_score,
        "hill_climbing_history": score_history,
        "csp_metrics": metrics
    })


@app.route("/sequence", methods=["POST"])
def compare_search_sequences():
    """
    POST /sequence
    Runs Uninformed (BFS, UCS) & Informed (A*) search algorithms for intervention planning.
    """
    data = request.json or {}
    stress = data.get("stress_level", 7)
    fatigue = data.get("fatigue_level", 6)
    time_avail = data.get("time_available", 20)

    problem = InterventionProblem(
        initial_state=WellnessState(stress_level=stress, fatigue_level=fatigue, time_available=time_avail),
        target_max_stress=3
    )

    bfs_seq, bfs_cost, bfs_stats = SearchSequencer.bfs(problem)
    ucs_seq, ucs_cost, ucs_stats = SearchSequencer.ucs(problem)
    astar_seq, astar_cost, astar_stats = SearchSequencer.a_star(problem)

    return jsonify({
        "status": "success",
        "bfs": {"sequence": bfs_seq, "cost": bfs_cost, "stats": bfs_stats},
        "ucs": {"sequence": ucs_seq, "cost": ucs_cost, "stats": ucs_stats},
        "a_star": {"sequence": astar_seq, "cost": astar_cost, "stats": astar_stats}
    })


@app.route("/interrupt-decision", methods=["POST"])
def interrupt_decision():
    """
    POST /interrupt-decision
    Runs Minimax with Alpha-Beta Pruning interrupt game tree evaluation.
    """
    data = request.json or {}
    focus = data.get("focus_score", 7.0)
    stress = data.get("stress_level", 6.0)
    urgency = data.get("urgency", 2.0)

    result = alpha_beta_game.decide_interrupt_timing(focus_score=focus, stress_level=stress, urgency=urgency)
    return jsonify({"status": "success", "decision": result})


@app.route("/chat", methods=["POST"])
def classical_chat():
    """
    POST /chat
    Calls rule/pattern-based classical chat generator.
    """
    data = request.json or {}
    user_input = data.get("message", "")
    current_state = data.get("current_state", "Relaxed")

    reply = chat_engine.generate_response(user_input, current_state)
    return jsonify({"status": "success", "response": reply, "state": current_state})


@app.route("/mood", methods=["POST"])
def log_mood():
    """
    POST /mood
    Logs voluntary mood check-in.
    """
    data = request.json or {}
    mood = data.get("mood", "neutral")
    notes = data.get("notes", "")

    database.log_mood(mood, notes)
    return jsonify({"status": "success", "logged_mood": mood})


@app.route("/mood-history", methods=["GET"])
def get_mood_history():
    """
    GET /mood-history
    Fetches recent mood logs for Chart.js visualization.
    """
    logs = database.get_recent_moods(limit=15)
    return jsonify({"status": "success", "history": logs})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
