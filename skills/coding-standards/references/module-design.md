# Module design

Design deep modules: a lot of behavior behind a small interface, placed at a seam where something really varies, and tested through that interface. Depth gives callers leverage and maintainers locality.

## Vocabulary

Use these terms consistently in plans, reviews, and subagent briefs.

- **Module:** anything with an interface and an implementation, at any scale: a function, class, package, or vertical slice.
- **Interface:** everything a caller must know to use the module correctly: types, invariants, ordering constraints, failure modes, required configuration, and performance characteristics. It is wider than a type signature or a TypeScript `interface`.
- **Depth:** behavior a caller or test can exercise per unit of interface it must learn. A **shallow** module's interface is nearly as complex as its implementation. Measure depth as leverage, not as a ratio of implementation lines, which rewards padding.
- **Seam:** the place where behavior can change without editing that place; where a module's interface lives.
- **Adapter:** a concrete implementation that fills a seam, such as a Postgres repository or an in-memory fake.
- **Secret:** the changeable decision a module hides: storage, wire format, key layout, TTL, retry policy, or vendor.

## Make modules deep

- Hide one changeable decision per module. Count the callers that must change when that decision changes; each is a leak. `sessions.save(userId, session)` hides the store, key layout, encoding, and TTL that `` redis.set(`session:${id}`, JSON.stringify(session), "EX", 3600) `` spreads across callers.
- Shrink the interface before adding to it: fewer entry points, simpler parameters, more complexity handled inside.
- Apply the deletion test: if deleting a module makes its complexity reappear across callers, it earns its interface. A module that only forwards calls is a fake seam; delete it and call the dependency directly.
- Keep internal structure out of the interface. A deep module may be built from small parts with **internal seams** used by its own tests; do not expose them through the external interface for those tests.

## Place seams where something varies

One adapter means a hypothetical seam; two adapters (typically production and test) make it real. Do not add a port, interface, or injection point until a second adapter is justified.

Classify each dependency of a module being designed or deepened. The category decides how the module is tested across its seam:

| Dependency | Seam and test strategy |
| --- | --- |
| In-process: pure computation or in-memory state | No adapter. Merge shallow parts and test through the new interface directly. |
| Local-substitutable: has a local stand-in such as PGLite or an in-memory filesystem | Keep the seam internal; run the stand-in in the test suite. |
| Remote but owned: your own services across a network | Define a port at the seam with a production transport adapter and an in-memory test adapter, so the logic stays in one module even when deployed across a network. |
| True external: third-party services such as Stripe or Twilio | Inject the dependency as a port; tests supply a fake adapter that honors the provider contract. |

## Test at the interface

The interface is the test surface: callers and tests cross the same seam. Tests should survive internal refactors; one that must change when only the implementation changes is testing past the interface.

When deepening shallow modules, replace their tests rather than layering new ones on top. Write tests at the deepened interface, then delete the old unit tests on the absorbed parts once the new tests cover their behavior.

## Design from call sites

1. Write the real call sites with real data before any implementation or type scaffolding.
2. List the use cases, including failure, timeout, and cancellation. For each, separate **what** (the pure rule), **who** (product or role), **when and where** (timing, concurrency, storage), and **how** (mechanism). Where these pull apart are the seams; where two are braided together is a design flaw to untangle (see [State and updates](state-and-updates.md#keep-axes-independent)).
3. Change one thing at a time. The shape is settled when every use case reads cleanly as a call site.

For an interface that matters, design it twice: the first idea is rarely the best. Write the constraints, dependency categories, and a rough code sketch, then have three or more parallel read-only subagents (when the harness and global policy allow them) each propose a radically different interface under a different constraint:

- minimize the interface to one to three entry points;
- maximize flexibility for many use cases;
- make the most common caller trivial;
- design around ports and adapters for cross-seam dependencies.

Each proposal gives the interface (with invariants, ordering, and failure modes), a usage example, what it hides, its dependency strategy, and its trade-offs. Compare them by depth, locality, and seam placement, then recommend one design or a hybrid. Be opinionated rather than presenting a menu.

## Audit existing structure

Pin a commit, then review by lens (one or two principles from this file or [State and updates](state-and-updates.md) per pass), by area, or both. Several passes flagging the same spot is a strong ranking signal. Try to disprove each finding first: a guard, test, or comment may make it intentional. Report only findings that survive, each with file and line at the pinned commit, grouped into small focused refactors.
