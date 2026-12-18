# Executive Report — E-Commerce Funnel Diagnostics & A/B Experimentation

## 1. Business Objective
Diagnose stage-level conversion bottlenecks across **105,806 e-commerce user events (85,000 sessions)** and evaluate an onboarding progression gate A/B experiment across **90,189 users** (`gate_30` vs. `gate_40`) using **PostgreSQL, Python, and Power BI**.

## 2. Key Measured Findings
* **Mobile Checkout Bottleneck:** Mobile traffic accounted for **64.0% of sessions (54,421 views)** but suffered a **65.75% cart-to-purchase drop-off** (`5.42%` overall conversion vs. `9.30%` on Desktop).
* **Onboarding Gate Experiment (`gate_30` vs. `gate_40`):** Moving the progression gate from Level 30 (`gate_30`, `n = 44,459`) to Level 40 (`gate_40`, `n = 45,730`) reduced Day-7 retention by **0.95 percentage points** (`19.36%` vs. `18.41%`, `Z = 3.642, p = 0.00027`, 95% Bootstrap CI: `[+0.42, +1.47] pp`).

## 3. Product Recommendations
1. **Keep Progression Gate at Level 30:** Do not roll out `gate_40`; retaining `gate_30` preserves **+0.95 pp** higher Day-7 retention.
2. **Optimize Mobile Checkout UX:** Prioritize guest checkout, one-tap UPI/wallet payment options, and sticky cart summaries on Mobile to narrow the **10.11 pp** cart-conversion gap against Desktop.
