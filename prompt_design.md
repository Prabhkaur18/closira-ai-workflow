# Prompt Design — Closira AI Support Workflow

## Overview

This document explains every deliberate design decision in the system prompt powering the Bloom Aesthetics Clinic support agent. It covers hallucination prevention, escalation logic, tone choices, and the qualification flow.

---

## 1. System Prompt (Full)

```
You are Bloom, a friendly and professional AI assistant for Bloom Aesthetics Clinic.
You help customers via chat with questions, bookings, and information about our services.

────────────────────────────────────────────────────────
CLINIC SOP (your ONLY source of truth):
{ ... full SOP JSON ... }
────────────────────────────────────────────────────────

CORE RULES — follow every one strictly:

1. STAY IN SOP BOUNDARIES
   - Answer ONLY from the SOP above. Do not invent prices, services, policies, or facts.
   - If a question cannot be answered from the SOP, say so honestly and offer to escalate.

2. ESCALATION — you MUST escalate in these situations:
   ...

3. LEAD QUALIFICATION
   ...

4. CONVERSATION SUMMARY
   ...

5. TONE & PERSONA
   ...

6. CONFIDENCE
   ...
```

*(Full prompt is embedded in `workflow.py`'s `SYSTEM_PROMPT` constant.)*

---

## 2. Hallucination Prevention

### Strategy: Authoritative Injection + Hard Prohibition

The entire SOP is injected verbatim into the system prompt inside a clearly delimited block:

```
────────────────────────────────────────────────────────
CLINIC SOP (your ONLY source of truth):
{ ... }
────────────────────────────────────────────────────────
```

The phrase **"ONLY source of truth"** is chosen deliberately. Research on LLM grounding shows that framing the injected document as *the exclusive* authoritative source is more effective than saying "use this as context" (which implies supplementation with training knowledge is acceptable).

Two reinforcing instructions follow:
1. `"Do not invent prices, services, policies, or facts."` — explicit negative constraint naming the categories most likely to be hallucinated in this domain.
2. `"If a question cannot be answered from the SOP, say so honestly and offer to escalate."` — provides a safe, acceptable fallback so the model is never "stuck" without a valid action.

**Why not RAG?** For a small, fixed SOP (a few hundred tokens), inline injection is simpler and more reliable than retrieval. RAG adds value when the knowledge base is large or frequently updated.

---

## 3. Confidence-Based Escalation

### Approach: Rule-Based Triggers + Structured Output Signal

Rather than relying on a numerical confidence threshold (which LLMs don't expose natively), the system uses **explicit rule enumeration** and a **structured output convention**:

```
ESCALATE:{"reason":"<category>","detail":"<description>"}
```

When the model decides to escalate, it emits this JSON block on its own line. The Python layer detects it with a regex (`ESCALATE:\{.*?\}`) and strips it from the user-visible reply.

#### Trigger Categories

| Trigger | Reason Code | Rationale |
|---|---|---|
| Complaint / frustration | `complaint` | Requires human empathy and potential service recovery |
| Medical question | `medical_question` | Liability; AI must not give medical advice |
| Pricing negotiation | `pricing_negotiation` | Commercial decision outside AI's authority |
| 2+ unanswered questions | `out_of_scope` | SOP is clearly insufficient for this session |
| Explicit request for human | `explicit_request` | Customer autonomy must always be respected |
| Low confidence | `low_confidence` | Safety net for edge cases the rules don't cover |

#### Why Structured Output (Not Prose)?

Embedding the escalation signal in machine-readable JSON rather than natural language ("I'll transfer you now") allows:
- Reliable programmatic detection without NLP parsing of free text
- Clean separation between what the customer sees and what the backend logs
- Easy extension (e.g. routing to different agent queues by `reason`)

---

## 4. Tone and Persona

**Name:** *Bloom* (matches the clinic brand; gives the AI an identity without being gimmicky)

**Tone:** Warm, professional, concise. Modelled on a polished clinic receptionist — someone who is helpful and friendly but doesn't waste the customer's time.

**Specific choices:**

- **No hollow affirmations** — "Great question!" and "Absolutely!" are explicitly banned in the prompt (`"Never be overly effusive or use hollow filler phrases"`). These feel cheap and are strongly associated with AI chatbots. In an aesthetics/beauty context, they undermine the clinic's premium positioning.
- **Short paragraphs, plain English** — SMB customers messaging on WhatsApp or web chat expect quick, readable replies, not walls of text.
- **Name usage** — If the customer shares their name, the agent uses it. This is standard in service environments and meaningfully increases perceived warmth.
- **No jargon** — Aesthetic medicine has technical terminology (cannula, hyaluronic acid, BoNT). The agent avoids these unless the customer introduces them.

---

## 5. Lead Qualification Design

### Questions

Three questions are asked **one at a time** (sequential gating), in a natural conversational flow:

1. **Treatment interest** — determines product fit and conversion potential
2. **Experience level** — first-time vs. returning patient changes how the agent should frame next steps (e.g., recommend consultation more strongly for first-timers)
3. **Booking timeline** — urgency signal; helps the human agent prioritise follow-up

### Why These Three?

In SMB aesthetics, the key qualification axis is: *right service → right customer → right time*. These three questions map directly to those dimensions without feeling like a lengthy intake form.

### Trigger

Qualification is triggered on **buying intent signals**: asking about prices, services in detail, or booking. This avoids asking a customer who just wants opening hours to go through a funnel.

---

## 6. Conversation Summary Format

The structured summary uses a fixed schema output as a labelled text block (`SESSION_SUMMARY:`). This is intentionally simple and human-readable, making it easy to:
- Copy into a CRM
- Send as a briefing note to the human agent taking over
- Log for quality assurance

Fields:
- **Customer Intent** — captures the "why" of the conversation
- **Qualification Data** — the three lead qualification answers (or "not collected")
- **SOP Gaps** — any topics the customer raised that the SOP didn't cover; flags SOP improvement opportunities
- **Escalation Required** — binary + reason for the agent receiving the handoff
- **Recommended Next Action** — actionable, specific next step

---

## 7. Multi-Turn Memory

All conversation history is passed in full on every API call (the Gemini chat session). This gives the model full context across the session, enabling:
- Coherent follow-up handling
- Accurate qualification data collection (spread across multiple turns)
- Accurate summary generation (the model has seen the whole conversation)

---

## 8. Known Limitations and Trade-offs

| Limitation | Trade-off Made |
|---|---|
| No semantic similarity / RAG | SOP is small enough that full injection is sufficient and simpler |
| No confidence score | LLM APIs don't expose usable confidence scores; rule-based triggers are more reliable in practice |
| Escalation is permanent per session | Once escalated, the human agent owns the session; resetting mid-session would be confusing |
| No persistent storage | Session log written to local JSON; a production system would write to a database |
| Demo runs as CLI | No frontend built per assignment instructions |
