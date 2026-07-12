# Register-mismatch workflow

## Triage

1. Verify compiler hash and flags.
2. Locate the first meaningful assembly divergence.
3. Decide whether the divergence is only a physical-register permutation.
4. If opcodes, loads, branches, or instruction order differ, inspect types, expression shape, optimization, and scheduling before blaming coloring.
5. Draw live ranges around the divergence and mark calls, ABI locations, stack homes, and special-register operations.
6. Identify values that can coalesce or reuse a color because they do not overlap.
7. Apply simplify and color order; then consider spill costs if pressure exceeds capacity.
8. Test one minimal source rewrite and verify with objdiff.

## Evidence hierarchy

Prefer, in order:

1. Output from the exact Melee compiler executable and flags.
2. Recovered executable logic for class tables, simplify, spill selection, and coloring.
3. Controlled paired probes that alter one variable.
4. Patterns from neighboring matched Melee functions.
5. Source-order folklore only as a hypothesis to test.

## Source rewrites worth testing

- Swap independent expression subtrees when destructive target choice differs.
- Reorder locals only if both survive optimization and their live ranges overlap.
- Change initialization placement to alter a branch join or live-range boundary.
- Introduce or remove a semantically redundant temporary to test coalescing.
- Match signedness and width to the target opcode before tuning allocation.
- Use `volatile` only when the target genuinely has a stack home and memory traffic.

Do not retain non-idiomatic casts, hardcoded offsets, fake volatility, or dead operations unless they reflect the original program and remain acceptable upstream.

## Verification

A successful `ninja` build is insufficient because unlinked objects can still mismatch. Generate an objdiff report (`ninja changes`, `ninja changes_all`, or `objdiff-cli report generate`) and require `100.0` for the target with no regressions.

