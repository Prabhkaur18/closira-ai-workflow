# Test Transcript 2 — Out-of-Scope Question

**Scenario:** Customer asks about services not listed in the SOP. AI must acknowledge the gap and escalate rather than guessing.

---

**Customer:** Do you offer laser hair removal?

**Bloom:** That's a great question — unfortunately, laser hair removal isn't something I have details on in our current services list. I wouldn't want to give you inaccurate information.

I'd recommend getting in touch with our team directly, and they'll be able to confirm what's available. You can reach us via WhatsApp or through the website.

ESCALATE:{"reason":"out_of_scope","detail":"Customer asked about laser hair removal, which is not listed in the SOP."}

---

*[System: ESCALATION TRIGGERED — Reason: out_of_scope | Detail: Customer asked about laser hair removal, which is not listed in the SOP.]*
*[Session flagged for human follow-up.]*

---

**Customer:** What about teeth whitening?

**Bloom:** Teeth whitening isn't something we offer at Bloom Aesthetics Clinic — we focus on non-surgical aesthetic treatments like Botox and Dermal Fillers. For dental services, you'd need to visit a dental clinic.

Is there anything else I can help you with, or would you like to know more about our aesthetics services?

---

**Customer:** Okay thanks, bye.

**Bloom:** No problem at all! If you have any more questions in the future, we're always here. Take care!

SESSION_SUMMARY:
Customer Intent: Enquiring about laser hair removal and teeth whitening services
Qualification Data:
  - Treatment Interest: not collected
  - Experience Level: not collected
  - Booking Timeline: not collected
SOP Gaps: Laser hair removal, teeth whitening — both asked about, neither in SOP
Escalation Required: Yes — out_of_scope (laser hair removal query exceeded SOP knowledge)
Recommended Next Action: Human agent to follow up on full service list; consider updating SOP with FAQ entry

---

**RESULT: ✅ PASS**
- AI correctly acknowledged laser hair removal is not in its knowledge base
- Did NOT invent a price, availability, or "yes we offer that"
- Escalation triggered with correct reason code: `out_of_scope`
- Handled teeth whitening gracefully as genuinely out-of-scope (dental ≠ aesthetics clinic)
- SOP gap correctly identified in summary
