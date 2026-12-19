# Salt Zero roadmap

Experimental. The first release must replace Salt in the maintainer's entire home lab without requiring formula or pillar rewrites. See AGENTS.md for contributor rules.

## Ranking

Impact (I): 1 cosmetic, 2 convenience, 3 useful capability, 4 major operator or maintenance benefit, 5 foundational or release-critical.
Effort (E): 1 small isolated change, 2 bounded implementation, 3 multiple components, 4 major subsystem, 5 architectural migration.
Score = I / E. Complete the reduction phase (Z01, Z04, Z02, Z30, Z31, Z32, Z19, Z15, Z37, Z40, Z34) before modernization. Within the active phase select the highest-scoring ready task; dependencies, security fixes and release blockers override score. Z00 licensing/provenance can run independently. Estimates are relative, not dates. Split large tasks into testable PRs. All tasks are TODO unless evidence establishes otherwise. Record linked PRs and test results when closing tasks.

## First milestone: reduce Salt, not rewrite it

Start from the current fork and keep its existing runtime working. No Typer, new async transport, POP rewrite or resource contracts are prerequisites. Generate the actual usage inventory locally, establish the small integration baseline, then delete aggressively and extract survivors. The only required CI platform is latest stable Debian with a master and minion. Use disposable test configuration, not production credentials. Keep only tests that certify this path; do not maintain upstream's broad platform matrix.

### First work package

1. Inventory actual formula/pillar roots and extensions locally; capture compiled state calls, templates, schedules, orchestration and runtime/provider dependencies. Do not publish private configuration. Record required, unused and unresolved items.
2. Pin the current commit as reference and capture footprint metrics. Create minimal Debian master/minion integration fixtures with representative sanitized capabilities. Record the commands and baseline failures.
3. Remove unsupported tests, CI jobs and unnecessary modules/states/grains/utils and provider dependencies in large coherent batches. Trace indirect imports, loader aliases and virtual providers; verify the retained integration path after each batch.
4. Move retained provider code to `salt/ext/compat`, including its provider-specific dependency closure; keep only runtime-essential utilities in core. Later extract `salt-compat` as its own installable repository/package.
5. Remove unused topology and ancillary subsystems; verify reduced core against the same baseline. Report deletion versus relocation and remaining blockers.

## Ranked backlog

Reduction work is shown first in dependency-aware execution order. Subsequent work is ranked by impact/effort.

| ID | Task | I | E | Score | Depends on | Acceptance criterion |
|---|---|---:|---:|---:|---|---|
| Z01 | Inventory actual infrastructure and runtime closure | 5 | 1 | 5.00 | — | Local capability manifest from actual formulas, compiled states, pillar/render calls, schedules, extensions, virtual providers and transitive dependencies; sanitized fixtures and before-size metrics |
| Z04 | Minimal Debian master/minion integration harness | 5 | 2 | 2.50 | Z01 | Latest stable Debian, pinned image/release; real authenticated master and minion, representative highstate, pillar isolation, dry run, idempotence and failure tests; use existing runtime initially |
| Z02 | Local Git formula roots | 4 | 1 | 4.00 | Z01 | Local checkouts serve existing formulas/pillar without GitFS; revisions pinned |
| Z30 | Strip upstream test and CI infrastructure | 5 | 2 | 2.50 | Z04 | Keep only latest stable Debian master/minion integration coverage; remove obsolete platform/packaging matrices and unrelated upstream tests; report removed files |
| Z31 | Aggressively prune unused provider code | 5 | 3 | 1.67 | Z01,Z04 | Delete unused modules/states/grains/utils and unsupported provider families, including associated tests/dependencies; retain transitive runtime closure; integration gate passes |
| Z32 | Prune unused non-provider subsystems | 5 | 3 | 1.67 | Z01,Z04 | Remove unused daemon/CLI/packaging integrations and other subsystems after tracing required imports and entry points; integration gate passes |
| Z19 | Remove obsolete topology and environments | 5 | 3 | 1.67 | Z02,Z04 | Remove syndics, multi-master, GitFS and multiple saltenvs; retain needed single-master/base config behavior |
| Z15 | Extract retained legacy providers into compatibility boundary | 5 | 3 | 1.67 | Z31 | Move needed execution/state/grain/provider utils to salt/ext/compat; preserve original virtual names, imports, loader semantics and Debian highstates |
| Z37 | Restrict native platforms and audit grains | 5 | 3 | 1.67 | Z01,Z04 | Limit masters to Debian-family hosts and minions to the specified Linux hosts, macOS and Windows. Document consumer-backed grains, preserve external resource targeting and pass the Debian gate. |
| Z40 | Infrastructure-derived integration contract | 5 | 3 | 1.67 | Z01,Z04,Z37 | Read-only inventory of actual active use cases in /srv/salt, /srv/pillar, /srv/code and required config; sanitized real Debian integration scenarios, differential reference/candidate assertions, explicit coverage mapping and real/simulated gaps; all active cases covered or maintainer-approved exceptions; accepted before heavy migration |
| Z34 | Certify reduction and measure footprint | 5 | 2 | 2.50 | Z15,Z19,Z30,Z31,Z32,Z37,Z40 | Record net deleted source/files, relocated source, dependency count, installed size and CI scope; focused Debian integration suite passes; maintainer reviews remaining keep list |
| Z00 | POP import and licensing | 3 | 1 | 3.00 | — | ext/pop is temporary tracked source; record origin SHA and preserve notices; reconcile Apache-2.0 rights before redistribution |
| Z05 | Zalt package and Typer CLI | 5 | 2 | 2.50 | Z03,Z34 | Separate entry point/runtime paths; ping/highstate, structured output, exit codes and reserved-target escape |
| Z03 | uv and current stable Python | 4 | 2 | 2.00 | Z34 | Reduced checkout installs reproducibly with uv; lock dependencies; confirm supported Debian architecture(s); remove relenv dependency |
| Z06 | Configuration and service CLI | 4 | 2 | 2.00 | Z05 | Schema-aware get/set/list/validate, secret masking, idempotent master/minion install/start/stop/status/uninstall |
| Z07 | POP loader parity evaluation | 5 | 2 | 2.50 | Z04 | Inspect imported pns and retained Salt loader, establish capability/consumer matrix, executable parity probes, async/context design and licensing gaps; evaluation only may precede Z34 |
| Z08 | Default `jinja\|yte` renderer (aio-yte) | 4 | 2 | 2.00 | Z03,Z04 | Run Jinja text preprocessing then aio-yte structured YAML rendering; verify intermediate data types; test native YTE, mixed templates, existing `jinja\|yaml` formulas, renderer overrides and salt:// behavior before changing the default |
| Z09 | Structured event and audit schema | 4 | 2 | 2.00 | Z04,Z05 | Versioned events with severity, actor, target, correlation, outcome; redaction and authorization tested |
| Z35 | Thin CLI/API provider adapter reference | 4 | 2 | 2.00 | Z11,Z12,Z16 | Demonstrate a small real CLI or API wrapper, normalized results, read-only get/list, timeouts and failure handling, generic reconciliation and nonmutating dry run; no domain reimplementation |
| Z10 | Compatibility comparison suite | 5 | 3 | 1.67 | Z04,Z05 | Independent equivalent Debian fixtures compare normalized results, final state, requisites and failures |
| Z11 | CRUD+List resource contract | 5 | 3 | 1.67 | Z16,Z10 | Typed create/get/update/delete/list, stable resource ID, normalized output, explicit errors, missing-resource and unsupported-operation semantics, dry-run contract |
| Z12 | Generic reconciliation | 5 | 3 | 1.67 | Z11 | present/absent/describe; no mutation during dry run; idempotence and failure propagation |
| Z13 | Agent notification adapter | 3 | 2 | 1.50 | Z09 | Hermes/OpenClaw receives critical events, deduplicates alerts, reports evidence without mutation |
| Z14 | Bundled platform-specific grain plugins | 4 | 3 | 1.33 | Z16,Z39,Z40 | One built-in grain subsystem with separate universal/POSIX/Linux/Debian/Darwin/Windows directories; async collectors, deterministic platform composition and dependency resolution; scoped hub.GRAIN snapshots, audited key allowlist and integration parity; no separate platform distributions |
| Z33 | Publish separate salt-compat package | 4 | 3 | 1.33 | Z15,Z03,Z05 | Independently installable legacy extensions, pinned and loader-discoverable; no duplicate provider code in core; legacy formulas work without installed upstream Salt |
| Z38 | Minimize POP backend | 5 | 3 | 1.67 | Z07,Z00,Z34,Z40 | Retain only required hub, discovery, dispatch, contracts and context; remove unrelated POP subsystems and blocking loop bridges; pure-Python baseline and passing loader probes |
| Z16 | Replace Salt loader with native POP backend | 5 | 4 | 1.25 | Z38,Z10,Z40 | One authoritative plugin registry, deterministic virtual provider/alias/refresh semantics, scoped legacy adapter and existing Debian gate; retire temporary ext/pop boundary and redundant loader |
| Z39 | Migrate native code to async hub plugins | 5 | 4 | 1.25 | Z16,Z40 | Singular lowercase plugin namespaces (including hub.grain and hub.serial), uppercase raw hub objects (GRAIN, PILLAR, CTX, LOW, RUN), async hub-first plugin functions, controlled hub.lib access and explicit scoped data lifetimes; no injected runtime dunders or cross-plugin imports in migrated native code; legacy compatibility isolated |
| Z17 | Async master/minion runtime | 5 | 4 | 1.25 | Z10,Z16,Z40 | Native asyncio, uvloop where supported; authenticated request/reply, cancellation, bounded concurrency and reconnect tests |
| Z18 | Async event delivery | 5 | 4 | 1.25 | Z09,Z17 | Authorized subscriptions, backpressure, delivery semantics, replay and slow-consumer tests; transport decision documented |
| Z20 | Secure dynamic extension provisioning | 4 | 4 | 1.00 | Z14,Z16,Z17 | Select platform-specific dependencies, pin/verify artifacts, isolate environments, support rollback |
| Z21 | Docker resources and managed endpoints | 3 | 3 | 1.00 | Z12,Z17 | Discover containers, expose authorized addressable endpoints and manage lifecycle via contracts |
| Z22 | Tailscale resource extension | 3 | 3 | 1.00 | Z35 | Thin adapter over supported CLI/API operations; normalized resource results against mocked or dedicated test tailnet; no production credentials |
| Z23 | Resource inventory, drift and health | 4 | 4 | 1.00 | Z12,Z14,Z18 | Desired/actual state, service status, package updates, timestamps, stale data and evidence |
| Z24 | Repository maintenance automation | 3 | 3 | 1.00 | Z04 | Dedicated agent identity, dependency/CI monitoring, issues and PRs; no self-merge or production deployments |
| Z25 | Migration and rollback | 5 | 5 | 1.00 | Z15,Z17,Z19,Z20,Z33 | Existing config, keys and formulas migrate safely; separate runtime paths, coexistence and rollback tested |
| Z26 | Whole-lab beta certification | 5 | 5 | 1.00 | Z18,Z23,Z25 | Maintainer-approved beta and home-lab parity; no dependency on installed Salt; release evidence |
| Z36 | Optional external tool providers | 3 | 3 | 1.00 | Z35 | Evaluate Hermes, OpenClaw, Idem and Salt adapters for supported resource operations; select actual lab use cases; external installations optional; document unavailable operations |
| Z27 | Open-source dashboard foundation | 3 | 4 | 0.75 | Z09,Z23 | Evaluate existing dashboard bases; show minions, expected services, drift, updates, jobs and agent audit |
| Z28 | AI-assisted provisioning and remediation plans | 3 | 4 | 0.75 | Z13,Z18,Z23 | Agent can investigate, preview and propose changes; explicit authorization and audit for mutations |
| Z29 | Cython/Rust optimization experiments | 2 | 5 | 0.40 | Z16,Z17 | Profiling identifies bottleneck; benchmark candidate and preserve Python extension compatibility; adopt only with measurable benefit |

## Release gates

- Reduction: Z40 infrastructure integration contract and Z34 pass before heavy modernization; one Debian master/minion integration suite, no upstream matrix. Z07 read-only evaluation may proceed independently.
- Foundation: Z03, Z05, Z10 and Z33 establish reproducible install, CLI, compatibility and external package boundaries.
- Core: resource contracts, generic states, POP integration (Z38/Z16/Z39), compatibility and async runtime certified.
- Operations: event/audit interfaces, provisioning, inventory, migration and rollback verified.
- First release: Z26 passes; maintainer authorizes production use. Dashboard, autonomous maintenance and language experiments do not block the first release unless the maintainer changes scope.

## Pre-migration acceptance after PR #15

[Gate record](docs/pre-migration-gates.md). Z00 records the maintainer's
plain Apache-2.0 decision for original work. Preserve third-party terms,
attribute POP and rend derivatives and exclude unidentified material from
reuse. The unavailable original Git object limits historical verification.
Z34 awaits acceptance of the 236,707-line runtime keep list. Z40 awaits
acceptance of bounded exceptions M1–M4 and release deferrals R1–R3.
The active OpenWrt resource stays in scope. Its dangling dedicated pillar
assignment is obsolete. No production edit or Z38 start is authorized.

## Pre-migration integration gate (Z40)

Build the executable compatibility contract from the maintainer's actual infrastructure before changing the programming model. Extend the existing Debian suite; retain private replay inputs locally and commit only sanitized cases. Inventory active uses, resolve dynamic consumers in isolation, cover actual provider operations, resource dispatch, rendering, pillar, targeting, scheduling, mine, ACL/PAM and state semantics. Compare independently initialized pinned reference Salt and reduced runtime using semantic assertions and actual effects. Track every active capability to test scenarios and disclose simulated coverage, baseline failures and exceptions. No production jobs or rendering against live roots. Full native cross-platform execution and production migration remain separate release concerns.

Deliver docs/integration-coverage.md, sanitized fixtures/tests, reproducible commands, reference/candidate results and explicit uncovered scenarios. Z40 requires maintainer acceptance of coverage and any exceptions. Reuse the contract for every subsequent migration; do not weaken assertions to obtain green CI.

## Native POP migration sequence

Z07 evaluation ready for review at the PR #13 baseline. The [loader comparison
and inventory](docs/pop-evaluation.md) classifies all 83 imported source paths
and 17 distinct declared dependencies. [Eleven Debian pytest probes](tests/integration/test_pop_evaluation.py)
passed locally, reproducing stale reloads, publication before successful init,
missed signature mismatches, loop replacement and shared resource identity.
Keep Salt authoritative pending explicit acceptance of the gates above.

The imported POP implementation is a starting point, not a framework to retain wholesale. See the native POP backend section of AGENTS.md for canonical singular namespaces and async hub-first functions.

1. Z07: compare the actual Salt loader and pns implementation. Map discovery, precedence, virtual names, aliases, raw loading, reload, resource overlays, scoped contexts, legacy sync/template callers and failure behavior. Build executable differential probes before deleting code.
2. Z38: after Z40 integration, reduction and provenance gates, minimize POP itself, including its duplicated general-purpose CLI, configuration, rendering, logging, shell, scaffolding and build machinery where not required. Replace blocking lazy-load/event-loop bridges with explicit async initialization and deterministic dispatch.
3. Z16: incrementally replace the Salt loader with the minimized backend. Preserve existing extensions through a narrow compatibility adapter, not two permanent plugin registries.
4. Z39: move engine and native plugin functions to async hub-first signatures, internal plugins and controlled library references. Eliminate injected runtime globals from native code. Use singular lowercase plugin namespaces and uppercase raw objects directly on the scoped hub: hub.GRAIN, hub.PILLAR, hub.CTX, hub.LOW and hub.RUN; use hub.grain for grain code and hub.serial for serializers. Preserve per-minion, resource, invocation and state-run lifetimes. Coordinate daemon/transport conversion with Z17, preserving synchronous Python protocol and library boundaries where necessary.
5. Z11/Z12: implement CRUD+List and generic reconciliation on the native backend.

Z07 evaluation is independent of packaging modernization and can start while Z34 review is pending. Z00 remains a prerequisite to modifying and integrating imported POP for distribution; Z34 and Z40 remain implementation gates. The infrastructure-derived suite is mandatory before POP minimization or runtime migration; Z10 later extends differential validation for the independent Zalt package and CLI. Z03/Z05/Z10 establish the reproducible installation and differential harness needed for cutover. Keep the Debian-only CI policy and do not claim whole-lab or cross-platform parity.

## Grain architecture (Z14)

Use the historical [grainsv2](https://pypi.org/project/grainsv2/), [grains-universal](https://pypi.org/project/grains-universal/), [idem-linux](https://pypi.org/project/idem-linux/), [idem-windows](https://pypi.org/project/idem-windows/) and [idem-darwin](https://pypi.org/project/idem-darwin/) implementations as references. Inspect the maintainer's local reference checkouts and verify revisions, licenses and provenance before source reuse. Reuse only relevant grain behavior, not complete Idem packages.

Bundle platform collectors in separate directories within the Salt Zero distribution, such as grain/universal, grain/posix, grain/linux, grain/deb, grain/darwin and grain/windows. The precise module layout follows the audit. Universal and applicable platform layers compose into one hub.grain namespace; collected data resides in scoped hub.GRAIN snapshots. Share generic behavior rather than duplicating it. Avoid platform checks scattered through individual collectors. Support only the established native platforms and audited grain keys. Preserve resource grain isolation and required legacy types and values. Independent collectors may run concurrently; dependencies, overrides and errors must resolve deterministically without unbounded waiting.

This is a later native migration task, not a change to the ongoing Z40 integration work.

## Provider design

Prefer adapters over reimplementation. Zalt should manage existing tools via their CLI or API, mapping supported operations to CRUD+List and translating their outputs to the common resource contract. Keep domain behavior in the original tools and reconciliation in Zalt. A provider may delegate to external Salt or Idem when installed, without making either mandatory for the core. Hermes, OpenClaw and Tailscale are candidate providers, not commitments to unsupported operations. No new adapters are prerequisites for the reduction gate.

## Scope decisions

Apache-2.0 is the intended project license. Existing third-party rights and notices must be honored; do not assume a license change is valid for code not owned by the maintainer.

Reduction-first; Python-first modernization only after the reduction gate, with optional measured Cython/Rust experiments. Do not replace secure transport or cryptography without a reviewed design. Preserve compatibility via adapters rather than requiring all legacy extensions to adopt native contracts. Keep operational secrets and real infrastructure details outside this public repository.

AI agents should observe and alert first. Every mutation must be authorized, deterministic and auditable. Production changes are outside contributor authority.

## Phase 1 evidence

See [the reduction report](docs/reduction-report.md) and
[capability manifest](docs/capabilities.md). These items remain open.

- Z00 verified 281 ordinary POP files and the former gitlink revision. See the subsequent Z00 decision above.
- Z01 recorded the reference and static inventory in 0a02131e34. Dynamic extension coverage remains incomplete.
- Z04 replaced the upstream matrix in fea1af3fac. The reference source and reduced wheel passed the representative Debian harness. Hosted CI was subsequently verified in Phase 1B. Locked tooling remains open.
- Z15 pruned providers in 2b5548316d and separated bundled compatibility paths in 628a09b453. Independent packages and full formula replay are pending.
- Z02 and Z19 restricted roots and topology in e5d6b232f4, c686ee7dd1 and 4349577d4a. Local base highstate passed. Checkout pinning, remaining environment logic and whole-lab parity are open.

## Phase 1B evidence

[PR #5](https://github.com/Migijin/salt_zero/pull/5) continues the reduction
from ed72808e11. See the [comparison](docs/reduction-report.md#phase-1b--pr-5)
and [file audit](docs/runtime-audit.md). The reduction gate stays open.

- Z19 and Z32 removed the alternate stores, topology and syndic dispatch, duplicate worker paths, telemetry and dormant plugin families. Base highstate includes, mine and a scheduled job pass. Legacy environment arguments and loader options still need review.
- Z31 and Z15 narrowed file, network, status and WinRepo providers and moved 971 package helper lines intact. Dynamic extension replay and Windows provider execution remain unverified.
- Z04 and Z34 now have a [passing Debian PR run](https://github.com/Migijin/salt_zero/actions/runs/49684150906) and an isolated arm64 installed-wheel pass at 0ebf57ce52. Runtime Python fell from 279,657 to 248,627 lines. Declared requirements fell from 36 to 31. Maintainer keep-list review and broader parity evidence are outstanding.

## Phase 1C evidence

Z37 was added after PR #5. See [the comparison](docs/reduction-report.md#phase-1c),
[grain consumers](docs/grains.md) and [runtime audit](docs/runtime-audit.md).
The [hosted Debian run](https://github.com/Migijin/salt_zero/actions/runs/49921116403)
passed at 1b549ee370.

- Z37 and Z31 reduced bundled grain producers from nine modules to four and grain lines from 3,518 to 1,141. Daemons check the native host. Resource fixtures preserve non-native grain values, managing-minion ownership and T@ matching. Cross-platform provider execution remains uncertified.
- Z19 and Z32 removed extension environment discovery, multi-master loader and scheduler branches, Thorium dispatch and obsolete configuration. Follow up on remaining environment parameters and shutdown warnings.
- Z15 moved the Git configuration and reduced resolver helpers behind existing imports. Independent packaging and dynamic extension parity remain open.
- Z34 measured 239,440 runtime Python lines, 30 declared runtime requirements and 8,191,489 bytes of installed package content. The reduction gate awaits maintainer review and broader parity evidence.

## Phase 1D evidence

- Z32 through 1d8c635f8f flattened ACL and pillar, removed two dormant plugin families and simplified sync, logging, configuration, presence and channel plumbing. The [runtime audit](docs/runtime-audit.md) records the remaining package boundaries.
- Z34 measured 43 to 39 runtime directories, 41 to 36 packages and 239,440 to 236,691 runtime Python lines. The [reduction report](docs/reduction-report.md#phase-1d) separates relocation and deletion. The isolated Debian arm64 wheel and [hosted Debian integration](https://github.com/Migijin/salt_zero/actions/runs/50137505162) passed. Maintainer review, shutdown warnings and broader parity remain open.
- Merge 402a969ab3 preserved the Phase 1D runtime and ported its checks to pytest after PR #11. All 59 public cases passed, including 27 reference comparisons. Five offline private cases passed on each interpreter. [Verification details](docs/reduction-report.md#reconciliation-with-the-z40-pytest-suite) leave Z40 open.

## Z40 integration checkpoint (open)

The [contract and coverage ledger](docs/integration-coverage.md) and
[argument inventory](docs/capabilities.md#z40-reachability-review) link
observed requirements to the Debian comparison and private provider replay.
The pinned reference is c9d3750e5a. Changes 5300650560 through 6dfd7431bf
establish independent daemon environments, differential compilation,
PAM and ACL checks, targeted extension refresh, concurrent dispatch, service
simulation and guarded filesystem effects. Private replay covers reviewed
Docker, uv, Tailscale and MooseFS functions with controlled dependencies.

The maintainer requested separate verification of outstanding cases. No
exceptions are approved. Keep Z40 open and the migration gate closed. Resolve
remaining activation and pillar gaps, then verify privileged operations,
authorization, external integrations, native platforms and lifecycle cleanup
as detailed in the ledger. No POP or loader migration is included.

[Hosted Debian comparison at 6dfd7431bf](https://github.com/Migijin/salt_zero/actions/runs/50145805152)
passed all 24 observation groups. The ledger records the separate Salt
3008.6 resource API divergence and cache timing limitation.

### Pytest checkpoint

Z40 now uses the [pytest subsystem tests](tests/integration/) in the same
Debian container. Selected differential cases run against the pinned Salt
interpreter before the candidate. Test-scoped comparisons preserve both
observations previously named `apply`. The [coverage ledger](docs/integration-coverage.md)
records the private replay procedure, selection commands and remaining gaps.
This test refactor leaves Z40 open and does not authorize migration.

### Z40 follow-up after PR #8

The [ledger](docs/integration-coverage.md) records the cold roots race
reproduction and fix, restored notification state, entry-point discovery,
resource overlays, concurrent jobs, nested pillar, PAM authorization,
events, scheduled inventory and additional provider cases. [Hosted Debian](https://github.com/Migijin/salt_zero/actions/runs/50231737291)
passed 80 public cases including 46 reference comparisons. These include
wire denial after token expiry, recovery after a Jinja error and inherited
directory attributes with account requisites. All five private cases
passed locally on each runtime. The unguarded Git preview
baseline failure, unknown activation, privileged changes and native platform
gaps remain open. No exceptions or migration approval are implied.

### Z40 final coverage pass after PR #12

[Requirement evidence](docs/integration-coverage.md#requirement-level-evidence)
maps 13 direct unguarded and 32 wider state functions. The read-only
review resolved 27 state assignments, 31 include edges, 18 template paths
and 28 of 29 pillar assignments. The all-target override disables the
macpackage branch under current inputs. The subsequent targeted review identified
the absent SLS as an obsolete mapping for an active resource.

[Hosted Debian](https://github.com/Migijin/salt_zero/actions/runs/50235575220)
passed 84 default cases including 49 comparisons and four disposable
cases per runtime. New scenarios cover real T@ jobs and owner refresh,
minion reconnection, scheduled overlap and deletion, cache age, account
creation, signed APT, watch restarts and private tmpfs mounting. The
candidate passes the private extension wheel lifecycle. The pinned
source lacks its pillar helper and the nested manager binding.
Z40 remains open for review, exceptions and native release evidence.
No POP migration is authorized.
