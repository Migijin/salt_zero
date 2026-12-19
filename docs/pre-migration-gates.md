# Pre-migration review after PR #14

Baseline `ad108df1eb`. **Z38 remains blocked.** Review each decision independently.
Merging this evidence does not grant rights, approve exceptions or authorize migration.

| Decision | Recommendation | Required maintainer action |
|---|---|---|
| Z00 rights | Hold | Supply original history and confirm authority for an unrestricted Apache-2.0 grant on the exact import. Resolve third-party notices before redistribution. |
| Z34 scope | Accept the measured keep list below as the migration baseline | Approve retained core and temporary providers, or identify exclusions. Final closure depends on Z40. |
| Z40 assignment | Hold | Confirm whether the literal target still needs dedicated pillar data. Restore intended input or retire the assignment separately under production change control. |
| Z40 behavior | Hold | Decide each row M1–M4 below. Supply evidence or explicitly approve a bounded exception with an owner and follow-up. |
| Z40 release scope | Defer R1–R3 only with approval | Confirm these can wait for release testing. No release or whole-lab certification is implied. |

## Z00 · Evidence and limits

Tyler Levy Conde authored the fork's gitlink commit `2fbac0d554` and import
`93b675de54`. The imported pyproject names the same author. The former
gitlink specifies **23cc8b2ddaaecabe4cb9ddfa882e8df010957f84**.
The import and current ext/pop trees both have ID
`07a05dd9d6480de8027728d569436c00a3cf7008` including paths, modes and
contents of all 281 files. This proves continuity since import.

**Original commit verification is incomplete.** The fork lacks the commit
object and a submodule URL. Local repository and public commit searches did
not recover it. With an authenticated original clone, run these read-only
checks, review merge and co-author history, and compare any differing paths
including omitted license files and executable bits.

```sh
rev=23cc8b2ddaaecabe4cb9ddfa882e8df010957f84
git -C "$ORIGINAL" rev-parse "$rev^{tree}"
git rev-parse 93b675de54:ext/pop
git -C "$ORIGINAL" shortlog -sne "$rev"
git -C "$ORIGINAL" log --format=fuller "$rev" -- LICENSE LICENSE.txt NOTICE pyproject.toml
git -C "$ORIGINAL" ls-tree -r "$rev" | diff -u - <(git ls-tree -r 93b675de54:ext/pop)
```

The last command uses Bash. Keep author addresses local. Authorship metadata
alone cannot identify all contributors, employers or rights holders.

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

### Notice checklist before integration

1. Record a dated grant from authorized rights holders covering the exact
   tree for their contributions under **plain Apache-2.0**, with no added
   exclusions. Verify third-party grants separately. Resolve unsupported
   contributions before use. Preserve the historical license evidence.
2. Under [Apache-2.0 section 4](https://www.apache.org/licenses/LICENSE-2.0#redistribution),
   ship the license, retain pertinent copyright, patent, trademark and
   attribution notices, mark modified files prominently and reproduce
   relevant upstream NOTICE attributions when supplied. Credit the verified
   upstream sources with versions and changed paths. Keep NOTICE informational.
3. Preserve Salt's [LICENSE](../LICENSE), [NOTICE](../NOTICE) and
   [AUTHORS](../AUTHORS). The wheel contains all three. Preserve the PAM
   MIT terms, Python-derived helper provenance and Windows public-domain
   notice. Review the PSF terms for ipaddress and ssl_match_hostname
   separately. No replacement license, notice edits or redistribution
   clearance are part of this review. The runtime wheel excludes ext/pop.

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

**Assignment finding.** One of 29 direct pillar assignments still has no
flat or directory-init source. Its literal target and SLS name coincide.
History shows removal of an exact state selector before the pillar rule was
added. Three other directly assigned pillar files reference the identity,
including resource inventory. A wildcard state selector remains. These
facts establish a broken mapping, not retirement or current activity.
Keep it unresolved until the owner confirms intended data and targeting.
After an authorized correction, repeat source resolution and isolated
compilation. No production changes, rendering, key inspection or jobs.

| ID | Decision before migration |
|---|---|
| M1 | Resolve the assignment above. Verify private generated branches, grain values, argument projections and checkout activation, or list exactly which cases may wait. Keep the disabled macpackage override inactive pending review. |
| M2 | Approve candidate-specific managing-minion dispatch and legacy resource pillar lookup against the documented R3 and L5 reference failures. Require evidence or a scoped exception for identical typed IDs with different owners. |
| M3 | Decide whether real cache expiry and refresh races, in-flight cancellation and concurrent shutdown need more evidence before loader work. The fixed cold-directory race is separate. |
| M4 | Confirm controlled service, PAM and external provider substitutes are sufficient for migration. Confirm guarded Git preview is the required case or cover unguarded first checkout. |

| ID | Proposed release verification if deferral is accepted |
|---|---|
| R1 | Native Ubuntu, Raspberry Pi OS, macOS/Homebrew and Windows/Chocolatey/WinRepo behavior. |
| R2 | Real PAM credentials, signing-key rotation, non-loopback inventory, network partition recovery, live API failures, service manager behavior and boot-time mount persistence. |
| R3 | Recovery after interrupted or partial changes, leak-free shutdown under load, whole-lab equivalence, coexistence, key migration and rollback. |

Record decisions with approver, scope, revision, rationale and follow-up.
Until accepted, every unverified active requirement remains open.
