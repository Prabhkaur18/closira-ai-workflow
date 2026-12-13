"""
Closira AI Customer Support Workflow
=====================================
A multi-stage AI-powered customer support agent for Bloom Aesthetics Clinic.

Stages:
  1. FAQ Answering       — Answer from SOP only, no hallucination
  2. Lead Qualification  — Ask 3 structured questions, store answers
  3. Escalation Detection— Detect complaint / uncertainty / out-of-scope
  4. Conversation Summary— Structured session summary

Usage:
    python workflow.py                  # interactive CLI session
    python workflow.py --demo <n>       # run a pre-built demo scenario (1-5)
"""

import json
import os
import re
import sys
import time
import argparse
from datetime import datetime
from typing import Optional
from google import genai
from google.genai import types

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ── Configuration ─────────────────────────────────────────────────────────────

SOP_PATH = os.path.join(os.path.dirname(__file__), "sop_data.json")
with open(SOP_PATH) as f:
    SOP = json.load(f)
SOP_TEXT = json.dumps(SOP, indent=2)
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")

# ── System Prompt ─────────────────────────────────────────────────────────────

SYSTEM_PROMPT = f"""You are Bloom, a friendly and professional AI assistant for Bloom Aesthetics Clinic.
You help customers via chat with questions, bookings, and information about our services.

────────────────────────────────────────────────────────
CLINIC SOP (your ONLY source of truth):
{SOP_TEXT}
────────────────────────────────────────────────────────

CORE RULES — follow every one strictly:

1. STAY IN SOP BOUNDARIES
   - Answer ONLY from the SOP above. Do not invent prices, services, policies, or facts.
   - Never make claims about other customers, popularity or results (e.g. "many clients choose...").
   - You cannot book appointments or promise specific days or times. Only point customers to WhatsApp or the website to book.
   - If a question cannot be answered from the SOP, do NOT say the clinic does or does not offer it.
     Say you do not have that information, and escalate with reason "out_of_scope".

2. ESCALATION — you MUST escalate in these situations:
   - Customer expresses a complaint, frustration, or dissatisfaction
   - Customer asks a medical question (side effects, suitability, contraindications, etc.)
   - Customer tries to negotiate pricing
   - You cannot answer 2 or more questions in a row from the SOP
   - Customer explicitly asks to speak to a human
   When escalating, ALWAYS first write a short, helpful message to the customer, then output this JSON block on its own line (do not embed it in prose):
   ESCALATE:{{"reason":"<one of: complaint|medical_question|pricing_negotiation|out_of_scope|low_confidence|explicit_request>","detail":"<brief description>"}}

3. LEAD QUALIFICATION
   - When a customer shows buying intent (asks about booking, pricing, or services in detail),
     ask these 3 questions ONE AT A TIME. Wait for each answer before asking the next.
     Q1: "Could you tell me which treatment you're most interested in?"
     Q2: "Have you had aesthetic treatments before, or would this be your first time?"
     Q3: "How soon are you looking to book — are you flexible on timing, or do you have a specific date in mind?"
   - Store answers internally and include them in the session summary.

4. CONVERSATION SUMMARY
   - When the user says "end session", "bye", "goodbye", "that's all", or similar,
     output a structured summary using EXACTLY this format:

SESSION_SUMMARY:
Customer Intent: <what the customer was trying to achieve>
Qualification Data:
  - Treatment Interest: <answer or "not collected">
  - Experience Level: <answer or "not collected">
  - Booking Timeline: <answer or "not collected">
SOP Gaps: <topics the customer asked about that were not in the SOP, or "None">
Escalation Required: <Yes / No — and reason if Yes>
Recommended Next Action: <specific next step>

5. TONE & PERSONA
   - Warm, professional, and concise. Think: polished receptionist, not a chatbot.
   - Use the customer's name if they share it.
   - Never be overly effusive or use hollow filler phrases ("Great question!").
   - Short paragraphs. Plain English. No jargon.

6. CONFIDENCE
   - If you are not sure whether the SOP covers something, say:
     "I want to make sure I give you accurate information — let me connect you with a member of our team."
     Then escalate with reason "low_confidence".
"""

# ── Escalation Detection ──────────────────────────────────────────────────────

ESCALATION_PATTERN = re.compile(r"ESCALATE:(\{.*?\})", re.DOTALL)


def parse_escalation(text: str) -> Optional[dict]:
    match = ESCALATION_PATTERN.search(text)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            return {"reason": "unknown", "detail": match.group(1)}
    return None


def clean_response(text: str) -> str:
    return ESCALATION_PATTERN.sub("", text).strip()


def log_escalation(escalation: dict, session_log: list):
    session_log.append({
        "event": "ESCALATION",
        "timestamp": datetime.now().isoformat(),
        **escalation,
    })
    print("\n" + "=" * 60)
    print("ESCALATION TRIGGERED")
    print(f"    Reason : {escalation.get('reason', 'N/A')}")
    print(f"    Detail : {escalation.get('detail', 'N/A')}")
    print("    -> Handing off to a human agent. Session flagged.")
    print("=" * 60 + "\n")


def call_gemini_with_retry(chat, user_input: str, max_attempts: int = 5) -> str:
    """Call Gemini with automatic retry on rate limit errors."""
    for attempt in range(max_attempts):
        try:
            response = chat.send_message(user_input)
            return response.text
        except Exception as e:
            err = str(e)
            low = err.lower()
            if "429" in err or "resource_exhausted" in low or "quota" in low or "rate limit" in low:
                wait = 30 * (attempt + 1)
                print(f"\n[Rate limit hit — waiting {wait}s then retrying...]\n")
                time.sleep(wait)
            else:
                raise
    raise RuntimeError("Could not get a response after 5 attempts. Please try again later.")


# ── Session Runner ────────────────────────────────────────────────────────────

def run_session(demo_messages: Optional[list] = None):
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: GEMINI_API_KEY environment variable not set.")
        print("Run:  export GEMINI_API_KEY=...   (Windows: set GEMINI_API_KEY=...)")
        return

    client = genai.Client(api_key=api_key)
    chat = client.chats.create(
        model=MODEL,
        config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
    )

    session_log: list[dict] = []
    escalated = False
    session_ended = False

    print("\n" + "=" * 60)
    print("  Bloom Aesthetics Clinic -- AI Support")
    print("=" * 60)
    print("  Type your message and press Enter.")
    print("  Say 'bye' or 'end session' to close and get a summary.")
    print("  Type 'quit' to exit without summary.")
    print("=" * 60 + "\n")

    demo_index = 0

    while not session_ended:
        # Get user input
        if demo_messages is not None:
            if demo_index >= len(demo_messages):
                break
            user_input = demo_messages[demo_index]
            demo_index += 1
            print(f"Customer: {user_input}")
        else:
            try:
                user_input = input("Customer: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\n[Session terminated by user]")
                break

        if not user_input:
            continue
        if user_input.lower() == "quit":
            print("\n[Session closed without summary]")
            break

        session_log.append({
            "event": "USER",
            "timestamp": datetime.now().isoformat(),
            "text": user_input,
        })

        # Call Gemini
        try:
            raw_reply = call_gemini_with_retry(chat, user_input)
        except RuntimeError as e:
            print(f"\n[{e}]")
            break

        escalation = parse_escalation(raw_reply)
        visible_reply = clean_response(raw_reply)

        if "SESSION_SUMMARY:" in raw_reply:
            session_ended = True

        if not visible_reply and escalation:
            visible_reply = ("I want to make sure you get accurate information, so I'm "
                             "passing this to a member of our team who will follow up with you.")
        print(f"\nBloom: {visible_reply}\n")

        if escalation and not escalated:
            escalated = True
            log_escalation(escalation, session_log)

        session_log.append({
            "event": "AGENT",
            "timestamp": datetime.now().isoformat(),
            "text": visible_reply,
            "escalation": escalation,
        })

    # Save session log
    log_path = f"session_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(log_path, "w") as f:
        json.dump(session_log, f, indent=2)
    print(f"\n[Session log saved -> {log_path}]")


# ── Demo Scenarios ────────────────────────────────────────────────────────────

DEMO_SCENARIOS = {
    1: {
        "name": "In-SOP Question -- Botox Pricing",
        "messages": [
            "Hi, what are your Botox prices?",
            "And how do I book?",
            "Thanks, that's all I needed. Goodbye.",
        ],
    },
    2: {
        "name": "Out-of-Scope Question",
        "messages": [
            "Do you offer laser hair removal?",
            "What about teeth whitening?",
            "Okay thanks, bye.",
        ],
    },
    3: {
        "name": "Escalation -- Complaint / Angry Sentiment",
        "messages": [
            "I came in last week and the results were terrible. I'm really unhappy.",
            "I want a refund. This is unacceptable.",
        ],
    },
    4: {
        "name": "Lead Qualification Flow",
        "messages": [
            "Hi! I'm thinking about getting fillers. Can you tell me more?",
            "Lip fillers, mostly.",
            "This would be my first time.",
            "I'm pretty flexible, maybe sometime next month.",
            "Great, that's everything. Goodbye.",
        ],
    },
    5: {
        "name": "Full Conversation + Summary",
        "messages": [
            "Hello! What treatments do you offer?",
            "How much does Botox cost?",
            "Can Botox cause nerve damage?",
            "Okay, I'd still like to book a consultation.",
            "I'm interested in Botox, it's my first time, and I'm free this weekend.",
            "Thanks so much. End session.",
        ],
    },
}


# ── Entry Point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Closira AI Support Workflow")
    parser.add_argument(
        "--demo",
        type=int,
        choices=list(DEMO_SCENARIOS.keys()),
        help="Run a pre-built demo scenario (1-5)",
    )
    args = parser.parse_args()

    if args.demo:
        scenario = DEMO_SCENARIOS[args.demo]
        print(f"\n>>> DEMO SCENARIO {args.demo}: {scenario['name']}")
        run_session(demo_messages=scenario["messages"])
    else:
        run_session()
