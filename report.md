# Memo to the CFO: Zippto night delivery
**Decision:** do not scale nights as they are. End blanket free night delivery and trial fixes in Hyderabad and Gurugram.

**Evidence**
1. Night orders lose ₹21.52 each after store cost; every other hour band earns about ₹94 to ₹101.
2. The loss is concentrated in Hyderabad (−₹52.14) and Gurugram (−₹50.65); Mumbai (−₹9.41) and Bengaluru (−₹1.77) are near break-even.
3. Free delivery raised night orders 14.86% overall, but the weekly lift faded from 37% to 0% by the last week, and it cost ₹7.47 margin per user before store cost.

**Actions:** close two night stores each in Hyderabad and Gurugram as a trial; keep Mumbai and Bengaluru; review weekly for 4 weeks.

**Risks**
- Closing stores may lose customers, including their day orders.
- Only 8 weeks of night data; demand and the faded lift may change.
- Refunds are not deducted from margin; deducting them gives night −₹24.36.

# AI judgment
- **Where AI helped:** I did the early cleaning in pandas with AI help, then ran, debugged and deployed the project. AI wrote the SQL, dashboard, experiment tests, forecast and memo draft.
- **How it was checked:** my own pandas counts matched the AI's delivered orders (316,981), night share (16.89%) and order values (₹475.08, ₹575.30).
- **Where AI was wrong:** its first version showed refunds as zero, because refund IDs end in -R and did not match the orders. This was fixed by removing -R before joining.
