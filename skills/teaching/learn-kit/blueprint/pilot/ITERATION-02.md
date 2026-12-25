# Gap audit + iteration 02 (coverage)

## Gaps found

1. **Diagnostic coverage**: GPU and Git only had diagnostic items for 2/4 nodes;
   English 3/4. This contradicted the pilot plan and made the blind-spot map
   incomplete.
2. **Formal posttest/transfer coverage**: GPU/Git had formal post evidence for
   1/4 nodes; English 2/4. The UI already counted practice as post evidence,
   but the formal post loop was thin.
3. **QA pipeline did not fail on either gap**, so future blueprints could ship
   without diagnostic/posttest coverage.
4. **Dry-run pilot covered only two domains** (GPU + Git); English writing was
   missing from the automated smoke analysis.
5. **Real learners are still missing** (external; cannot be recruited by a
   script). The pilot plan is ready in `pilot/PILOT-PLAN.md`.

## Changes made

- Added missing items (with source citations) so **every node now has at least
  one diagnostic item and one formal posttest/transfer item** in all three pilot
  blueprints:
  - GPU: Q7–Q11; Git: Q7–Q11; English: Q8–Q10.
- Added two hard QA gates in `authoring/pipeline.py`:
  `诊断节点覆盖` and `正式后测/迁移节点覆盖`.
- Added English to `pilot/run_dry_pilot.py`; dry-run reports now cover all 3 domains.
- Rebuilt all HTML and adapted HTML; E2E updated for the new question counts.
