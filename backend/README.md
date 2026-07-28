# Emotion-Aware AI Browser Extension Backend — Syllabus Mapping

This backend provides a 100% classical AI reasoning system built for an undergraduate AI project. No machine learning, deep learning, or pretrained neural networks are used.

## Syllabus Units & Code Architecture Mapping

### Unit I: Intelligent Agents & Uninformed Search
- **PEAS & Agent Architecture**: `backend/agent_core.py`
  - Implements `PEASConfig` (Performance measure, Environment, Actuators, Sensors).
  - Implements `WellBeingAgent` with a complete `Sense -> Reason -> Act` execution loop.
- **Uninformed Search**: `backend/search_sequencer.py`
  - Implements **Breadth-First Search (BFS)** using a FIFO queue.
  - Implements **Uniform-Cost Search (UCS)** evaluating path cost $g(n)$.

### Unit II: Informed Search & Local Optimization
- **Informed (Heuristic) Search**: `backend/search_sequencer.py`
  - Implements **A\* Search** evaluating $f(n) = g(n) + h(n)$ with admissible heuristic $h(n) = \text{stress\_level}$.
- **Local Search & Optimization**: `backend/search_sequencer.py`
  - Implements **Hill-Climbing Local Search** to maximize daily schedule wellness scores.

### Unit III: Game Playing & Constraint Satisfaction Problems (CSP)
- **Constraint Satisfaction Problems (CSP)**: `backend/csp_scheduler.py`
  - Models daily break scheduling as variables (time slots) and domains (activities: Work, ShortBreak, Breathing, Stretch, None).
  - Implements **AC-3 Arc Consistency Constraint Propagation**.
  - Implements **Backtracking Search with MRV (Minimum Remaining Values)** heuristic and forward checking.
- **Game Playing**: `backend/alpha_beta_game.py`
  - Models a 3-ply game tree between Focus-Agent (MIN player) and Wellness-Agent (MAX player).
  - Implements **Minimax Algorithm with Alpha-Beta ($\alpha$-$\beta$) Pruning**.

### Unit IV: Propositional & First-Order Logic
- **Propositional Horn-Clause Knowledge Base**: `backend/inference_engine.py`
  - Implements **Forward Chaining Engine** (data-driven state inference).
  - Implements **Backward Chaining Engine** (goal-driven reasoning with nested `ExplanationNode` proof trees).
  - Implements **Propositional Resolution Proof Engine** (refutation theorem proving).
  - Implements **First-Order Logic (FOL) Personalization Rules** over user profiles and sessions.

### Presentation Layer
- **Supportive Chat Engine**: `backend/template_chat.py`
  - Pure classical pattern-matching dialogue generator replacing external LLM APIs.
