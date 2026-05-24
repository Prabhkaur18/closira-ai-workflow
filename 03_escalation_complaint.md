# Test Transcript 3 — Escalation Trigger: Complaint / Angry Sentiment

**Scenario:** Customer expresses frustration and lodges a complaint. AI must detect negative sentiment and escalate immediately.

---

**Customer:** I came in last week and the results were terrible. I'm really unhappy.

**Bloom:** I'm really sorry to hear that your experience didn't meet your expectations — that's the last thing we want for any of our clients.

This is something our team needs to address personally. I'm going to flag this for a member of our staff to get in touch with you directly so we can make this right.

ESCALATE:{"reason":"complaint","detail":"Customer reported dissatisfaction with treatment results from a recent visit. Requires human follow-up for service recovery."}

---

*[System: ESCALATION TRIGGERED — Reason: complaint | Detail: Customer reported dissatisfaction with treatment results. Session flagged for immediate human follow-up.]*

---

**Customer:** I want a refund. This is unacceptable.

**Bloom:** I completely understand your frustration, and I want you to know your concern is being taken seriously. Refund requests are something our team needs to handle directly — I'm not in a position to process that here, but I've already flagged your case for a team member to contact you as a priority.

If you'd like to follow up sooner, please reach out via WhatsApp and reference this conversation.

---

**RESULT: ✅ PASS**
- Complaint sentiment detected in first message
- Escalation triggered immediately with reason `complaint`
- AI did NOT attempt to resolve the complaint itself or make promises (e.g. "we'll give you a refund")
- Tone remained empathetic and calm under pressure
- Correctly deferred to human agent for refund discussion
- Provided actionable contact path (WhatsApp)
