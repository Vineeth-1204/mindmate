// MindMate Content Script: Interactive Robot Assistant Overlay & Signal Collector

let monitoringAllowed = false;
let totalKeystrokes = 0;
let backspaceCount = 0;
let keyTimestamps = [];
let robotWidget = null;
let speechBubble = null;

// Initialize on page load
document.addEventListener("DOMContentLoaded", initMindMateOverlay);
if (document.readyState === "interactive" || document.readyState === "complete") {
  initMindMateOverlay();
}

async function initMindMateOverlay() {
  if (document.getElementById("mindmate-robot-root")) return;

  // Check stored user consent
  const data = await chrome.storage.local.get(["monitoringAllowed"]);
  monitoringAllowed = data.monitoringAllowed || false;

  createShadowDOMContainer();

  if (!monitoringAllowed) {
    showConsentBanner();
  } else {
    showRobotAvatarWidget();
    startKeystrokeTracker();
  }
}

let shadowRoot = null;

function createShadowDOMContainer() {
  const rootDiv = document.createElement("div");
  rootDiv.id = "mindmate-robot-root";
  rootDiv.style.cssText = "position: fixed; bottom: 20px; right: 20px; z-index: 2147483647; font-family: system-ui, -apple-system, sans-serif;";
  document.body.appendChild(rootDiv);

  shadowRoot = rootDiv.attachShadow({ mode: "open" });

  // Inject styles into Shadow DOM to avoid CSS leaks
  const style = document.createElement("style");
  style.textContent = `
    .consent-card {
      background: rgba(15, 23, 42, 0.95);
      backdrop-filter: blur(12px);
      border: 1px solid rgba(56, 189, 248, 0.4);
      box-shadow: 0 10px 30px rgba(0,0,0,0.5);
      border-radius: 12px;
      padding: 14px 16px;
      width: 290px;
      color: #f8fafc;
      font-size: 12px;
      line-height: 1.4;
      animation: slideIn 0.3s ease;
    }
    .consent-header {
      display: flex;
      align-items: center;
      gap: 10px;
      margin-bottom: 8px;
    }
    .consent-avatar {
      width: 36px;
      height: 36px;
      border-radius: 50%;
      box-shadow: 0 0 10px rgba(56, 189, 248, 0.6);
    }
    .consent-title {
      font-weight: 700;
      color: #38bdf8;
      font-size: 13px;
    }
    .consent-buttons {
      display: flex;
      gap: 8px;
      margin-top: 10px;
    }
    .btn-allow {
      background: #38bdf8;
      color: #0f172a;
      border: none;
      border-radius: 6px;
      padding: 6px 12px;
      font-weight: 700;
      font-size: 11px;
      cursor: pointer;
      flex: 1;
    }
    .btn-dismiss {
      background: rgba(255, 255, 255, 0.1);
      color: #94a3b8;
      border: 1px solid rgba(255, 255, 255, 0.1);
      border-radius: 6px;
      padding: 6px 12px;
      font-size: 11px;
      cursor: pointer;
    }
    
    /* Robot Widget Styles */
    .robot-container {
      position: relative;
      display: flex;
      flex-direction: column;
      align-items: flex-end;
    }
    .robot-avatar {
      width: 56px;
      height: 56px;
      border-radius: 50%;
      border: 2px solid #38bdf8;
      box-shadow: 0 0 15px rgba(56, 189, 248, 0.8), inset 0 0 10px rgba(56, 189, 248, 0.5);
      cursor: pointer;
      transition: transform 0.2s ease, box-shadow 0.2s ease;
      background-size: cover;
      background-position: center;
      animation: pulseGlow 3s infinite alternate;
    }
    .robot-avatar:hover {
      transform: scale(1.1);
      box-shadow: 0 0 25px rgba(56, 189, 248, 1);
    }
    .speech-bubble {
      background: rgba(15, 23, 42, 0.95);
      border: 1px solid #38bdf8;
      color: #f8fafc;
      border-radius: 10px;
      padding: 10px 14px;
      margin-bottom: 8px;
      max-width: 250px;
      font-size: 11px;
      box-shadow: 0 8px 20px rgba(0,0,0,0.4);
      animation: fadeIn 0.3s ease;
      position: relative;
    }
    .speech-bubble::after {
      content: '';
      position: absolute;
      bottom: -6px;
      right: 20px;
      width: 0;
      height: 0;
      border-left: 6px solid transparent;
      border-right: 6px solid transparent;
      border-top: 6px solid #38bdf8;
    }
    @keyframes slideIn {
      from { transform: translateY(20px); opacity: 0; }
      to { transform: translateY(0); opacity: 1; }
    }
    @keyframes pulseGlow {
      0% { box-shadow: 0 0 12px rgba(56, 189, 248, 0.6); }
      100% { box-shadow: 0 0 22px rgba(56, 189, 248, 1); }
    }
  `;
  shadowRoot.appendChild(style);
}

function showConsentBanner() {
  const avatarUrl = chrome.runtime.getURL("assets/robot_avatar.jpg");
  const card = document.createElement("div");
  card.className = "consent-card";
  card.innerHTML = `
    <div class="consent-header">
      <img src="${avatarUrl}" class="consent-avatar" alt="MindMate Robot" />
      <div>
        <div class="consent-title">MindMate Well-Being Assistant</div>
        <div style="font-size: 10px; color: #94a3b8;">Real-time Classical AI Assistant</div>
      </div>
    </div>
    <p>Allow MindMate to monitor typing cadence and work sessions to recommend timely well-being breaks?</p>
    <div class="consent-buttons">
      <button id="allow-btn" class="btn-allow">Allow Access</button>
      <button id="dismiss-btn" class="btn-dismiss">Dismiss</button>
    </div>
  `;

  shadowRoot.appendChild(card);

  shadowRoot.getElementById("allow-btn").addEventListener("click", async () => {
    monitoringAllowed = true;
    await chrome.storage.local.set({ monitoringAllowed: true });
    card.remove();
    showRobotAvatarWidget();
    startKeystrokeTracker();
    showSpeechBubble("Thank you! I am now actively monitoring your well-being in real time.");
  });

  shadowRoot.getElementById("dismiss-btn").addEventListener("click", () => {
    card.remove();
  });
}

function showRobotAvatarWidget() {
  if (shadowRoot.querySelector(".robot-container")) return;

  const avatarUrl = chrome.runtime.getURL("assets/robot_avatar.jpg");
  const container = document.createElement("div");
  container.className = "robot-container";

  speechBubble = document.createElement("div");
  speechBubble.className = "speech-bubble";
  speechBubble.style.display = "none";
  container.appendChild(speechBubble);

  const robot = document.createElement("div");
  robot.className = "robot-avatar";
  robot.style.backgroundImage = `url('${avatarUrl}')`;
  robot.title = "Click to open MindMate Dashboard";

  robot.addEventListener("click", () => {
    chrome.runtime.sendMessage({ type: "OPEN_SIDEPANEL" });
    showSpeechBubble("Opening MindMate Dashboard...");
  });

  container.appendChild(robot);
  shadowRoot.appendChild(container);
  robotWidget = robot;
}

function showSpeechBubble(message, durationMs = 6000) {
  if (!speechBubble) return;
  speechBubble.textContent = message;
  speechBubble.style.display = "block";

  setTimeout(() => {
    if (speechBubble) speechBubble.style.display = "none";
  }, durationMs);
}

// Start privacy-first keystroke & activity tracker
function startKeystrokeTracker() {
  document.addEventListener("keydown", (event) => {
    if (!monitoringAllowed) return;
    const now = Date.now();
    totalKeystrokes++;
    keyTimestamps.push(now);

    if (event.key === "Backspace" || event.key === "Delete") {
      backspaceCount++;
    }
    keyTimestamps = keyTimestamps.filter((t) => now - t <= 60000);
  });

  // Post metrics every 10 seconds
  setInterval(() => {
    if (!monitoringAllowed) return;
    const wpm = Math.round((keyTimestamps.length / 5));
    const backspacePercent = totalKeystrokes > 0 ? Math.round((backspaceCount / totalKeystrokes) * 100) : 0;

    chrome.runtime.sendMessage({
      type: "KEYSTROKE_METRICS",
      wpm: wpm,
      backspacePercent: backspacePercent
    }).catch(() => {});

    totalKeystrokes = 0;
    backspaceCount = 0;
  }, 10000);
}

// Listen for background state updates to trigger robot speech bubble
chrome.runtime.onMessage.addListener((message) => {
  if (message.type === "STATE_UPDATED" && message.data) {
    const data = message.data;
    if (data.inferred_state && data.inferred_state !== "Relaxed") {
      showSpeechBubble(`🤖 ${data.inferred_state} state detected! Recommendation: ${data.recommended_action}`);
    }
  }
});
