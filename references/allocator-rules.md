# Recovered allocator rules

## Physical classes and capacities

The executable uses class 0 for GPRs, class 1 for FPRs, and class 9 for AltiVec VRs. Class 9 is normally dormant under `-proc gekko`. The driver processes VR, then GPR, then FPR.

GPR `r1`, `r2`, and `r13` are not allocatable. The baseline GPR capacity is therefore 29. FPR capacity is 32. Normal low-color preference and fallback order are:

| Class | Normal preference | Fallback preference |
|---|---|---|
| GPR | `r0,r3..r12` | `r31..r14` |
| FPR | `f0..f13` | `f31..f14` |
| VR | `v0..v19` | `v31..v20` |

A call adds fixed conflicts with 11 volatile GPR colors or 14 volatile FPR colors for each value live across that call. This leaves 18 nonvolatile choices in either class, so a 19-value crossing clique reaches spill pressure.

## Virtual values and coalescing

Virtual IDs begin at 32 and increment when the post-optimization IR creates values. They do not encode lexical declaration order. Optimizer transformations, scheduler order, expression shape, inlining, volatile objects, address-taking, and pragmas can change which values reach allocation and their IDs.

Compatible copies are coalesced with union-find aliases. An alias follows its root's physical color and does not consume a separate color.

## Liveness and interference

For each class, backward transfer is:

```text
live_in = use U (live_out - def)
```

Overlapping values interfere. Non-overlapping values may reuse the same physical color. Calls and raw inline-asm registers add fixed physical neighbors. ABI inputs and outputs are preassigned constraints.

CR fields, CTR, LR, and XER are special instruction constraints, not colors in the GPR/FPR graph. A value feeding `mtctr` still uses an ordinary GPR until that instruction. Varargs can impose `cr1.eq`; `r2` and `r13` remain fixed small-data bases.

## Simplification

The allocator scans virtual IDs upward from 32. It removes any node whose current degree is below the class's current free-color count, decrements neighbor degrees, and pushes the removed node at the head of the coloring list. It repeats until stable.

Because insertion is at the head, an ascending removal scan often yields a reversed coloring order.

If no low-degree node exists, the allocator removes a speculative spill candidate minimizing:

```text
spill_cost / current_degree
```

Cost accumulates by flow region:

```text
flow_weight * (2 * uses + definitions)
```

Equal scores choose the highest virtual ID. Replacement values created by spill rewriting are protected on subsequent attempts using the pre-spill virtual-count threshold.

Speculative removal does not guarantee a final memory spill: the node can still obtain a color when processed after its neighbors.

## Coloring and fallback

For each node in simplify-list order, clear already-colored neighbor colors from the normal mask and choose the lowest legal color. If none remains, reserve the first unused fallback color in descending order.

Fallback reservation is global and immediate for the pass. If fallback is exhausted, mark the node spilled, insert class-specific spill code, rebuild liveness and interference, and retry. Spill rewriting can create and renumber values, so allocation after a spill is not the original assignment plus loads and stores.

## Special cases

- Allocator-created 64-bit integer halves receive two independent GPR allocations. There is no adjacency or parity rule. ABI pairs are aligned separately by ABI preassignment.
- Address-taken and volatile objects receive stack homes rather than existing solely as colored values.
- Named inline-asm operands require `register` but allocate normally; raw physical registers create fixed constraints.
- Using nonvolatile colors creates save/restore obligations. In tested game-code probes, five contiguous GPR saves switch to `stmw`/`lmw`; FPR saves remain individual.
- Final peephole and scheduling work can change emitted instruction order after the graph decisions.

