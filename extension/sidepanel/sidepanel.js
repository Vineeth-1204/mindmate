// MindMate Sidepanel Dashboard Logic

const API_BASE = "http://127.0.0.1:5000";

document.addEventListener("DOMContentLoaded", () => {
  // Initialize UI event handlers
  document.getElementById("sync-btn").addEventListener("click", syncAgentState);
  document.getElementById("toggle-proof-btn").addEventListener("click", toggleProofBox);
  document.getElementById("run-resolution-btn").addEventListener("click", runResolutionProof);
  document.getElementById("generate-schedule-btn").addEventListener("click", generateCSPSchedule);
  document.getElementById("plan-search-btn").addEventListener("click", runSearchPlan);
  document.getElementById("toggle-breathing-btn").addEventListener("click", toggleBreathingExercise);
  document.getElementById("send-chat-btn").addEventListener("click", sendChatMessage);

  document.getElementById("chat-input").addEventListener("keypress", (e) => {
    if (e.key === "Enter") sendChatMessage();
  });

  // Mood selector buttons
  document.querySelectorAll(".mood-btn").forEach((btn) => {
    btn.addEventListener("click", () => logMood(btn.dataset.mood));
  });

  // Initial Sync & Mood History load
  syncAgentState();
  fetchMoodHistory();
});

// 1. Sync Agent State (Calls POST /facts)
async function syncAgentState() {
  try {
    const syncBtn = document.getElementById("sync-btn");
    syncBtn.style.transform = "rotate(180deg)";
    setTimeout(() => (syncBtn.style.transform = "none"), 300);

    const response = await fetch(`${API_BASE}/facts`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        telemetry: {
          typing_speed_wpm: 25,          // Simulated telemetry trigger
          backspace_percentage: 18,      // Trigger Frustrated state
          idle_seconds: 0,
          tab_switches_per_min: 3,
          session_duration_mins: 45,
          user_mood: "neutral"
        },
        extra_params: { focus_score: 6.5 }
      })
    });

    if (response.ok) {
      const data = await response.json();
      updateUIState(data);
    }
  } catch (err) {
    console.warn("MindMate Sidepanel: Backend API offline.", err);
  }
}

function updateUIState(data) {
  const badge = document.getElementById("state-badge");
  const stateStr = data.inferred_state || "Relaxed";
  
  badge.textContent = stateStr;
  badge.className = `badge badge-${stateStr.toLowerCase()}`;

  document.getElementById("recommendation-text").textContent = data.recommended_action || "Maintain Focus";
  document.getElementById("interrupt-text").textContent = data.interrupt_timing || "Wait10Min";

  // Render Backward Chaining proof tree
  if (data.explanation_proof_tree) {
    document.getElementById("proof-tree-display").textContent = formatProofTree(data.explanation_proof_tree);
  }
}

function formatProofTree(node, indent = 0) {
  if (!node) return "";
  const prefix = " ".repeat(indent * 2);
  let str = `${prefix}├─ Fact: ${node.fact}`;
  if (node.is_base_fact) {
    str += " [Base Sensor Fact]\n";
  } else {
    str += ` (via Rule: ${node.rule_used})\n`;
  }
  if (node.premises) {
    node.premises.forEach((p) => {
      str += formatProofTree(p, indent + 1);
    });
  }
  return str;
}

// 2. Toggle & Run Proof Engine (Unit IV)
function toggleProofBox() {
  const box = document.getElementById("proof-container");
  box.classList.toggle("hidden");
}

async function runResolutionProof() {
  const goal = document.getElementById("recommendation-text").textContent || "RecommendShortBreak";
  try {
    const response = await fetch(`${API_BASE}/explain/${goal}`);
    if (response.ok) {
      const data = await response.json();
      const trace = data.propositional_resolution.resolution_steps || [];
      document.getElementById("resolution-trace-display").textContent = trace.join("\n");
    }
  } catch (err) {
    console.error("Resolution proof fetch failed", err);
  }
}

// 3. CSP Schedule Generator (Unit III)
async function generateCSPSchedule() {
  try {
    const response = await fetch(`${API_BASE}/schedule`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ dnd_slots: ["12:00", "12:30"], urgency: false })
    });

    if (response.ok) {
      const data = await response.json();
      renderScheduleTimeline(data.optimized_schedule);
      document.getElementById("wellness-score-tag").textContent = `Wellness Score: ${data.wellness_score}`;
      document.getElementById("csp-metrics").classList.remove("hidden");
    }
  } catch (err) {
    console.error("CSP schedule fetch failed", err);
  }
}

function renderScheduleTimeline(schedule) {
  const container = document.getElementById("schedule-timeline");
  container.innerHTML = "";

  Object.entries(schedule).forEach(([slot, activity]) => {
    const item = document.createElement("div");
    const isBreak = activity !== "Work" && activity !== "None";
    item.className = `timeline-item ${isBreak ? "break" : "work"}`;
    item.innerHTML = `<span><strong>${slot.replace("Slot_", "")}</strong>: ${activity}</span>`;
    container.appendChild(item);
  });
}

// 4. Run Search Intervention Sequencer (Units I & II)
async function runSearchPlan() {
  try {
    const response = await fetch(`${API_BASE}/sequence`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ stress_level: 8, fatigue_level: 6, time_available: 20 })
    });

    if (response.ok) {
      const data = await response.json();
      const container = document.getElementById("search-results");
      container.innerHTML = `
        <p><strong>A* Search Path (h=stress):</strong></p>
        <p>${data.a_star.sequence.join(" ➔ ")}</p>
        <p class="section-desc">Nodes Explored: ${data.a_star.stats.nodes_explored} | Path Cost: ${data.a_star.cost} mins</p>
      `;
    }
  } catch (err) {
    console.error("Search plan fetch failed", err);
  }
}

// 5. Voluntary Mood Logging & Canvas Chart
async function logMood(moodStr) {
  try {
    await fetch(`${API_BASE}/mood`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mood: moodStr })
    });
    fetchMoodHistory();
  } catch (err) {
    console.error("Log mood failed", err);
  }
}

async function fetchMoodHistory() {
  try {
    const response = await fetch(`${API_BASE}/mood-history`);
    if (response.ok) {
      const data = await response.json();
      renderMoodChart(data.history || []);
    }
  } catch (err) {
    renderMoodChart([]);
  }
}

function renderMoodChart(logs) {
  const canvas = document.getElementById("mood-chart");
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  // Background grid lines
  ctx.strokeStyle = "rgba(255, 255, 255, 0.1)";
  ctx.lineWidth = 1;
  for (let y = 20; y < canvas.height; y += 25) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(canvas.width, y);
    ctx.stroke();
  }

  if (logs.length === 0) {
    ctx.fillStyle = "#94a3b8";
    ctx.font = "11px sans-serif";
    ctx.fillText("Log your mood to display trend chart", 40, 65);
    return;
  }

  const moodScores = { relaxed: 5, neutral: 3, fatigued: 2, frustrated: 1, stressed: 1 };
  const points = logs.slice(0, 8).reverse().map((l, i) => ({
    x: (i / 7) * (canvas.width - 40) + 20,
    y: canvas.height - (moodScores[l.mood.toLowerCase()] || 3) * 20
  }));

  // Draw trend line
  ctx.beginPath();
  ctx.strokeStyle = "#38bdf8";
  ctx.lineWidth = 2;
  points.forEach((p, idx) => {
    if (idx === 0) ctx.moveTo(p.x, p.y);
    else ctx.lineTo(p.x, p.y);
  });
  ctx.stroke();

  // Draw point dots
  points.forEach((p) => {
    ctx.beginPath();
    ctx.fillStyle = "#34d399";
    ctx.arc(p.x, p.y, 4, 0, Math.PI * 2);
    ctx.fill();
  });
}

// 6. Guided Breathing Exercise Animation
let breathingInterval = null;

function toggleBreathingExercise() {
  const circle = document.getElementById("breathing-circle");
  const text = document.getElementById("breathing-text");
  const btn = document.getElementById("toggle-breathing-btn");

  if (breathingInterval) {
    clearInterval(breathingInterval);
    breathingInterval = null;
    circle.className = "breathing-circle";
    text.textContent = "Inhale";
    btn.textContent = "Start Exercise";
  } else {
    btn.textContent = "Stop Exercise";
    let state = "Inhale";

    const step = () => {
      if (state === "Inhale") {
        circle.className = "breathing-circle inhale";
        text.textContent = "Inhale...";
        state = "Exhale";
      } else {
        circle.className = "breathing-circle exhale";
        text.textContent = "Exhale...";
        state = "Inhale";
      }
    };
    step();
    breathingInterval = setInterval(step, 4000);
  }
}

// 7. Classical Rule-Based Chat Assistant
async function sendChatMessage() {
  const input = document.getElementById("chat-input");
  const message = input.value.trim();
  if (!message) return;

  appendChatMessage(message, "user-msg");
  input.value = "";

  const currentState = document.getElementById("state-badge").textContent || "Relaxed";

  try {
    const response = await fetch(`${API_BASE}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: message, current_state: currentState })
    });

    if (response.ok) {
      const data = await response.json();
      appendChatMessage(data.response, "bot-msg");
    }
  } catch (err) {
    appendChatMessage("Classical Chat Assistant: Offline. Start backend server at 127.0.0.1:5000", "bot-msg");
  }
}

function appendChatMessage(text, className) {
  const container = document.getElementById("chat-messages");
  const msgDiv = document.createElement("div");
  msgDiv.className = `chat-msg ${className}`;
  msgDiv.textContent = text;
  container.appendChild(msgDiv);
  container.scrollTop = container.scrollHeight;
}
