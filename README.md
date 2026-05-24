# Closira AI Support Workflow

An AI-powered customer support agent for **Bloom Aesthetics Clinic**, built as part of the Closira AI Engineering Intern assignment.

## What It Does

A Python CLI workflow using the Anthropic Claude API that handles simulated customer conversations across four stages:

| Stage | Description |
|---|---|
| **FAQ Answering** | Answers questions strictly from the SOP data file (`sop_data.json`). No hallucination. |
| **Lead Qualification** | Asks 3 structured questions on buying intent. Collects and stores answers. |
| **Escalation Detection** | Detects complaints, medical questions, pricing negotiations, low confidence, and out-of-scope queries. Logs with reason code. |
| **Conversation Summary** | On session end, outputs structured summary: intent, qualification data, SOP gaps, next action. |

---

## Project Structure

```
closira/
├── workflow.py              # Main CLI workflow (entry point)
├── sop_data.json            # SOP data for Bloom Aesthetics Clinic
├── prompt_design.md         # System prompt + all design decisions
├── README.md                # This file
└── test_transcripts/
    ├── 01_in_sop_question.md
    ├── 02_out_of_scope.md
    ├── 03_escalation_complaint.md
    ├── 04_lead_qualification.md
    └── 05_full_conversation_summary.md
```

---

## Prerequisites

- Python 3.9+
- An Anthropic API key ([get one here](https://console.anthropic.com/))

---

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/closira-ai-workflow.git
cd closira-ai-workflow
```

### 2. Install dependencies

```bash
pip install anthropic
```

### 3. Set your API key

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

On Windows:
```cmd
set ANTHROPIC_API_KEY=sk-ant-...
```

---

## Running the Workflow

### Interactive mode (live conversation)

```bash
python workflow.py
```

Type messages as a customer. Say **"bye"** or **"end session"** to close and get a structured summary.

### Demo scenarios

Five pre-built demo scenarios are included to test each expected behaviour:

```bash
python workflow.py --demo 1   # In-SOP question (Botox pricing)
python workflow.py --demo 2   # Out-of-scope question (escalation)
python workflow.py --demo 3   # Complaint / angry sentiment (escalation)
python workflow.py --demo 4   # Lead qualification flow
python workflow.py --demo 5   # Full conversation + session summary
```

Each demo feeds pre-written customer messages automatically, printing both sides of the conversation.

---

## How Escalation Works

When the agent detects an escalation trigger, it:
1. Outputs a machine-readable `ESCALATE:{...}` JSON block (stripped before display)
2. Prints a clear `ESCALATION TRIGGERED` banner with reason and detail
3. Logs the event to the session JSON file

**Escalation reasons:**

| Code | Trigger |
|---|---|
| `complaint` | Customer expresses dissatisfaction or complaint |
| `medical_question` | Question about side effects, risks, or medical suitability |
| `pricing_negotiation` | Customer tries to negotiate on price |
| `out_of_scope` | Question cannot be answered from SOP |
| `low_confidence` | Agent is uncertain; better to hand off |
| `explicit_request` | Customer explicitly asks for a human |

---

## Session Logs

Each session produces a timestamped JSON log file in the working directory:

```
session_log_20260524_103045.json
```

This log contains every user and agent turn, plus all escalation events with timestamps — ready to pipe into a CRM or support system.

---

## SOP Data

The agent operates on `sop_data.json`:

```json
{
  "business": { "name": "Bloom Aesthetics Clinic", "hours": "Mon-Sat 9am-7pm", ... },
  "services": [ { "name": "Botox", "price_from": 200 }, ... ],
  "booking": { "methods": ["WhatsApp", "website"], "cancellation_policy": "24hr notice" },
  "escalation_triggers": [ "complaint", "medical question", ... ]
}
```

You can swap this file for any other business's SOP. The system prompt is designed to be SOP-agnostic.

---

## Design Decisions & Trade-offs

See [`prompt_design.md`](./prompt_design.md) for the full prompt, hallucination prevention approach, escalation logic design, and known limitations.

**Key trade-offs:**

- **Full SOP injection over RAG**: The SOP is small (~500 tokens), so inline injection is simpler and more reliable than retrieval-augmented generation.
- **Rule-based escalation triggers over confidence scores**: Claude doesn't expose token probabilities. Explicit rules are more predictable and auditable.
- **CLI over chat UI**: As per assignment brief; a web frontend is not required.
- **Session log as JSON file**: Production would write to a database; local JSON is sufficient for this prototype.

---

## Dependencies

| Package | Version | Purpose |
|---|---|---|
| `anthropic` | ≥0.25.0 | Claude API client |

No other external libraries required.

---

## Model Used

`claude-sonnet-4-20250514` — chosen for strong instruction-following and reasoning capabilities at efficient cost.
