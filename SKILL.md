---
name: melee-mwcc-register-skill
description: Diagnose and predict MetroWerks CodeWarrior GC/1.2.5n register allocation for Super Smash Bros. Melee. Use when matching Melee C to PowerPC assembly, explaining GPR/FPR register-order differences, live-across-call allocation, spills, save/restore sets, declaration- or expression-order effects, scheduler-driven mismatches, coalescing, inline-assembly constraints, or source changes intended to improve an objdiff register mismatch.
---

# Melee MWCC Register Allocation

Use the recovered allocator rules as a decision procedure, not as a claim that C declaration order maps directly to physical registers.

## Diagnose a mismatch

1. Confirm that the target uses GC/1.2.5n and the normal Melee profile. Read `references/melee-profile.md` for the exact flags and library exceptions.
2. Compare expected and actual assembly. Separate register renaming from instruction selection, scheduling, missing operations, stack layout, and symbol differences.
3. Identify the values live at every mismatching instruction. Record calls, ABI inputs/results, volatile or address-taken objects, inline asm, and CR/CTR/LR/XER constraints.
4. Reason about post-optimization virtual values. IDs start at 32 in creation order after optimization and scheduling; source declaration order is only indirect evidence.
5. Account for copy coalescing and interference. Non-overlapping values can reuse a color. A value crossing a call conflicts with volatile colors for that value only.
6. Apply simplify, spill selection, and coloring rules from `references/allocator-rules.md`. Use `scripts/regalloc_explain.py` for capacities, preference orders, and spill-cost arithmetic.
7. If the graph rules do not explain the output, investigate upstream optimizer, expression-tree, scheduler, pragma, or instruction-selection changes before tuning declarations.
8. Make the smallest semantic-preserving source change and verify with the real compiler and objdiff. Prefer real project types and mergeable C; never introduce raw-offset casts merely to steer registers.

## Choose source-level experiments

Try one controlled change at a time:

- Reorder independent expressions or declarations only when it plausibly changes post-optimization creation order or overlap.
- Shorten or extend a live range with an equivalent expression shape.
- Preserve or eliminate a copy to test coalescing.
- Reshape a branch or expression tree when scheduling or destructive target choice differs.
- Check signedness, width, volatile qualification, and address-taking when instruction selection or stack homes differ.
- Treat calls and raw inline-asm registers as fixed conflicts, not global bans on volatile registers.

Do not assume that a clean build proves a match. Generate or inspect an objdiff report and require the function to reach 100%.

## Interpret common patterns

- A leaf temporary normally prefers `r0,r3..r12` or `f0..f13`, subject to neighbors and ABI constraints.
- A call-crossing value cannot use the corresponding volatile colors and commonly enters descending nonvolatile fallback: `r31..r14` or `f31..f14`.
- Nineteen mutually interfering call-crossing GPR or FPR values exceed the 18 nonvolatile choices and create spill pressure.
- Reversed-looking assignments often arise because ascending virtual IDs are removed and pushed at the head of the simplify list.
- Equal spill scores select the highest virtual ID. Hot-loop uses increase spill cost and can preserve a value that would otherwise spill.
- A changed final instruction order can be scheduling or peephole output rather than a different graph-color decision.
- Nonvolatile colors imply save/restore obligations; five contiguous GPR saves switch to `stmw` in the tested profile.

## References

- Read `references/allocator-rules.md` for the recovered executable-backed algorithm and architectural constraints.
- Read `references/melee-profile.md` for compiler identity and exact flags.
- Read `references/mismatch-workflow.md` for a compact objdiff triage checklist and evidence boundaries.

