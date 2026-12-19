# Z40 infrastructure integration contract

**Open.** No exceptions have been approved. The maintainer requires separate
verification of uncovered cases before closing Z40. This suite is a regression
gate for the behavior below. Whole-lab parity, platform certification and
migration approval remain outstanding.

See the [Z40 decision list](pre-migration-gates.md#z40--decisions-on-existing-evidence) for the post-PR #14 review.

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
minion supplies a negative control. Only loopback is available. The main suite runs as nobody. Only D2–D5 use separate
root containers on the hosted disposable VM. Teardown signals each minion supervisor once, waits for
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
| C1 | [first roots listing](../tests/integration/test_fileserver.py) | A barrier puts both callers past the absent-directory check. Both receive the file. An occupied path stays intact and logs an error. | Real files and lock, synchronized worker threads | Known race, candidate regression only | Pass |
| X2 | [entry point and per-type dispatch](../tests/integration/test_resources.py) | Discover package metadata, select an overlay over the host module, deny stock and other-type functions, call the owner explicitly. Nested calls retain separate identities while overlapping in one loader. | Real metadata and loader, synthetic package and injected contexts | Pass | Pass |
| P2 | [compiled pillar](../tests/integration/test_pillar.py) | Grain-gated include merges sibling values. Nested list indexing returns integer 443 on one minion, fallback on the other. Check fresh compilation for errors. | Real compiler, synthetic shape | Pass | Pass |
| P3 | [concurrent states](../tests/integration/test_pillar.py) | Two independent clients submit concurrent SLS jobs to one minion. A bounded shell rendezvous forces overlap. Require the peer marker, check both outputs and verify no job override persists. | Real jobs and files | Pass | Pass |
| A4 | [compound targeting and external authorization](../tests/integration/test_auth.py) | P@ grain regex and grouped exclusions select one minion. PAM group grants only one function on one target. Reject wrong password, wrong target and wrong function. | Real publish and system group, pam_exec fixture | Pass | Pass |
| A5 | [token publication](../tests/integration/test_auth.py) | Mint with PAM, publish to the permitted minion, deny the other minion. Expire the same token in the master cache and require authentication failure on the previously permitted target and eviction. | Real publish, fixture PAM verifier and controlled expiry | Pass | Pass |
| H4 | [renderer failure and recovery](../tests/integration/test_formula.py) | A pillar guard calls test.exception after a file declaration. Both preview and apply must stop before any write. Correct the input, preview, apply and repeat. | Real Jinja, pillar override and file effects | Pass | Pass |
| F4 | [account requisites](../tests/integration/test_files.py) | Existing group and account precede a parent directory. Two child directories inherit owner, group and mode via use. Watch the children once. | Real Debian account lookup, real directories and test.mod_watch | Pass | Pass |
| S3 | [inventory and events](../tests/integration/test_execution.py) | Scheduled mine.update publishes network.fqdns for cross-minion retrieval. A tagged minion event reaches a master subscriber with the sender and payload intact. | Real scheduler and bus, loopback-only inventory | Pass | Pass |
| H3 | [generated includes](../tests/integration/test_formula.py) | Jinja selects two SLS files or fallback via nested pillar, file.file_exists, sys.list_functions and cmd.retcode. user.info and file.gid_to_group supply notification text. | Real providers, synthetic input | Pass | Pass |
| F3 | [managed template and tree](../tests/integration/test_formula.py) | Check defaults, context override, file ownership and mode, file.recurse, order, watch_in, onchanges_in, creates and require. Preview, apply, converge, introduce drift and verify exact repair effects. | Real files and commands, test.mod_watch instead of init | Pass | Pass |
| B1 | [apt](../tests/integration/test_providers.py) | Compare pkg.version with dpkg-query and require unchanged results for exact version and installed package list. | Real installed packages, no refresh or install | Pass | Pass |
| B2 | [Git](../tests/integration/test_providers.py) | Clone via file URL, apply guarded local config after checkout via require_in, converge and fast-forward. Compare HEAD, content and config. | Real Git, disposable local origin | Pass | Pass |
| B3 | [archive and mount table](../tests/integration/test_providers.py) | Extract salt:// tar, require extraction before fstab_present with mount disabled. Check preview, file bytes, exact table fields and convergence. | Real archive and private table, no mount syscall | Pass | Pass |
| B4 | [upgrades](../tests/integration/test_upgrades.py) | pkg.latest with a list and pkg.uptodate plan exact old/new versions. A lock error fails without mutation, retry changes one package, repeat makes no writes. | Real states, simulated package execution and repository | Pass | Pass |
| R2 | [owner refresh](../tests/integration/test_resources.py) | Replace one owner's inventory. Drop stale SRNs, keep another owner's identically named resource of a different type and its other policy. | Real registry, synthetic ownership | Pass | Pass |
| C2 | [cache age](../tests/integration/test_fileserver.py) | A warm cache retains the previous list, expiry and future timestamps force refresh. | Real disk, controlled timestamps | Candidate only | Pass |
| R3 | [T@ publication](../tests/integration/test_resources.py) | Route distinct resource IDs to two owners. Refresh one inventory and preserve the other. Verify nested manager access on candidate. | Real remote jobs, fixture resource module | Pass except nested manager | Pass |
| S4 | [lifecycle](../tests/integration/test_lifecycle.py) | Replace a disconnected minion with unchanged key and pillar scope. Two scheduled shell jobs overlap, then deletion prevents further execution across two ticks. | Real minions, schedules and shell | Pass | Pass |
| D2 | [account and file](../tests/integration/test_disposable.py) | Preview leaves databases unchanged. Create group and user, verify supplementary membership, uid, gid, mode, shell and convergence. | Real disposable Debian layer | Pass | Pass |
| D3 | [signed APT](../tests/integration/test_disposable.py) | Manage signed-by source, reject unsigned metadata, install and upgrade through four versions with pkg.installed, pkg.latest and pkg.uptodate, verify payload and remove. Check previews and repeats. | Real local signed repo, synthetic packages | Pass | Pass |
| D4 | [watch restart](../tests/integration/test_disposable.py) | One start, one config-triggered restart with a new PID, no preview or repeat effects, then stop. | Real service CLI and process, controlled init script and runlevel | Pass | Pass |
| D5 | [mount namespace](../tests/integration/test_disposable.py) | Preview, mount tmpfs, persist to private table, converge, unmount and remove entry and volatile file. | Real tmpfs on hosted VM only | Pass | Pass |
| L1 | [Docker filter](../tests/integration/test_private.py) | Reviewed virtual check invokes the exact info argv. Real filter_names deduplicates, sorts, includes and excludes. | Local, simulated CLI | Pass | Pass |
| L2 | [uv tool install](../tests/integration/test_private.py) | Real module.run and pkg_resource.parse_targets dispatch reviewed uv_tool_pkg.install. Preview makes no call, apply checks argv and version, repeat returns no changes. Single and multi-name version queries preserve missing values. | Local, simulated uv discovery, inventory and install | Pass | Pass |
| L3 | [Tailscale policy and client](../tests/integration/test_private.py) | One synthetic entry-point package holds the reviewed host and policy state functions. The overlay exposes only the intended provider in each context. Enrollment and policy apply once. DNS and Serve drift preview as pending and fail on apply. | Local, simulated API state and effects | Pass | Pass |
| L4 | [MooseFS mount](../tests/integration/test_private.py) | Reviewed MooseFS state detects a missing mount, then recognizes fixture mountinfo and performs bounded stat on a disposable directory | Local, simulated FUSE metadata, real command | Pass | Pass |
| L5 | [package replay](../tests/integration/test_package.py) | Build original package from verified Python and metadata, discover via entry point, initialize, discover IDs, inspect grains, shut down. | Local private wheel, synthetic inventory | Missing pillar_resources_tree | Pass |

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
docker run --rm --network none --init reduced-salt integration/test_fileserver.py
docker run --rm --network none --init reduced-salt integration/test_resources.py integration/test_pillar.py
```

The default selection excludes both private selections and the disposable
system cases. The [single workflow](../.github/workflows/integration.yml)
contains the exact Docker commands for the latter. Reproduce those steps
only on an expendable VM with no host volumes, agents or credential mounts.
Each interpreter gets a fresh writable Docker layer for D2 through D4.
D5 alone uses SYS_ADMIN with other capabilities dropped, no new privileges,
a read-only root, private mount propagation and a writable tmpfs. The
runner denied unprivileged nested user-ID mapping. No privileged test is
intended for a production host.

The private cases read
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
supporting code. L1–L4 exclude the original distribution build and
initialization. No replay connects to live services.

For L5 use the same local image with the original checkout available only
to the extractor. A digest pins the pyproject and eight Python files.
The test excludes SLS, credentials and ancillary files. Setuptools builds
the wheel offline in a separate subprocess. Its builder dependencies stay
out of the loader interpreter. The new test is independent of L1–L4.

```sh
set -eo pipefail
python3 tests/adapter.py package |
    docker run --rm -i --network none --init reduced-salt \
        -s -m package_replay --tb=no --no-showlocals
```

## Pytest verification

The default selection contains 84 candidate tests. The 49 marked
`differential` also run against the reference. The other 35 check
candidate-only behavior. The private selection contains five cases per
interpreter, including separate policy and client parameters.

The previous runner recorded 24 distinct observation names. It assigned
`apply` to both the highstate sequence and the filesystem scenario, so the
second assignment replaced the first before comparison. Pytest stores each
test's mapping separately and retains all 25 original observations. The highstate
test checks all three runs in one process. The service tests parameterize the
six phases and verify event order separately.

An initial [push run](https://github.com/Migijin/salt_zero/actions/runs/50149024028)
passed the test bodies but failed the 30-second shutdown deadline. Signalling
the whole group sent TERM both to the minion and to its forwarding supervisor.
Teardown now lets the supervisor forward the signal and keeps the master alive
during drain. The 30-second limit and failure on forced cleanup remain.

### Final pass after PR #12

[Hosted Debian at 12588c30ba](https://github.com/Migijin/salt_zero/actions/runs/50235575220)
passed all 84 default cases, including 49 reference comparisons. The 10
deselections split into four disposable cases, five private function cases
and one private distribution case. D2–D5 passed in separate Docker runs
for both reference and candidate. The subsequent four-version D3 run
[also passed on both](https://github.com/Migijin/salt_zero/actions/runs/50236015945).
The public tests issue no production requests. Local arm64 replay passed
five function cases per interpreter and the candidate L5 build and lifecycle.
The pinned L5 failure is recorded below. Tornado reported a deprecated
event-loop lookup and the private reference emitted cryptography warnings.

### Follow-up after PR #8

[Hosted Debian at 3f5903f9ff](https://github.com/Migijin/salt_zero/actions/runs/50231737291)
passed 80 public cases, including 46 against the pinned reference. Five
private cases were deselected. A5 checks a real master request before and
after invalidating the credential in the shared test cache. H4 checks
render failure and retry. F4 uses the existing Debian nobody account and
nogroup without creating accounts or writing home directories.

[Hosted Debian at ccf3499daf](https://github.com/Migijin/salt_zero/actions/runs/50205976538)
passed 75 cases including 41 differential cases. The two subsequent B4
parameters passed locally via `python -m pytest -q integration/test_upgrades.py`
with both interpreters. The private command above passed all five cases on
each interpreter with the rebuilt candidate runtime. Public and private
selections remain separate. The local arm64 environment used private
network, PID, UTS and mount namespaces with the same Debian layer and
installed wheel checks described below.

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
The local image used copied ip and Git executables with their required libraries. Hosted Docker installs Debian iproute2 and git.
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

* R3 originally failed on the pinned source because real resource jobs
  lacked __minion__ even though the isolated loader supported it. Both
  runtimes now verify owner identity via opts. The candidate also verifies
  the nested call using its managing execution loader. The per-resource
  function surface remains restricted.
* L5 failed before restoring the legacy resource pillar helper and still
  fails on pinned Salt. The installed Salt API and the reviewed extension
  establish the need. The candidate returns the configured subtree without
  retaining a global snapshot.
* A disconnected accepted minion yields an explicit no-response result,
  not an empty mapping. S4 checks that diagnostic before reauthentication.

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
  candidate now uses exist_ok=True for this directory. C1 reproduced
  one empty result and one correct result before the fix. Both workers
  now return the correct result. X1 retains its visibility assertion for
  the unchanged reference. Cache expiry is a separate issue.
* The comparison exposed two formula gaps.
  On the old candidate H3 failed with three missing test.show_notification
  functions. The reference returned text, success and no changes. The
  restored state implements the same contract, including missing text errors.
  In [run 50204962235](https://github.com/Migijin/salt_zero/actions/runs/50204962235)
  pinned Salt failed B2 preview without a guard. git.config_set queried
  the absent checkout even though git.latest only planned its creation.
  The tested combination uses the observed onlyif pattern with a synthetic
  .git directory check. Unguarded initial preview remains a baseline gap.
* Rejected credentials and the intentionally failed state emit errors.
  Other warnings include optional reference returners, deprecated client
  configuration fallback and pending tasks or unclosed clients at exit.
  A clean process exit does not prove leak-free shutdown.

## Requirement-level evidence

The [source review](capabilities.md#final-z40-source-review-after-pr-12)
identifies **13 distinct state functions** in direct assignments outside
lexical Jinja guards. Eleven have real local operations, one has a controlled
service dependency and one is Windows-only. Across the wider **32-function**
closure, 21 have real local operations, eight have controlled dependencies,
one is disabled by configuration and two await Windows certification.
These are function-level evidence counts. No percentage of production jobs
or of the 102 argument combinations can be inferred. A referenced SLS
can be assigned to a target that no longer exists.

| Evidence group | Direct unguarded functions | Additional functions in the closure |
|---|---|---|
| Real operations | cmd.run, file.absent, file.directory, file.managed, file.recurse, file.replace, git.latest, group.present, pkg.latest, pkg.uptodate, user.present | file.exists, file.symlink, git.config_set, mount.fstab_present, mount.mounted, pkg.installed, pkgrepo.managed, test.fail_without_changes, test.nop, test.show_notification |
| Controlled dependencies | service.running | service.dead, module.run, moosefs.client_usable, tailscale.dns_managed, tailscale.enrolled, tailscale.policy_managed, tailscale.serve_managed |
| Inactive | None | macpackage.installed |
| Deferred | chocolatey.uninstalled | chocolatey.installed |

### 1. Verified requirements

The scenario table links tests for authentication, targeting, rendering,
ordering, file state, version constraints and convergence. R3 verifies
real authenticated dispatch with synthetic IDs. D2 through D5 exercise
both interpreters independently against disposable system state. The
signed repository rejects unsigned metadata and compares the entire dpkg
inventory after each change. The final removal restores the original inventory. S4 verifies
minion process replacement and schedule deletion. C2 demonstrates why a
new file need not appear until the default cache entry expires.

### 2. Controlled substitutes

S2 and D4 cover different layers. D4 starts, restarts and stops a process
through Debian's service command using a disposable init script and a
controlled runlevel. B4 simulates the package execution functions. L1
through L4 replay reviewed code with external effects controlled. L5
loads original Python package code with synthetic inventory. PAM uses a
generated verifier. None of these tests calls a live control plane.

### 3. Inactive or irrelevant under observed inputs

The all-target package override disables macpackage.installed even when
the containing SLS is selected. The two inaccessible directories are
outside configured includes and roots. Wider checkout-only examples
are not added to the active denominator solely because they exist.

### 4. Unverified requirements needing maintainer review

No exclusions have been approved. The [targeted review](pre-migration-gates.md#dedicated-pillar-rule-and-active-resource)
found an obsolete assignment for an active OpenWrt resource. Its manager
inventory and grain-selected package policy remain required. Debian APT
tests do not exercise that extension's package operations. The private template branches,
custom grain values, complete loop inputs and 102 argument projections
have not all been replayed. Source resolution covers 31 include edges
and 18 template paths, without rendering production data. Additional gaps
include real pam_unix credentials, signed key rotation, simultaneous
ownership of an identical typed ID, external API failures, non-loopback
inventory, in-flight job interruption, recovery under network partitions,
and leak-free shutdown under load. Verify unguarded Git preview, boot-time
mount persistence, service-manager specifics and partial application
recovery separately. The checkout candidates for standalone APK, npm, Steam, WSL,
network, OVS, Home Assistant, Hermes, additional OpenWrt commands, alternatives and account
helpers still need activation evidence. The real extension fails on the
pinned source. The new candidate compatibility lookup needs maintainer
review.

### 5. Native platform certification deferred

Ubuntu, Raspberry Pi OS, macOS including Homebrew, and Windows including
Chocolatey and WinRepo require native release verification. Debian tests
cannot certify those systems. The macOS package override would need a new
review before enabling the missing provider.

## Checkpoint

The [bounded migration exceptions](pre-migration-gates.md#proposed-bounded-migration-exceptions)
and release deferrals await explicit acceptance. Existing evidence stands for
this documentation review. Preserve the pinned reference and compare the
same observations at migration checkpoints. Do not start Z38 on the
strength of these partial results.
