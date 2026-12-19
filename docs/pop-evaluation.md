# Z07 · Evaluating the imported POP loader

**Decision for review.** Keep the hub-first calling convention, explicit subtrees,
awaited initialization and a small contract mechanism. The imported implementation
cannot replace the Salt loader as shipped. In particular, a successful reload can
return old code, a failed initializer can publish callable functions, and two
resource jobs can read the same identity. Keep the current loader authoritative.
This evaluation changes neither runtime.

Base `db55a9b3fc` (PR #13). [Source and dependency inventory](#reduction-inventory)
covers the import in this tree, including its own reload helper. The
[Z40 ledger](integration-coverage.md) is the behavioral baseline. The findings
below concern the current reduced Salt implementation, including changes since
the pinned upstream reference.

## Reproduce and interpret the evidence

Build the [existing Debian image](integration-coverage.md#reproduction) with
the pinned reference context. Run from the repository root.

```sh
docker run --rm --init --network none reduced-salt integration/test_pop_evaluation.py
docker run --rm --init --network none reduced-salt
```

[Eleven pytest cases](../tests/integration/test_pop_evaluation.py) passed locally
in an offline Debian 13.8 namespace and chroot as nobody, Python 3.13, with the
installed candidate wheel. The first command selects the same tests. The second
also exercises the existing public Z40 tests and their selected reference cases.
Keep privileged operations in the workflow's separate disposable layers.
The probes run only on the candidate side. The test image copies only
pns and _pop/sub.py from the import, off the default module path. No POP install, setup script, Cython,
pytest plugin or new package dependency is required. PNS_DEBUG=1 selects Python.

These are **observations**, including assertions of undesirable behavior.
A passing probe records a difference faithfully. For Z38 retain the original
observations and add positive assertions against the new backend for each gap.
Never use stale values or shared identities as acceptance criteria.

| Probe in test_pop_evaluation.py | Observed result |
|---|---|
| hub fixture and provider_selection (3 cases) | Real config.yaml dyne scanning finds the fixture with sys.path limited to its parent. Identical provider source in Salt and PNS accepts True and skips False. Both honor explicit naming, function alias and export list. Salt accepts a string rename, PNS drops that provider. Salt raw loading still calls the disabled provider. Ordinary Salt call receives zero arguments, POP supplies one. |
| init_order_and_virtual_alias | Salt runs init then virtual and publishes the extra module alias. POP runs virtual then init and lacks the extra alias. |
| composition_precedence_and_stale_reload | Reverse input order loses to sorted paths. First duplicate wins and unique functions merge. Re-adding a namespace does nothing. Direct lookup misses a later-only file. Bulk scan finds it. After changing its source, actual `hub.pop.sub.reload` returns True with a new sub and still returns 4 instead of 555. |
| initialization_loop (2 cases) | Explicit await initializes on the dispatch loop. Lazy access inside a coroutine initializes on a different loop already closed at dispatch. `hub.lib` exposes the process module dictionary by identity. |
| contract (2 cases) | Matching post hook changes 3 to 4. Even a wrong positional name loads. Both wrapped signatures are variadic. Verifying the original functions detects the mismatch. |
| nested_call_stack_and_shared_resource_data | Two tasks enter nested calls through a barrier. Each restores its own frames, but both read the same last-written `hub.RESOURCE`. This is a synthetic identity probe, distinct from Z40 remote targeting. |
| load_failures_and_partial_publication | Broken import is stored and later raised on access. With a fixture trace sink an async init failure propagates, yet the published function still runs. |

## Loader capability and consumer comparison

Evidence beyond the probes here is source inspection. Salt anchors are
[loader factories](../salt/loader/__init__.py), [LazyLoader](../salt/loader/lazy.py),
[contexts](../salt/loader/context.py), [state](../salt/state.py) and
[minion](../salt/minion.py). POP anchors are [dir](../ext/pop/src/pns/dir.py),
[hub](../ext/pop/src/pns/hub.py), [discovery](../ext/pop/src/pns/_hub.py),
[module preparation](../ext/pop/src/pns/mod.py), [dispatch](../ext/pop/src/pns/_contract.py)
and [subsystem management](../ext/pop/src/_pop/sub.py).

| Salt behavior and consumers to preserve | POP gap and minimum action |
|---|---|
| _module_dirs orders CLI roots, synchronized extmods, configured and salt.loader entry-point paths, system then compatibility roots where applicable. Per-type directories precede each corresponding layer. Legacy named callables, mappings and package entry points contribute paths. | dir.walk sorts a set of directories and package paths. dynamic scans sys.path and egg links for config.yaml, merges dyne definitions and can import listed modules. No equivalent Salt entry-point policy. Accept explicit trusted roots and adapter manifests, preserve layer order, stabilize ties and report duplicate origins. Never run arbitrary config imports during lookup. |
| LazyLoader maps files and packages, qualifies imports per loader, supports static modules, defers work, refreshes mappings and resolves a function by dotted name, membership, iteration and module attributes. sysmod and templates inspect signatures and availability. | pkgutil enumeration feeds a .py path loader, missing package initialization and relative import semantics. A miss in the first directory aborts direct lookup. add_sub skips duplicates and its dotted loop fails to descend existing parents. Build a complete ordered index before exposing immutable lookup views. Keep only measured lazy imports through an explicit awaited operation. |
| Salt injects context and calls `__init__`(opts) before eligibility. Handle `__virtualname__`, `__virtual__`, extra virtual checks, alternate names, reasons for disabled providers, configured provider overrides and first-winner function precedence. A disabled sibling must not mask a valid provider. | PNS supports async checks, boolean and reason tuples, but nonempty strings mean failure. _load_mod discards NotImplementedError. `__sub_alias__` targets another level. Preserve legacy order in the adapter. Keep distinct native metadata for names, aliases, required capabilities and diagnostics. |
| Salt filters private and imported functions, considers `__load__` then `__all__`, partials, `__func_alias__`, dependencies and outputter metadata. raw_mod bypasses virtual selection for a single module, used by providers, state runners and output. | PNS exposes variables, classes and imported functions, adds automatic builtin aliases and has no corresponding raw dispatch policy. load_from_path alone omits initialization and packing. Export declared callables only. Restrict raw access to authorized internal consumers. |
| Authenticated wire and state dispatch enforce module/function allowlists. Trusted composition has a separate inner view. User-selected names inside dispatchers must stay filtered. Auth, PAM, ACL, matcher and executor selection remain required. | Namespace traversal offers no such separation. Resolve canonical names and aliases through policy-checked views, including indirect calls. Never hand a remote caller hub traversal, library imports or raw lookup. Keep transport authorization independent. |
| saltutil sync and refresh change one target without affecting its peers. Existing calls must retain valid functions. | Absolute-path sys.modules cache survives sub replacement. _pop/sub removes the old sub first, add catches failures, bulk load normally suppresses exceptions and even hard_fail can record imports without raising. Stage a new generation including source, contracts and dependencies, validate and initialize, atomically swap per owner, drain old users, preserve last good generation on failure. |
| Resource registration, resource grains, pillar overlays, T@ routing, per-type execution and explicit managing-minion calls have separate owner and target identities. | No equivalent discovery or owning-minion model. Keep routing in Salt. Bind type-specific registry views to owner, type, resource ID and generation. Carry authenticated owner access explicitly, never silently fall back to host execution. |
| State, pillar, Jinja, scheduler, mine, events, job returns, runners and wheel call synchronous functions today. Preserve argument binding, introspection, generator/stream consumption where used, errors, return codes and test-mode propagation. | Contracted selects sync, coroutine and two generator wrappers. Async pre/call/post hooks expect awaitables, take the first call override and reverse post order. Signature checking depends on `__debug__` and inspects wrappers. Validate original signatures at registration even under optimization. Bind hub privately and expose only caller parameters. Retain adapters for measured legacy forms. |
| Failed loads, missing functions and virtual failure reasons are distinct outcomes. Jobs must unwind on failure and cancellation. | CallStack restores previous references but traces exceptions through `hub.log.trace` and formats argument values. Hub.new depends on a log dyne. Remove the bootstrap cycle, redact inputs, preserve the original exception and attach plugin origin and phase. |

### Reach and injected interfaces

The four files in salt/loader contain 3,428 Python lines. Outside that
directory, an AST walk of tracked salt/**/*.py found **105 direct
salt.loader.X(...) calls across 30 files**. Count Call nodes with an
Attribute function whose base unparses as salt.loader. This lower bound
excludes aliases such as loader.raw_mod in configuration, callbacks,
dynamic keys and extension code. Largest callers are minion (28), state
(17), pillar (8), sysmod and runner (6 each) and schedule (5).
Factory counts group as follows.

| Use | Direct calls |
|---|---|
| Execution and providers | minion_mods 11, states 4, raw_mod 3, executors 2, utils 14 |
| Compilation and data | render 14, grains 10, pillars 1, serializers 5 |
| Routing and access | matchers 8, resource 4, resource_modules 2, auth 2 |
| Administration and storage | returners 13, runner 4, wheels 2, outputters 3, cache 1, fileserver 1, _module_dirs 1 |

The same tree has 1,467 Name loads of `__salt__`, 929 of `__opts__`, 222 of
`__context__`, 161 of `__grains__` and 98 of `__utils__`. These count references,
including guards, rather than runtime dispatches. The table also includes
pack-only extension names and globals installed by State.call and client
mixins. Right-hand interfaces are proposals. Only the adapter would emulate
injected globals and loader mapping behavior.

| Legacy name | Native interface and ownership |
|---|---|
| `__salt__`, `__states__`, `__utils__`, `__serializers__` | `hub.mod`, `hub.state`, `hub.util`, `hub.serial`. Trusted composition scoped to the selected providers. |
| `__wire_salt__` | `hub.salt` dispatch with caller policy applied even when invoked from inside another plugin. |
| `__matchers__`, `__runners__`, `__executors__` | `hub.match`, `hub.runner`, `hub.executor`. Map the other factories to `hub.render`, `hub.pillar`, `hub.auth`, `hub.output`, `hub.returner`, `hub.cache`, `hub.fileserver` and `hub.wheel`. |
| `__resource_funcs__`, `__resource__`, `__minion__` | `hub.resource` registration and inventory, `hub.RESOURCE` identity snapshot, explicit `hub.salt` managing-minion dispatch bound to the owner. |
| `__grains__`, `__pillar__`, `__opts__` | `hub.GRAIN` and `hub.PILLAR` scoped snapshots, `hub.OPT` invocation view over configuration. `hub.grain` collects. Explicit refresh replaces snapshots. Scope test-mode mutations to the invocation. |
| `__context__`, `__salt_loader__` | `hub.CTX` for call-local data. Keep intentional provider caches with their owner and generation. Resolve loader metadata privately in the adapter. |
| `__low__`, `__lowstate__`, `__running__`, `__instance_id__` | `hub.LOW` for current chunk, `hub.RUN` for run-owned sequence, results and ID. Preserve frozen legacy projections and state ordering. |
| `__env__`, `__user__`, `__jid__`, `__tag__`, `__orchestration_jid__`, `__jid_event__` | Base environment, actor and correlation metadata in `hub.CTX`, namespaced event emission through `hub.event`. |
| `__file_client__`, `__proxy__` | Scoped file access through `hub.salt`. Preserve required empty legacy proxy sentinel only in the adapter. No new proxy subsystem. |

Plugin metadata such as `__virtual__`, `__load__` and `__func_alias__` belongs
in registration. SLS annotations like `__id__` and `__sls__` remain data in
`hub.LOW`. Standard-library and third-party references go through an explicit
`hub.lib` registry. Internal libraries use plugin namespaces instead of direct
cross-plugin imports. A registry controls resolution, it cannot sandbox
arbitrary Python code.

## Reduction inventory

At the base revision, git ls-files under ext/pop gives **281 files, 212
Python files, 8,675 Python lines**. Count physical lines including blanks
and docstrings with len(path.read_bytes().splitlines()) for each .py file.
The src subtree has **83 files, 61 Python files and 5,325 lines**.
The 15 pns files account for 2,549 of those lines. These measure different
responsibilities from Salt's loader. A size difference alone says nothing
about replacement cost.

Each recursive row below applies to every tracked descendant, including data
and templates. Dispositions describe a future backend after approval. **Zero
imported lines were removed or moved.** KEEP preserves the role, SIMPLIFY
requires a narrower implementation, REMOVE excludes it from the backend,
and UNRESOLVED requires a separate decision.

| Under ext/pop/src | Files | Python LOC | Decision and rationale |
|---|---:|---:|---|
| pns/__init__.py | 1 | 11 | KEEP a small public hub import surface |
| pns/hub.py | 1 | 218 | SIMPLIFY explicit composition and scoped views, no bootstrap logging dependency |
| pns/_hub.py | 1 | 201 | SIMPLIFY ordered awaited registration, side-effect-free lookup |
| pns/dir.py | 1 | 219 | SIMPLIFY explicit package paths and manifests, drop ambient scanning |
| pns/mod.py | 1 | 271 | SIMPLIFY import identity, metadata and callable selection |
| pns/_data.py | 1 | 381 | SIMPLIFY namespace access, drop operator DSL and recursive config merging |
| pns/data.py | 1 | 27 | REMOVE wildcard Cython selector, use one Python module |
| pns/contract.py | 1 | 159 | SIMPLIFY explicit contract matching and registration validation |
| pns/_contract.py | 1 | 379 | SIMPLIFY awaited invocation and stack restoration, isolate legacy dispatch |
| pns/verify.py | 1 | 129 | SIMPLIFY inspect original signatures, test binding and defaults |
| pns/ref.py | 1 | 98 | SIMPLIFY one authorized dotted resolver, drop implicit last-call shortcuts |
| pns/_debug.py | 1 | 24 | REMOVE backend switching |
| pns/loop.py | 1 | 79 | REMOVE nested loop and generic sync conversion |
| pns/shell.py | 1 | 230 | REMOVE implicit shell namespace |
| pns/shim.py | 1 | 123 | REMOVE full project bootstrap and shell setup |
| _pop/sub.py | 1 | 132 | SIMPLIFY fold discovery and refresh into one registry lifecycle |
| _pop/file.py | 1 | 16 | REMOVE temporary file helper |
| _pop/test.py | 1 | 121 | REMOVE demos and benchmarks |
| _config/** | 14 | 688 | REMOVE CLI option and configuration framework |
| _log/** | 7 | 151 | REMOVE duplicated logging plugins after decoupling trace calls |
| _patt/** | 2 | 286 | REMOVE generic mutable instance registry |
| _rend/** | 16 | 737 | REMOVE rendering and output suite, preserve existing Salt renderer contract |
| _seed/** | 17 | 33 | REMOVE project scaffolding and template fixtures |
| hub/** | 9 | 612 | REMOVE console, completion, CLI and config launcher |

This selects **72 files / 3,127 Python lines** for future exclusion from
src, leaving **11 files / 2,198 lines** for review before simplification
and replacement work. Outside src, REMOVE test/** (185 files including
150 Python fixtures/tests) from the eventual backend after porting relevant
contract checks. REMOVE setup.py, MANIFEST.in, requirement/** (four files),
.github/**, .gitlab-ci.yml, .gitignore, .pre-commit-config.yaml and CLAUDE.md
from backend packaging. KEEP README.rst for provenance. UNRESOLVED
pyproject.toml author and license evidence must be preserved during Z00.
Drop the old build configuration only after that review.

### Dependency decisions

The imported pyproject declares four runtime and four build requirements.
setup.py reads ten extra entries from four files, with full generated as
their union. **18 entries, 17 distinct names** since setuptools occurs twice.
This counts declared direct names, including argparse. The target loader
itself needs **zero new third-party requirements** given explicit Python
registration and the existing Salt adapter. No dependency change in Z07.

| Group | Decision per dependency |
|---|---|
| Runtime | REMOVE aioconsole (console), aiofiles (temporary files), argparse (stdlib CLI). SIMPLIFY PyYAML to current manifest parsing during transition, then leave YAML with Salt. |
| Build | REMOVE Cython, dynamic_versioning, setuptools and wheel as separate POP build requirements. Keep project packaging independent. |
| console.txt | REMOVE aiomonitor and prompt-toolkit |
| rend.txt | REMOVE aio-yte, jinja2 and toml from loader responsibilities. Zalt renderer decisions remain independent. |
| seed.txt | REMOVE copier |
| test.txt | KEEP pytest in the existing test environment only. REMOVE pexpect, pytest-asyncio and separate setuptools requirement. |
| Undeclared references outside these counts | REMOVE aiopath, aiologger, colorama and msgpack lookups from retired plugin/config paths and tornado from the optional test fixture. The deliberately broken import fixture needs no package. pns.exc in config has no matching source. |

These decisions apply only to POP. Salt still needs its own serialization,
rendering and packaging dependencies. setup.py builds _ccontract, _cdata
and _chub from Python sources. _debug uses the environment value or
`__debug__`, so optimized execution can select unavailable extensions and
also remove signature checks. A single Python path avoids both build variants.
Contract enforcement must be independent of optimization.

## Minimum native design

1. **Startup.** Construct one registry from explicit built-in descriptors
   and approved extension paths. Verify provenance before executable imports.
   Enumerate and import in bounded workers where blocking is possible. Await
   virtual checks, contract validation and initializers in deterministic order
   on the owning loop. Publish only complete generations. Keep provider
   metadata, aliases, policy and original signatures alongside the callable.
2. **Lookup and invocation.** Resolve known names without I/O through a scoped
   hub view. Use async def function(hub, ...) for native behavior including
   internal helpers delivered as plugins. Bind arguments once, call the
   selected function and await its result. Use explicit hooks only where
   required. Register permitted dependencies under `hub.lib` at startup.
   Keep a small trusted bootstrap for imports, Python protocols and loop entry.
3. **Lifetime.** Share immutable registry data. Create fresh job frames with
   safe empty defaults, token reset in finally and explicit scope inheritance.
   Snapshot owner, resource, configuration, grain and pillar together. Give
   each state run its own result store and each chunk its own current view.
   Nested calls inherit identity unless explicitly delegated. Child tasks
   copy context bindings, so mutable payloads still require new instances.
   Scope caches by owner and generation. Rebind after process start. Await
   cancellation and cleanup before releasing generation references.
4. **Legacy edge.** pns.loop.run calls asyncio.run without a running loop.
   Inside a running loop it creates a ThreadPoolExecutor, starts another
   loop and waits on future.result(). This blocks the owner and can deadlock
   when initialization needs owner work. Remove all discovery from attribute
   access. Run synchronous Jinja and legacy calls in bounded workers with
   copied context. A synchronous callback may submit to the owning loop and
   wait only from a worker, with timeout and cancellation. Avoid worker
   starvation on re-entry by keeping nested synchronous work in the same
   worker or explicitly rejecting unsupported recursion. Test loop heartbeat,
   error propagation and cleanup before enabling that bridge.

### Local precedents reviewed

* grains at 8fadbf0, grains/grains/init.py uses cached property values with
  refresh and concurrent collectors via as_completed. Reuse independent
  collection and explicit refresh as design ideas. Merge by declared order
  rather than completion time.
* grains-universal at 563f980, universal/grains/universal/init.py always
  enables its layer. idem_linux at 55ca647, idem_linux/conf.py composes
  grains, exec and states via DYNE. Its grains/linux/init.py gates Linux
  with `__sub_virtual__`. This older convention needs explicit translation
  since pns.mod.prep tests module virtuals.
* idem at edd15ab, idem/exec/recursive_contracts/init.py formats returns
  through a shared post hook. Preserve stable result semantics at a defined
  boundary without importing that framework or assuming its ctx.ret matches
  PNS ctx.return_value.

For Z14, bundle universal, shared POSIX, Linux, Debian-family, Darwin and
Windows collector layers under `hub.grain`. Select only applicable layers,
validate dependency cycles, bound parallel collection, preserve override
order and publish `hub.GRAIN` atomically. Keep resource grain discovery
separate. No reference code or dependencies were imported.

## Incremental replacement and gates

* **Z07 now.** Preserve the Z40 baseline and these observations. Use
  test_execution, test_extensions and test_resources for provider selection,
  raw loading, synchronized refresh, entry points, concurrent overlays,
  registration and remote ownership. test_package is separate private
  evidence. No private input is needed for these probes.
* **Z38 after Z00, Z34 and Z40 acceptance.** Extract the pure Python core.
  Require positive tests for late-root resolution, disabled provider
  diagnostics, alias policy, package imports, init rollback, generation
  refresh, signature rejection, cancellation and concurrent frame isolation.
* **Z16.** Compare descriptors and selected providers in independently
  initialized fixtures. Start with read-only utilities. Move one namespace
  at a time behind existing Salt mapping and dunder interfaces. Exercise
  allowlist denial and indirect dispatch before moving execution, extension
  and resource views. Migrate renderer and state resolution only after
  synchronous callback tests. Never shadow-run mutations on live targets.
* **Z39 with Z17.** Move native consumers to awaited hub calls, retire
  adapter paths as their last legacy consumers leave, and remove the old
  registry. At every step rerun the Debian gate, reference comparisons and
  reviewed private replay. Compare compiled high/low data, side effects,
  ordering, dry runs, repeat results, failure, authorization and isolation.
  Roll back a failing slice to its prior loader commit before proceeding.

### Independent review decisions

See the [subsequent archive comparison and notice findings](pre-migration-gates.md#z00--evidence-and-limits) before acting on this evaluation.

**Z00 provenance.** git ls-tree 2fbac0d554 ext/pop records a gitlink to
23cc8b2ddaaecabe4cb9ddfa882e8df010957f84. Commit 93b675de54 imported
ordinary files. git diff 93b675de54 db55a9b3fc -- ext/pop is empty.
All 281 entries are regular blobs. The pluggable-namespace metadata names
Tyler Levy Conde and has an Apache classifier. The template repeats a
classifier. There is no dedicated license or notice in the subtree.
Apache-2.0 is intended. Compare the original source tree and revision,
confirm rights-holder permission, third-party provenance and required
notices before modification or redistribution. The gitlink alone cannot
establish source equivalence or licensing.

**Z40 missing assignment.** The [sanitized review](capabilities.md#final-z40-source-review-after-pr-12)
resolves 28 of 29 pillar assignments. One literal SLS lacks both file and
directory-init forms. Obtain an owner decision to restore the intended
input or explicitly retire the assignment, then repeat resolution and
isolated compilation. This decision is independent of test exceptions.

**Z40 exceptions.** In the wider 32-function set, 21 have real operations,
eight controlled dependencies, one inactive override and two deferred
Windows cases. These counts do not certify the 102 argument combinations.
Review the [remaining cases](integration-coverage.md#4-unverified-requirements-needing-maintainer-review)
individually, including private branches, the real extension's reference
failure and candidate compatibility lookup, identical typed IDs across
owners, real credentials and key rotation, API failures, recovery under
partition or partial application, service and mount persistence and load
cleanup. Require separate native Ubuntu, Raspberry Pi OS, macOS and Windows
evidence. No exceptions are approved here. Z34 review also remains open.
