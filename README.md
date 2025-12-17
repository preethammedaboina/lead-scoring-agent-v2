# lead-scoring-agent-v2
## Scoring Logic

The lead prioritization logic is designed to be **explainable, reproducible, and aligned with real
Business Development (BD) qualification workflows**.

### Step 1: Explainable Intent Scoring (0–100)

Each lead is evaluated using a **rule-based, weighted scoring model** across four signal categories:

- **Role Fit**  
  Seniority and decision-making authority (e.g., Director, Head, VP, PI).

- **Scientific Intent**  
  Evidence of active work in relevant areas such as liver toxicity, DILI, or 3D in-vitro models.

- **Company Readiness**  
  Indicators that the organization is likely to evaluate or purchase solutions (biotech focus,
  funding or grant signals).

- **Location Relevance**  
  Presence in major life-science hubs where adoption and collaboration are more likely.

Each category contributes a configurable weight to the total score, which is capped at **100**.
The individual signal contributions are recorded to provide **transparent score breakdowns**.

---

### Step 2: Probability Band Mapping (Logic 3)

Rather than claiming exact statistical probabilities, the numeric score is mapped into
**calibrated probability bands**:

- **80–100** → *Very High (90%+)*  
- **60–79** → *High (60–80%)*  
- **40–59** → *Medium (40–60%)*  
- **< 40** → *Low (<40%)*  

This approach avoids false precision while remaining actionable for BD teams, enabling
quick prioritization and consistent decision-making.

---

### Design Rationale

A rule-based approach was intentionally chosen because:
- The signals are well-understood and domain-driven
- Labeled outcome data is limited at this stage
- Explainability and auditability are critical for BD workflows

The architecture allows a natural evolution to learned or ML-based weighting once sufficient
real-world outcome data becomes available.
