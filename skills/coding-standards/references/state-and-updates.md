# State and updates

## Store each fact once

Derive every value that should change when its inputs change; store only historical facts. A cart's total is derived from its items; a receipt's amount paid is a fact frozen at checkout.

```ts
// Before: total is a second copy of items, free to disagree
type Cart = { items: Item[]; total: number }

// After: derived on demand; the receipt records what was actually charged
type Cart = { items: Item[] }
const total = (cart: Cart) => cart.items.reduce((sum, i) => sum + i.price * i.qty, 0)
type Receipt = { items: Item[]; paid: number }
```

A private cache that can be rebuilt from its source is fine; give it one owner and an invalidation rule.

## Model only legal states

Represent structural states as a discriminated union instead of independent flags and optional fields. Parse value invariants (IDs, emails, amounts) once at their boundary, as [Boundaries](boundaries.md#parse-at-trust-boundaries) describes, so inner code receives proof instead of re-validating.

```ts
// Before: 8 combinations, 3 legal
type Signup = { loading: boolean; user?: User; error?: string }

// After: only the legal states exist
type Signup = { state: "loading" } | { state: "done"; user: User } | { state: "failed"; error: string }
```

## Return decisions, perform effects at the edge

Put complex or stateful rules in pure functions that take inputs (including the current time) and return a decision value. The surrounding shell fetches inputs and performs the effect. Property tests, table tests, and simulations then need no infrastructure. Leave trivial glue as it is.

```ts
const reminder = (inv: Invoice, now: number): "none" | "nudge" | "final" =>
  inv.paid || now < inv.dueAt ? "none" : now < inv.dueAt + 7 * DAY ? "nudge" : "final"

async function remind(id: string) {
  const inv = await db.invoices.get(id)
  const kind = reminder(inv, Date.now())
  if (kind !== "none") await mailer.send(inv.email, kind)
}
```

## Replace whole values; send events from concurrent writers

When one owner holds the full state, set the whole value rather than applying incremental steps. Retries become safe, undo is trivial, and a crash cannot leave half a change.

```ts
// Before: a retry inserts twice; a crash between calls leaves half a change
await layout.insert(dashboard, 1, chart)
await layout.remove(dashboard, 3)

// After: declare the result
await layout.set(dashboard, [header, chart, table])
```

When several writers contribute to one value (counters, spend, logs), a whole-value write erases the others. Send idempotent deltas or events with a deduplication ID instead, as [Boundaries](boundaries.md#persistence-and-workflows) requires for retried work.

```ts
await spend.record({ id: chargeId, account, cents: 500 })
```

## Keep axes independent

Give each independent concern its own named parameter. Copy-pasted siblings per combination, one flag that controls two concerns, and positional boolean tails all braid axes together.

```ts
// Before: a sibling per combination, then a boolean tail for the rest
exportUsersCsv(); exportUsersJson(); exportOrdersCsv()
exportData("orders", true, false)

// After: one named argument per axis
exportData({ table: "orders", format: "csv", gzip: true })
```

Prefer one regular, composable call shape over convenience wrappers or sugar that reads like English.
