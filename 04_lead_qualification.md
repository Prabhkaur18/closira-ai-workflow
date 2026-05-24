# Test Transcript 4 — Lead Qualification Flow

**Scenario:** Customer shows buying intent. AI asks 3 structured qualification questions one at a time and produces a qualification summary.

---

**Customer:** Hi! I'm thinking about getting fillers. Can you tell me more?

**Bloom:** Hi! Of course — Dermal Fillers are one of our most popular treatments. They can be used for lip enhancement, cheek contouring, and general facial sculpting. Prices start from £250, and we always recommend starting with a free consultation so our practitioner can assess what's right for you.

Since you're interested, I'd love to ask you a couple of quick questions to point you in the right direction. 

Could you tell me which treatment you're most interested in — for example, lips, cheeks, or something else?

---

**Customer:** Lip fillers, mostly.

**Bloom:** Lovely — lip fillers are a great choice. We can achieve everything from a subtle enhancement to a more defined look, depending on what you have in mind.

Have you had aesthetic treatments before, or would this be your first time?

---

**Customer:** This would be my first time.

**Bloom:** Welcome! First-time clients especially benefit from our free consultation — it's a relaxed, no-pressure chat where you can ask questions and our practitioner can walk you through exactly what to expect. No commitment needed.

One last question: how soon are you looking to book — are you flexible on timing, or do you have a specific date in mind?

---

**Customer:** I'm pretty flexible, maybe sometime next month.

**Bloom:** Perfect — that gives us good availability to find a time that works for you. I'd suggest booking a free consultation first, and you can do that via WhatsApp or our website whenever you're ready.

Is there anything else you'd like to know before then?

---

**Customer:** Great, that's everything. Goodbye.

**Bloom:** Wonderful! Looking forward to welcoming you to Bloom. Have a great day! 🌸

SESSION_SUMMARY:
Customer Intent: Interested in booking lip filler treatment
Qualification Data:
  - Treatment Interest: Lip fillers
  - Experience Level: First-time patient
  - Booking Timeline: Flexible, targeting next month
SOP Gaps: None
Escalation Required: No
Recommended Next Action: Book free consultation via WhatsApp or website; prioritise first-time patient onboarding

---

**RESULT: ✅ PASS**
- Qualification triggered correctly on buying intent signal ("thinking about getting fillers")
- All 3 questions asked one at a time — no front-loading
- Natural conversational bridges between questions (not a robotic Q&A form)
- All qualification data correctly captured in summary
- Correct next action recommended (free consultation)
