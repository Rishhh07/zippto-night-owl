# Memo to the CFO: Zippto night delivery
**Verdict:** nights lose money today (₹21.52 per order; day orders earn ₹97.17). Fix it; do not scale it as it is.

**Why**
- Since 28 Sep, nights are 16.89% of orders, with a lower order value (₹475 vs ₹575).
- Each night order also carries a ₹58 rider cost and a share of the ₹2,300 store-night cost.
- Loss is concentrated in Hyderabad (−₹52.14) and Gurugram (−₹50.65). Mumbai (−₹9.41) and Bengaluru (−₹1.77) are near break-even.
- Service is not the problem: night on-time is 80.31% vs 66.58% by day. Night refunds are higher (2.72% vs 1.81%).

**Growth's habit claim:** 85.72% of night customers ordered at night at least twice. That shows repeat use, not that nights add profit.

**Free delivery:** +14.86% night orders per user (0.747 vs 0.650), but ₹7.47 less margin per user before store cost.

Both effects are statistically significant (Welch t-test), and the two groups ordered similarly before launch. The simulator assumes no customers are lost, so its results are a best case.

**Actions**
1. End blanket free delivery at night.
2. Trial closing the weakest night stores in Hyderabad and Gurugram, and track lost customers.
3. Keep Bengaluru and Mumbai, and review margin per store-night every week for 4 weeks.

**Assumption:** margin follows the cost sheet and does not deduct refunds. Deducting them gives night −₹24.36 and day ₹94.88.
