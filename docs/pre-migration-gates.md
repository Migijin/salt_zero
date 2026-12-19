# Pre-migration review after PR #14

Measurements use `ad108df1eb`. This follow-up to [PR #15](https://github.com/Migijin/salt_zero/pull/15)
records the maintainer's licensing decision and the targeted OpenWrt review.
**Z38 has no authorization to start.** No production action is part of acceptance.

| Decision | Disposition |
|---|---|
| Z00 | Plain Apache-2.0 confirmed for Salt Zero and the maintainer's original POP contributions. Preserve third-party terms. Apply the source boundary below. |
| Z34 | Ready for acceptance of the measured keep list, contingent on Z40. |
| Z40 | Accept or amend M1–M4 and R1–R3 below. The dedicated rule is obsolete. Keep the active router and its managing inventory. |

The two outstanding maintainer decisions are the Z34 keep list and Z40
exceptions. Record explicit acceptance against a revision. A documentation
merge does not by itself accept either gate.

## Z00 · Evidence and limits

Tyler Levy Conde authored the fork's gitlink commit `2fbac0d554` and import
`93b675de54`. The imported pyproject names the same author. The former
gitlink specifies **23cc8b2ddaaecabe4cb9ddfa882e8df010957f84**.
The import and current ext/pop trees both have ID
`07a05dd9d6480de8027728d569436c00a3cf7008` including paths, modes and
contents of all 281 files. This proves continuity since import.

**Provenance limit.** No original commit object or submodule URL was
available. The gitlink establishes the intended revision. The checks below
verify the available source independently. Do not claim an exact match to
the unavailable Git history or assume a single author. Reopen that comparison
only if the original tree becomes available or a specific disputed file
requires it.

### Independent archive checks

Downloaded release artifacts in memory and verified their SHA-256 against
PyPI JSON before reading members. No package code ran. For the sdist remove
the distribution directory prefix. For wheels compare relative to ext/pop/src.
Count equal bytes at matching paths, irrespective of archive mode.

* [pluggable-namespace 2.2.1 source](https://pypi.org/project/pluggable-namespace/2.2.1/#files)
  matches **83/83** src files including **15/15** pns files. Of 281 imported
  paths, 87 have counterparts and 86 match exactly. The only overlapping
  difference is pyproject.toml substituting version 2.2.1 for dynamic
  versioning. The other 194 paths include all 185 test paths. The sdist
  has an Apache classifier and no dedicated license or NOTICE file.
* [pluggable-namespace 2.2.0 wheel](https://pypi.org/project/pluggable-namespace/2.2.0/#files)
  includes LICENSE.txt naming Tyler Levy Conde (2025) and a **restricted**
  MIT-style grant excluding designated parties. Of 82 corresponding files,
  62 are identical, including nine pns files. The later classifier alone
  does not establish an independent unrestricted grant. Do not label the
  earlier terms MIT or copy their exclusions into Apache-2.0.
* For third-party leads, compare Python files with
  `SequenceMatcher(None, imported.splitlines(), original.splitlines(), autojunk=False)`
  on bytes. Sum matching block lengths. [pop 27.1.0](https://pypi.org/project/pop/27.1.0/#files)
  names Thomas S Hatch. Its pop/verify.py matches 120/129 lines in
  pns/verify.py, including 70 consecutive lines.
  [rend 7.0.2](https://pypi.org/project/rend/7.0.2/#files) names VMware, Inc.
  Corresponding files under _rend match 141/191 lines in output/nested.py,
  92/136 in rend/init.py, 42/85 in rend/jinja.py and 20/179 in
  rend/yaml_file.py. These are strong provenance leads, not proof of a
  particular author's contribution or an exhaustive history. Both wheels
  carry Apache-2.0 text and no separate NOTICE. Check original revisions
  for attributions even for files scheduled for removal.

| Artifact | Verified SHA-256 |
|---|---|
| pluggable_namespace-2.2.1.tar.gz | dbc0e5fb62c850fec62d98da203e734d23d605367e99a984c9d9eef21c222dda |
| pluggable_namespace-2.2.0-py3-none-any.whl | 618c9997a2b538ceed461ecdd95536c647a37ae1f3a1f1c015835873e2b7a8f3 |
| pop-27.1.0-py3-none-any.whl | 6ea71286823115ee7407803721d7a1cd07d11773ce99fa2c8d895f04c39fd311 |
| rend-7.0.2-py3-none-any.whl | b8cd7b222285e83de01ce2865a34d664e4ca38ee5a6567c1daf84cda021cc52f |

### Licensing decision and third-party boundary

On 2026-12-19 the maintainer specified **plain Apache-2.0** for Salt Zero and
their original POP contributions, without the previous exclusions. This
decision covers the maintainer's work in the imported tree identified above.
The historical wheel documents earlier terms. It is neither the source to
vendor nor a license template. Keep the existing project SPDX identifier.
This decision does not relicense anyone else's contribution.

| Material | Treatment for subsequent work |
|---|---|
| Original Salt Zero and maintainer-authored POP | Use plain Apache-2.0. Preserve existing Salt notices and historical authorship. |
| pns/verify.py | Treat as derived from pop/verify.py, pop 27.1.0, Apache-2.0. Preserve attribution and identify the adapted signature checks. |
| _rend/rend/{init,jinja,yaml_file}.py and _rend/output/nested.py | Treat as derived from rend 7.0.2, Apache-2.0. Retain attribution while present. Exclude these renderers from the proposed loader. |
| Unidentified or conflicting material | Exclude from the native implementation and distributions unless the applicable grant is established. If necessary, implement only the required behavior independently from the contract. Never infer rights from a classifier or a passing probe. |

No incompatible term was identified in the proposed loader subset beyond
the earlier restriction addressed for the maintainer's own work. The archive
comparisons do not establish rights in omitted test or tooling files. Leave
those outside the new backend. The current wheel excludes ext/pop.

For Apache-derived files, [section 4](https://www.apache.org/licenses/LICENSE-2.0#redistribution)
requires supplying the license, retaining pertinent notices, marking changed
files prominently and reproducing applicable upstream NOTICE attributions
when supplied. Both compared wheels include Apache text without a separate
NOTICE. Retain the source credits above and mark changes when integrating
adapted code. Keep NOTICE informational. Verify the distribution contents
at packaging time.

Preserve Salt's [LICENSE](../LICENSE), [NOTICE](../NOTICE) and
[AUTHORS](../AUTHORS), including the PAM MIT terms. Preserve the Google
copyright in ipaddress, Python provenance in ssl_match_hostname and the
Windows public-domain notice. Include applicable [Python license terms](https://docs.python.org/3/license.html)
and change summaries for bundled Python-derived helpers in release packaging.
No historical file, notice or imported implementation was rewritten here.

## Z34 · Final measured baseline

Compared the pinned Salt reference `c9d3750e5a` with merged PR #14,
before adding this document. Recounted both Git archives and checked the
current tree with `python3 docs/measure.py`. Counts include comments and
blank lines. Symlinks count only as paths. All-Python counts include
imported POP. Runtime counts include compatibility code.

| Measure | Reference | PR #14 | Net reduction |
|---|---:|---:|---:|
| Tracked files | 6,349 | 720 | 88.66% |
| All Python lines | 1,170,059 | 248,355 | 78.77% |
| Runtime files | 1,047 | 393 | 62.46% |
| Runtime Python lines | 553,745 | 236,707 | 57.25% |
| Runtime source bytes | 19,113,156 | 8,105,684 | 57.59% |
| Execution and state implementations | 265 + 127 | 84 + 35 | 69.64% |
| Declared runtime dependency names | 59 | 30 | 49.15% |
| Grains / utilities / other plugins | 12 / 192 / 193 | 4 / 116 / 59 | 8 / 76 / 134 fewer |
| Workflow files | 31 | 1 | 30 fewer |

The runtime has 383 Python files, 39 directories including salt and 36
regular packages. The [Phase 1D checkpoint](reduction-report.md#phase-1d)
has 16 fewer runtime lines. Subsequent fixes touched roots, minion, test
states and resource helpers. Test-only pytest and build-only setuptools
are separate from the 30 declared names across platform markers.

In a fresh temporary directory with a clean Git export of the packaging
inputs, ran `uv build --wheel --python 3.13`. All 393 uncompressed salt/
members matched the tracked files byte for byte, **8,105,684 installed
payload bytes** excluding metadata, bytecode and dependencies. No upstream
installed-size comparison is claimed. The table compares source to source.

`git diff -M --name-status c9d3750e5a ad108df1eb` reports 5,673 deleted
paths, 44 additions, 100 modifications and 116 rename matches. Of these,
113 matches end in salt/ext/compat, including 83 exact matches with
52,132 lines. Rename detection is heuristic. No moves are counted as
savings. Net removal is **317,038 runtime Python lines**.

### Keep list for approval

| Scope | Retain because |
|---|---|
| Shared runtime and transitional code, 258 Python files / 122,914 lines | One Debian master, persistent minions, key lifecycle, authentication, PAM, ACLs, filtered wire dispatch, masking, ZeroMQ and local IPC. Keep configuration, logging, process lifecycle, local cache, events, jobs, mine, scheduler and seven administrative CLIs. |
| Within that shared set | Local base roots and transfers, Jinja/YAML, pillar isolation, grains, highstate, requisites, dry runs, resource registration and owner dispatch, T@ matching, loader context, synchronization, extension entry points, serialization, runners and wheel. Keep 20 execution and four state control implementations. |
| Temporary compatibility, 125 Python files / 113,793 lines | 64 execution, 31 state, three grain, 21 utility implementations and six initializers. Retain Debian package, account, file, Git, SSH, service, mount, storage, network and command behavior. Keep Windows, Chocolatey, WinRepo, macOS and Homebrew paths pending native evidence. |
| Temporary review debt | Keep the existing loader and legacy adapters through Z40. Revisit platform fallbacks, conditional providers and shared helpers using the [runtime audit](runtime-audit.md) and [manifest](capabilities.md). The largest provider pair is file state and execution at 16,888 lines. Their retention protects ownership, permissions, templates and ordering. No blanket claim that every branch is necessary. |

The [POP inventory](pop-evaluation.md#reduction-inventory) is separate from the
runtime. Its proposed exclusions remain unimplemented.

## Z40 · Decisions on existing evidence

The [PR #14 run](https://github.com/Migijin/salt_zero/actions/runs/50425710309)
passed 95 public tests including 49 differential cases and 11 characterization
probes. Four disposable checks passed separately on each runtime. The prior
[private replay](integration-coverage.md#final-pass-after-pr-12) passed five
cases per interpreter and L5 on the candidate. Pinned L5 failed. No tests
were repeated for this review. The [coverage ledger](integration-coverage.md#requirement-level-evidence)
counts 21 real, eight controlled, one inactive and two deferred functions
among 32. This does not certify all 102 argument combinations.

### Dedicated pillar rule and active resource

**Recommend retiring only the unmatched dedicated pillar mapping.** The
maintainer confirmed the router remains active. Keep the managing minion,
OpenWrt resource inventory, SSH configuration, resource targeting and
grain-selected package state. This finding authorizes no production edit.

* In the local state history the exact selector was added and removed on
  August 13. The dedicated pillar mapping arrived on August 25 alongside
  proxy configuration changes. The resource inventory was introduced and
  reshaped the same day. Later host record changes did not supply the SLS.
  Neither flat nor directory-init form exists in the available pillar history.
  The current mapping cannot contribute data. It is one of 29 direct
  assignments, so the unchanged production count remains 28 resolved.
* Three other pillar files assigned to the managing target hold resource,
  proxy and SSH records. The installed OpenWrt extension's init and discover
  read the manager's `resources.openwrt.hosts` via
  [pillar_resources_tree](../salt/utils/resources.py). The extension looks
  up the resource by ID within that mapping. The separate SSH roster consumes
  the manager's SSH data. These references do not require a same-name SLS.
* The extension defaults the OS grain to OpenWrt. The direct grain match
  selects `pkg.uptodate` without pillar reads, generated calls or includes.
  The virtual pkg provider calls openwrt.run to check for remote APK before
  offering list_upgrades and upgrade. Even provider selection can contact
  the router, so inspection stopped at source. This confirms
  an external resource use case without implying native OpenWrt support or
  an observed package mutation.
* Both installed resource state entry points pass the manager's initial
  pillar and a manager-authenticated file client while selecting the resource
  ID. [State initialization](../salt/state.py) reuses a nonempty initial
  pillar without an override. Empty input or an explicit nonempty override
  can request fresh compilation by ID. If that path matches the dangling
  assignment, [pillar rendering](../salt/pillar.py) can report a missing
  SLS. This is an error risk, not evidence of a data dependency.

No consumer of dedicated data was found in these paths. Operational cleanup
is a separate change. Do not remove the resource, create an empty substitute
or retire any other record as a side effect. Evidence is read-only history
and static consumer inspection. No templates, jobs or router operations ran.

### Proposed bounded migration exceptions

The maintainer owns acceptance. Each exception expires at the stated
boundary. Earlier discovery of affected active behavior reopens the case.
Keep the existing assertions, reference differences and isolation requirements.

| ID | Scope allowed during migration | Required before going further |
|---|---|---|
| M1 | Exclude the obsolete mapping from required input. Use reviewed sanitized branches for the 102 observed argument projections. Keep disabled macpackage and unproven checkout branches inactive. | Before changing affected render or pillar behavior, replay newly active branches. Before changing the OpenWrt adapter or its loader path, verify manager inventory, resource identity, pillar fallback and package dispatch with simulated SSH and APK. |
| M2 | Preserve the candidate managing-minion access and legacy pillar lookup where pinned R3 and L5 lack them. Limit current evidence to distinct owners and tested IDs. | Before changing owner resolution, verify identical typed IDs under different owners. Cross-owner leakage or authorization bypass always blocks migration. |
| M3 | Accept existing cold-directory, targeted refresh and reconnect coverage for evaluation and backend minimization. | Before replacing refresh, scheduling or job lifecycle paths, verify cache expiry, in-flight cancellation and concurrent shutdown on those paths. |
| M4 | Accept controlled service, PAM and external dependencies and the observed guarded Git preview. | Require faithful offline effects before changing adapters. Reopen unguarded initial checkout if activated. Keep authentication, dry-run and idempotence assertions mandatory. |

### Proposed release-certification deferrals

| ID | Evidence required before release |
|---|---|
| R1 | Native Ubuntu, Raspberry Pi OS, macOS/Homebrew and Windows/Chocolatey/WinRepo behavior. |
| R2 | Real PAM credentials, signing-key rotation, non-loopback inventory, network partition recovery, live API failures, service manager behavior and boot-time mount persistence. |
| R3 | Recovery after interrupted or partial changes, leak-free shutdown under load, whole-lab equivalence, coexistence, key migration and rollback. |

Approval permits only the stated deferrals. Release certification and any
production verification require separate authorization.
