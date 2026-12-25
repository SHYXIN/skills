# Pilot iteration 01 · from dry-run findings

Date: 2026-12-25 · Data: automated dry-run (simulated answers, not humans)

## Findings

1. **Diagnostic coverage is narrow.** Both GPU (concept) and Git (procedure)
   diagnostic sets answer only 2 of 4 nodes. N3/N4 appear as `unassessed`, so the
   blind-spot map cannot tell “unknown” from “not measured”.
2. **Formal posttest/transfer coverage is narrow.** GPU/Git only have one formal
   posttest/transfer item (N4); practice items (N1–N3) carry most post-learning
   evidence. With the original overview formula (posttest+transfer only), the
   front-end “Pre → Post” panel would show post evidence for only 1/4 nodes.
3. **Rubric tasks are the main mastery risk.** The simulated partial rubric
   (0.5) left N4 at 50% (learning), while objective items were mastered.
4. **Review timing needs a follow-up session.** Mastered nodes enter the 1/3/7/14
   review queue, but nothing is due on the same day; a real pilot needs Day 3/7
   return data to measure retention.

## Change made in round 01

- HTML overview now computes **学后证据 = practice + posttest + transfer**
  (`web/app.js`), and labels the comparison/metric accordingly; it no longer
  treats only formal posttest items as post evidence. This makes the pre/post
  loop cover all nodes with post-learning evidence (4/4 in both dry-runs) while
  pilot reports still expose formal-post coverage separately (1/4).
- Dry-run reports are saved under `pilot/reports/pilot-dry-run-*.md`.

## Next changes to validate with real learners

- Add diagnostic items for unassessed nodes (or reduce blueprint scope) — a
  content change requiring real learner data before finalizing.
- Add a rubric calibration/worked example where rubric tasks drive mastery.
- Measure Day 3 and Day 7 review return and retention in the 5–10 learner pilot
  (`pilot/PILOT-PLAN.md`); current dry-run only verifies queue creation.
