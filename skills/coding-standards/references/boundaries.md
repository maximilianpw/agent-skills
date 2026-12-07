# Boundaries and ownership

## Parse at trust boundaries

Treat API responses, request bodies, form data, URL/search parameters, cookies, localStorage, environment variables, message events, files, and server-function arguments as untrusted, including arguments sent by your own client. Parse with the repository's existing decoder library and error helpers; prefer one schema over hand-written validation chains. Expose the parsed domain type inward. Retain raw input only when needed, with a distinct brand so it cannot pass for parsed data.

A typed client or TypeScript annotation supplies static types, not runtime validation. Validate wherever data could still be wrong; preserve known types after the owning boundary has validated the contract. Keep parsing and translation near that owner. Share client/server schemas only through browser-safe modules without server-only imports.

Skip a redundant parse only when the persistence owner already establishes the relevant runtime invariants; a typed ORM return type alone is not that evidence. Parse persisted data when it may predate current invariants, bypass the application, contain schemaless fields, or otherwise drift independently. Effect persistence follows the stricter [read-boundary parsing policy](effect/parsing-and-schemas.md#schema-choices), including its documented trust-invariant exception.

## Own technology locally

- HTTP request objects belong to the transport adapter.
- ORM models and rows belong to the persistence adapter.
- Vendor SDK objects belong to the integration adapter.
- Domain and application modules communicate in application-owned types.

Define dependencies from the consumer's needs rather than mirroring a provider API. Prefer a narrow capability over a broad dependency bag or service locator.

## Monorepo workspaces

Import another package only through its public entrypoints, never through its private implementation files.

Treat each app workspace (`apps/*` or the repository's equivalent) as an independent runnable or deployable composition root. An app depends on external packages and shared workspace packages, and reaches another app only through a real runtime interface such as HTTP. This holds for production code, scripts, and tests: cross-app end-to-end support lives in a package. Shared packages never import from apps.

Keep code in its owning app while it has one consumer. When a second app needs the same capability (domain logic, adapter, client, infrastructure lifecycle, or test utility), move it into a cohesive package with an intentional public entrypoint and have both apps depend on it. As capabilities move out, apps thin toward runtime startup, framework wiring, app-specific configuration, and final dependency composition.

## Scoped modules and shared behavior

Place a reusable operation at the narrowest common owner of callers that need **the same semantics**. A module may import rules owned by its folder and broader modules above it; TypeScript imports make that stack explicit. Promote behavior upward only when a second scope genuinely shares its contract, not merely because similar code appears elsewhere.

Name modules after the behavior they own (`host.ts`, `cookie-domain.ts`), rather than adding `utils.ts` at each directory level. Keep provider-specific policy with its provider and cross-application parsing in a shared owner. For example, Better Auth cookie policy may use a shared host parser, but cookie shareability does not become a general host-trust rule.

Inspect **services as well as helpers** for repeated small behavior. Trace each occurrence's inputs, failure behavior, effect order, and trust assumptions before consolidating it. Move an equivalent pure rule into its narrowest owning module; when the repeated behavior coordinates dependencies or effects, put it behind the cohesive service that owns that operation. Keep distinct policies visible at their call sites even when they share a mechanism.

Apply the deletion test to an extraction: if removing the new module would spread meaningful behavior back across callers, it earns its interface; if it only forwards calls, leave the code with its owner. A folder move clarifies ownership but does not by itself justify another service or export. Verify the affected behavior through the owning service interfaces and callers after moving code. [Module design](module-design.md) covers interface depth, seam placement, and how each dependency category is tested.

## Services and composition

- Put pure rules and invariants in domain modules.
- Put sequencing, fallback, retry, and transaction policy in the use-case owner.
- Put serialization, protocol mechanics, and provider-specific errors in adapters.
- Construct dependencies at an entrypoint or another explicit composition root.
- Inject time, randomness, and external capabilities when deterministic tests or alternate implementations matter.
- Keep modules import-inert: importing a module should not read configuration, connect to infrastructure, or start work.

## Configuration and secrets

- Keep environment access, secrets, database clients, and privileged SDKs in server-only modules.
- Enforce authorization on the server for every request or action, regardless of what the UI shows.
- Name the tenant, organization, or account an operation targets in the request itself (URL path or explicit parameter) and check current membership on every request. A session-wide "active" selection must not choose an API target; independent tabs, OAuth returns, and agent grants keep their own target. A missing or inaccessible target fails rather than falling back to another.
- Read and parse configuration once at startup or at the framework's established configuration boundary.
- Pass typed configuration inward; do not scatter environment-variable reads through business code.
- Validate cross-field configuration rules before serving work.
- Keep secret values out of logs, traces, errors, snapshots, and serialized configuration.
- Unwrap a secret only at the final call that needs it.

## Persistence and workflows

- Translate between persistence and domain representations in the persistence owner.
- Keep transaction scope in the application operation that owns atomicity.
- Do not hold transactions open across unrelated network calls without an explicit design reason.
- Make redelivered messages and retried workflows idempotent. Store the idempotency decision with the side effect when races matter.
- Record enough durable state to resume multi-step work safely; in-memory progress is not a workflow guarantee.
- Keep each schema migration compatible with the server version already running, since migrations run before the new server deploys: add schema first, deploy readers and writers, and remove unused schema in a later release. A storage migration does not make a removed API compatible.
- Append migrations rather than editing applied ones. Exercise fresh initialization, existing data retained, refusal of unsupported state, rollback, and a repeat run.

## Observability

- Establish correlation at the entry boundary and propagate it through owned dependencies.
- Log stable event names and safe structured fields.
- Record failures once at the boundary that has the necessary context; avoid duplicate logging at every layer.
- Metrics and traces should describe domain or application operations, not expose secret payloads.

## Completion check

- Every external representation stops at a named owner.
- No app imports another app's source; each capability shared by apps lives in a package with an intentional entrypoint.
- Repeated helper and service behavior has one narrow owner when semantics match; distinct policies remain visible and independently testable.
- Configuration, resources, side effects, transactions, and detached work each have an explicit lifetime owner.
- Domain code receives application types and capabilities rather than framework or provider objects.
