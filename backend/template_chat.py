"""
Module: Template-Based Classical Chat Engine
Implements:
- Pattern-matching & Rule-based supportive conversational response generation
- Replaces external LLM API to maintain 100% classical AI compliance
"""

from typing import Dict, Any, List
import random

class TemplateChatEngine:
    """Rule-based conversational generator using pattern matching & template substitution."""
    def __init__(self):
        self.state_templates: Dict[str, List[str]] = {
            "Frustrated": [
                "I notice high typing friction and frequent backspaces. Take a deep breath — let's break this task into smaller steps.",
                "Feeling stuck? A 3-minute guided stretch can reduce muscle tension and clear your mind."
            ],
            "Fatigued": [
                "You've been working continuously for a long session. Time to step away, hydrate, and refresh!",
                "Cognitive fatigue detected. Resting your eyes for 2 minutes will restore focus."
            ],
            "Distracted": [
                "Frequent tab switches detected. Let's start a 1-minute breathing exercise to regain deep focus.",
                "Lost in tabs? Try closing unused browser windows to lower cognitive overload."
            ],
            "Stressed": [
                "Your stress indicators are elevated. Follow the guided breathing animation in the side panel.",
                "Deep slow breaths stimulate the vagus nerve to lower heart rate. Let's do a 4-7-8 breathing cycle."
            ],
            "Relaxed": [
                "You are currently in a great flow state! Keep up the balanced pace.",
                "Workspace indicators look healthy and relaxed. Remember to log your mood periodically."
            ]
        }
        
        self.keyword_responses: Dict[str, str] = {
            "break": "Based on your current session data, a 5-minute stretch or short walk is highly recommended.",
            "tired": "Fatigue builds up quietly during long monitor sessions. Check your CSP schedule for the next break slot.",
            "angry": "High backspace rate suggests frustration. Take 3 deep breaths and try step-by-step problem decomposition.",
            "schedule": "Your CSP schedule optimizes work blocks with AC-3 constraint propagation to prevent burnout.",
            "why": "Check the 'Why This Suggestion' proof tree in the side panel to view the logical Backward Chaining trace!",
            "help": "I monitor your typing speed, backspace rate, tab switches, and idle duration to support your well-being."
        }

    def generate_response(self, user_input: str, current_state: str = "Relaxed") -> str:
        """Generates deterministic, supportive response based on user input & derived KB state."""
        clean_input = user_input.lower().strip()

        # 1. Keyword rule match
        for keyword, reply in self.keyword_responses.items():
            if keyword in clean_input:
                return reply

        # 2. Emotional state fallback template
        templates = self.state_templates.get(current_state, self.state_templates["Relaxed"])
        # Select deterministically based on input length to keep system reproducible
        index = len(user_input) % len(templates)
        return templates[index]
