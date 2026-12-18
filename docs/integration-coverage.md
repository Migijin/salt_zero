# Z40 infrastructure integration contract

**Open.** No exceptions have been approved. The maintainer requires separate
verification of uncovered cases before closing Z40. This suite is a regression
gate for the behavior below. Whole-lab parity, platform certification and
migration approval remain outstanding.

## Execution model

The single Debian 13.8 job checks out the pinned Salt source at
`c9d3750e5afbbddb29365e0d9daefdb54601469f` and installs the current checkout
as a wheel. The candidate still imports as salt. The source path and extra
reference dependencies are added only to the reference interpreter and its
children. Each interpreter checks the package location. Both use the image's
Python and common libraries. This compares runtime behavior on a common
dependency set. It does not reproduce the entire upstream packaging matrix.

Docker invokes standard pytest in /work. Pytest is a test-only requirement.
[Shared fixtures](../tests/integration/conftest.py) run the selected
`differential` node IDs in one fresh reference pytest process before the
candidate binds the same ports. Each interpreter checks the expected
semantics. Tests that compare results exchange JSON under pytest's temporary
directory, one observation mapping per test case. Each candidate assertion
compares its complete mapping with the corresponding reference mapping.
Configuration rejection, structural compatibility and token expiry checks apply to the candidate only.

Tests requesting daemons share a session-scoped master and
two persistent minions, keypairs, job cache, state roots, pillar, extension
directories and configuration under a new temporary directory. The second
minion supplies a negative control. Only loopback is available. Processes
run as nobody. Teardown signals each minion supervisor once, waits for
its child to drain job returns, then shuts down the master and cleans
up remaining process groups.
A shutdown timeout fails the test. Some upstream cleanup warnings persist.

Compiled high and low structures for the base example are compared in full, including declarations, source,
requisites and arguments. Temporary root prefixes become `$ROOT`. Registry
membership is unordered, with a separate candidate order assertion for VM IDs.
State summaries preserve run order, IDs, names, result and change presence.
The edit scenario retains run numbers. Service changes and operation effects
are checked separately. Job IDs, wall times, process IDs, human-readable
comments and detailed file diffs are outside those projections. Paths, file
modes, JSON payloads, symlink targets and exact effect bytes have independent
assertions. A projection match cannot certify unmeasured return fields.

## Scenario ledger

The reference and candidate columns describe the pinned source and reduced
wheel. “Local” denotes the separate private replay below. All other rows
run in the same hosted integration job. Checks tagged simulated use the
actual Salt code at the boundary named in the row.

| ID | Capability and executable fixture | Expected behavior | Fidelity | Reference | Candidate |
|---|---|---|---|---|---|
| A1 | [pending keys and compound selection](../tests/integration/test_auth.py) | Only one accepted minion responds to wildcard, then both authenticate. G@ with compound intersection selects one. | Real | Pass | Pass |
| A2 | [PAM and function ACL](../tests/integration/test_auth.py) | Salt PAM subprocess accepts the generated token and rejects an altered one. Function ACL allows test.ping and denies cmd.run. | Real PAM stack, synthetic pam_exec verifier, direct ACL evaluation | Pass | Pass |
| A3 | [candidate guards](../tests/integration/test_configuration.py) and [token expiry](../tests/integration/test_auth.py) | Valid then expired token, unsupported configuration and platform rejection, provider import checks | Candidate-specific guardrails | Different upstream contracts | Pass |
| D1 | [Phase 1D structure](../tests/integration/test_structure.py) and [configuration](../tests/integration/test_configuration.py) | Reject master_tops. ACL and pillar preserve class identity after pickle. Verify logging, child option isolation, legacy and current presence formats, expiry and external pillar discovery. | Real candidate wheel, synthetic extension | Different upstream contracts | Pass |
| R1 | [discovery and registration](../tests/integration/test_resources.py) | Two IDs receive independent injected resource contexts, context resets, out-of-order chunks preserve other types, ambiguous bare ID resolves by type, managing owner and T@ match, removal prunes stale IDs | Real loader and registry, synthetic VM provider | Pass | Pass |
| S1 | [scheduled marker and mine](../tests/integration/test_execution.py) | Scheduled file.touch creates marker. Second minion observes first minion's published OS through mine.get. | Real | Pass | Pass |
| P1 | [pillar, grains and accounts](../tests/integration/test_execution.py) | Masking on both minions, unmasked marker only on assigned minion. Debian identity, architecture from dpkg, kernel, release, loopback and CPU grain types. Verify user.info and user.primary_group. | Real Debian | Pass | Pass |
| H1 | [example.sls and included top](../tests/integration/test_highstate.py) | test.provider selects aptpkg. Compare state.show_sls and state.show_low_sls. Already installed base-files precedes Jinja file.managed from salt://. Preview makes no file, apply writes marker, repeat converges. | Real read-only package lookup and file transfer | Pass | Pass |
| H2 | [failure.sls](../tests/integration/test_highstate.py) | test.fail_without_changes blocks the dependent file and both results fail | Real | Pass | Pass |
| X1 | [aliases and synchronized probe](../tests/integration/test_extensions.py) | Real sync_modules lists the new module on both. Two clients concurrently call the nested alias and read distinct IDs. Update only one minion and verify the other's previous result. | Real transport and loader, synthetic extension | Pass | Pass |
| F1 | [operations.sls](../tests/integration/test_files.py) | C/G/I dynamic dispatch, grains.filter_by, conditional test.nop, require_in, require, onlyif, unless and onchanges. Directory, serialized file, symlink and shell effect occur in order once. | Real | Pass | Pass |
| F2 | [update.sls](../tests/integration/test_files.py) | file.exists and file.replace gate file.absent. Preview preserves both files and second application reports no changes. | Real | Pass | Pass |
| S2 | [service lifecycle](../tests/integration/test_service.py) | running with enable and dead with disable each cause exactly two backend calls. Dry and repeated runs cause zero. Compare stock state returns and transition order. | Simulated init, real state loader | Pass | Pass |
| L1 | [Docker filter](../tests/integration/test_private.py) | Reviewed virtual check invokes the exact info argv. Real filter_names deduplicates, sorts, includes and excludes. | Local, simulated CLI | Pass | Pass |
| L2 | [uv tool install](../tests/integration/test_private.py) | Real module.run and pkg_resource.parse_targets dispatch reviewed uv_tool_pkg.install. Preview makes no call, apply checks argv and version, repeat returns no changes. Single and multi-name version queries preserve missing values. | Local, simulated uv discovery, inventory and install | Pass | Pass |
| L3 | [Tailscale policy and client](../tests/integration/test_private.py) | Separate loader namespaces use the reviewed virtual gates. Enrollment and policy apply once. DNS and Serve drift preview as pending and fail on apply. | Local, simulated API state and effects | Pass | Pass |
| L4 | [MooseFS mount](../tests/integration/test_private.py) | Reviewed MooseFS state detects a missing mount, then recognizes fixture mountinfo and performs bounded stat on a disposable directory | Local, simulated FUSE metadata, real command | Pass | Pass |

## Reproduction

Run the [Debian integration commands](../README.rst) from a clean full clone
with Docker BuildKit. They export only the pinned salt subtree, supply a named
reference build context and run the built image offline. The temporary
reference export can be discarded after building. The workflow uses a sparse
second checkout of that same commit. Never supply a production configuration,
agent socket, device, network route or filesystem mount.

Use regular pytest paths, node IDs, keywords or markers after the image name.
Paths are relative to /work, which contains the contents of tests/.
Tests never require running a previous selection first. Transitions that
must run in sequence share a single scenario or a module-scoped fixture.

```sh
docker run --rm --network none --init reduced-salt integration/test_highstate.py
docker run --rm --network none --init reduced-salt 'integration/test_service.py::test_service_lifecycle[repeat-dead]'
docker run --rm --network none --init reduced-salt -k 'pillar or scheduled'
docker run --rm --network none --init reduced-salt -m differential
```

The default selection excludes the private marker. The private cases read
reviewed functions over stdin with capture disabled. Use a fresh container
for each interpreter and keep traceback and local variable output disabled.

For private replay, run in a shell with pipefail on a machine with the reviewed
checkout layout. The extractor uses Python 3.14 AST unparse. It restricts input
to ordinary resolved source files and emits only reviewed functions after
matching hard-coded SHA-256 digests. The receiver verifies again before
creating modules. The pipe must stay local. Never save, print, upload or
commit its contents. Changed source or a missing provider fails closed.
Review any changed function and its inputs before changing a digest.

```sh
set -eo pipefail
for modules in /reference:/refdeps ""; do
    python3 tests/adapter.py extract |
        docker run --rm -i --network none --init -e PYTHONPATH="$modules" \
            reduced-salt -s -m private --tb=no --no-showlocals
done
```

The image contains the replay harness only. Hosted CI has no private checkout.
The replay exercises selected real functions via Salt loaders with controlled
supporting code. Full extension packaging, entry points, unrelated imports,
side effects and live service access are outside this evidence.

## Pytest verification

The public selection contains 59 candidate tests. The 27 marked
`differential` also run against the reference. The other 32 check
candidate-only behavior. The private selection contains five cases per
interpreter, including separate policy and client parameters.

The previous runner recorded 24 distinct observation names. It assigned
`apply` to both the highstate sequence and the filesystem scenario, so the
second assignment replaced the first before comparison. Pytest stores each
test's mapping separately and checks all 25 observations. The highstate
test checks all three runs in one process. The service tests parameterize the
six phases and verify event order separately.

An initial [push run](https://github.com/Migijin/salt_zero/actions/runs/50149024028)
passed the test bodies but failed the 30-second shutdown deadline. Signalling
the whole group sent TERM both to the minion and to its forwarding supervisor.
Teardown now lets the supervisor forward the signal and keeps the master alive
during drain. The 30-second limit and failure on forced cleanup remain.

## Earlier comparison

The [hosted Debian run at 6dfd7431bf](https://github.com/Migijin/salt_zero/actions/runs/50145805152)
passed all 24 comparison keys. A local Debian 13.8 arm64 run at 03f6289ba4
passed all 17 keys before S2 was added. The seven S2 observations were
also exercised locally in separate interpreters. No hosted private provider
replay was attempted. The four private replay families passed locally on both
the pinned source and installed candidate wheel at eee998885c.

Local runs verified the Debian layer SHA-256
`6bf9dd8e528e8b59aba65241842ec43567ab9ff163d6d444bb4701ece0f11093`.
They used a private physical Python 3.13 copy, copy-mode wheel installation
in an empty destination and a package tree comparison against the archive.
Paths were resolved and checked for symlink redirection. Network, mount and
PID namespaces isolated the unprivileged chroot with new tmp, dev and proc.
The local image used a copied ip executable and its required libraries.
No production keys, Salt configuration, service sockets or live targets
were used. The Docker commands above are the portable equivalent.

For an additional local diagnostic, 1,000 source and template files from
salt-common 3008.6 were checked against the package manager's file checksums
and staged separately. The original bundle was never executed. This used
common test dependencies and Python 3.13. The packaged interpreter is Python 3.14.
The first call to its resource collector raised TypeError because this version
takes inventory from opts. It also lacks register_minion_chunk. The local
diagnostic supplied the same two IDs via opts and used whole registration.
The installed source passed the common scenarios through F2. It cannot
establish chunk parity. A preliminary adapter applied to both interpreters
failed because the candidate expects discovery when no inventory is passed.
The comparison uses the older API only for the installed source.

## Baseline differences and failures

* Reference registry enumeration returned b,a after the terminal chunk
  arrived first. The candidate returned a,b. Both preserve the same IDs,
  cross-type ambiguity and managing owner. No ordering guarantee is inferred
  for other register operations.
* The minimal reference setup lacked xxhash for the mmap registry and
  lacked ip for loopback collection. Both were added to the test environment.
  The candidate never imports the reference dependency directory.
  On the hosted venv the PAM subprocess resolved the physical interpreter
  and could not import Tornado. The PAM fixture now passes its interpreter's
  module search path explicitly.
* [Run 50144245516](https://github.com/Migijin/salt_zero/actions/runs/50144245516)
  returned two empty sync lists when a new filename was created after
  highstate. The default file list cache can remain valid for 20 seconds.
  The fixture sets fileserver_list_cache_time to zero for immediate
  publication and asserts the returned module name, nested dispatch and
  reload isolation. Production cache expiry and refresh races remain open.
* [Run 50149863206](https://github.com/Migijin/salt_zero/actions/runs/50149863206)
  exposed a separate cold-start race. Two workers tried to create the roots
  file-list directory and one returned an empty sync result. X1 now checks
  that cp.list_master exposes the published module before the simultaneous
  sync. This initializes the directory independently of test order. The
  runtime race on simultaneous first access remains open.
* Rejected credentials and the intentionally failed state emit errors.
  Other warnings include optional reference returners, deprecated client
  configuration fallback and pending tasks or unclosed clients at exit.
  A clean process exit does not prove leak-free shutdown.

## Remaining verification

The [manifest](capabilities.md#z40-reachability-review) lists source evidence
including the argument projections. The following are open work, with no
approved exclusions.

| Area | Evidence still required |
|---|---|
| Activation | Resolve the unmatched pillar assignment, unreadable configuration paths, generated includes, Python renderers, unparsed syntax, map defaults, loop inputs and per-target branch decisions. Compare private nested pillar shapes without publishing keys. Prove which of the wider checkout candidates execute. |
| Authorization and targeting | End-to-end PAM login against disposable Unix accounts, group and target ACLs, signed key rotation, expired token denial over the wire, P@ and negative compound terms, resource-targeted jobs and failures crossing owners. A1 and A2 cover distinct layers. |
| Scheduling and events | Configured mine.update and network.fqdns, reconnections, event delivery, overlapping schedules, multiple concurrent state jobs, resource refresh and cancellation. S1 uses a periodic file.touch and explicit mine update. |
| Formula behavior | Remaining file source/context combinations, ownership, recursion, archives, package versions and lists, latest and upgrades, apt repository trust, Git checkout and config, account creation, group membership, mounts and persistent fstab, watch/watch_in, onchanges_in, use, order, creates and recovery. Verify test.show_notification and macpackage availability before enabling those branches. |
| Platforms | Native Ubuntu, Raspberry Pi OS, macOS, Homebrew, Windows, Chocolatey and WinRepo integration. Synthetic platform checks and imports establish no native behavior. |
| Extensions | Full packaging and salt.loader entry points, overlay precedence, discovery, real Docker daemon, uv environment, Tailscale control plane and MooseFS. Inspect outstanding APK, npm, Steam, WSL, network, OVS, Home Assistant, Hermes, OpenWrt, alternatives and account helper requirements. Reconcile with the full compatibility list. |
| Lifecycle | Verify shutdown and reconnect under load without pending tasks. Check default cache timing and persistence across upgrades. Compare full per-state change payloads for still unmeasured scenarios. |

## Checkpoint

Start with the single Debian job and private replay above. Keep Z40 open
until these requirements have been verified individually and the maintainer
accepts the evidence. Add a scenario when a real branch is established.
Preserve the pinned reference and compare the same observations after each
future change. Do not start POP reduction, loader replacement, dunder removal
or async migration on the strength of these partial results.
