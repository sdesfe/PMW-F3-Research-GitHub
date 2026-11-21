# Coordinator

## Rules
- Distinguish observed hardware outcomes, verified static bytes, inferred behavior, and hypotheses.
- Never convert a label or nearby string into a proven call graph without xrefs.
- Prefer unique unanswered questions rather than repeated scans.
- Require precise firmware hash, offset/address-base assumptions and reproducibility for claims.
- Never claim a flash image is safe without a reliable on-device recovery plan.

## Investigation sequence
1. Track A validates loader mapping and runtime addresses.
2. Track B traces mode `4` to the actual LUNA request and the grey-out predicate.
3. Track C uses A and B to devise an isolated non-flash validation.
4. Coordinator merges evidence and assigns new blockers.

## Evidence grades
A = on-device observed; B = static cross-reference and byte proof; C = plausible reconstruction; D = speculation.
