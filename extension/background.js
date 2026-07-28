// MindMate Chrome Extension Service Worker (Manifest V3)

let tabSwitchCount = 0;
let lastTabSwitchTime = Date.now();
let latestKeystrokeData = { wpm: 50, backspacePercent: 5 };
let sessionStartTime = Date.now();

// Enable side panel on extension icon click
chrome.sidePanel.setPanelBehavior({ openPanelOnActionClick: true }).catch((error) => console.error(error));

// Track tab switching frequency
chrome.tabs.onActivated.addListener((activeInfo) => {
  tabSwitchCount++;
});

// Set up periodic alarm for sending telemetry to Flask backend every 30 seconds
chrome.alarms.create("sendTelemetry", { periodInMinutes: 0.5 });

chrome.alarms.onAlarm.addListener((alarm) => {
  if (alarm.name === "sendTelemetry") {
    aggregateAndSendTelemetry();
  }
});

// Listen for messages from content scripts (keystrokes, open sidepanel, sync)
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.type === "KEYSTROKE_METRICS") {
    latestKeystrokeData = {
      wpm: message.wpm || 50,
      backspacePercent: message.backspacePercent || 5
    };
  } else if (message.type === "OPEN_SIDEPANEL") {
    if (sender.tab && sender.tab.windowId) {
      chrome.sidePanel.open({ windowId: sender.tab.windowId });
    }
  } else if (message.type === "TRIGGER_SYNC") {
    aggregateAndSendTelemetry().then(sendResponse);
    return true; // Keep channel open for async response
  }
});

// Idle state detection
chrome.idle.setDetectionInterval(300); // 5 minutes
let idleSeconds = 0;

chrome.idle.onStateChanged.addListener((newState) => {
  if (newState === "idle" || newState === "locked") {
    idleSeconds = 300;
  } else {
    idleSeconds = 0;
  }
});

async function aggregateAndSendTelemetry() {
  const sessionDurationMins = Math.round((Date.now() - sessionStartTime) / 60000);
  const now = Date.now();
  const timeElapsedMins = (now - lastTabSwitchTime) / 60000;
  const tabSwitchesPerMin = timeElapsedMins > 0 ? Math.round(tabSwitchCount / timeElapsedMins) : 0;
  
  // Reset tab counter window
  tabSwitchCount = 0;
  lastTabSwitchTime = now;

  // Read stored voluntary mood
  const storageData = await chrome.storage.local.get(["userMood"]);
  const userMood = storageData.userMood || "neutral";

  const telemetryPayload = {
    telemetry: {
      typing_speed_wpm: latestKeystrokeData.wpm,
      backspace_percentage: latestKeystrokeData.backspacePercent,
      idle_seconds: idleSeconds,
      tab_switches_per_min: tabSwitchesPerMin,
      session_duration_mins: sessionDurationMins,
      user_mood: userMood
    },
    extra_params: {
      focus_score: Math.max(1.0, 10.0 - (tabSwitchesPerMin * 0.5))
    }
  };

  try {
    const response = await fetch("http://127.0.0.1:5000/facts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(telemetryPayload)
    });

    if (response.ok) {
      const data = await response.json();
      
      // Store current state locally
      await chrome.storage.local.set({
        currentState: data.inferred_state,
        lastActuatorOutput: data
      });

      // Broadcast update to active tab content script for Robot speech bubble
      const [activeTab] = await chrome.tabs.query({ active: true, currentWindow: true });
      if (activeTab && activeTab.id) {
        chrome.tabs.sendMessage(activeTab.id, { type: "STATE_UPDATED", data: data }).catch(() => {});
      }

      // Trigger desktop notification if intervention needed
      if (data.should_interrupt && data.inferred_state !== "Relaxed") {
        chrome.notifications.create("mindmate_alert", {
          type: "basic",
          iconUrl: "assets/icon48.png",
          title: "MindMate Wellness Intervention",
          message: `Inferred State: ${data.inferred_state}. Recommendation: ${data.recommended_action}. Take a quick break!`,
          priority: 2
        });
      }
      return data;
    }
  } catch (error) {
    console.warn("MindMate: Backend API offline or unreachable at 127.0.0.1:5000", error);
  }
}
