> For the verified PR #14 baseline and keep list, see [Z34](pre-migration-gates.md#z34--final-measured-baseline).

# Phase 1 reduction

Experimental branch `feat/initial-reduction`. Reference
`c9d3750e5afbbddb29365e0d9daefdb54601469f`. Runtime checkpoint
`4349577d4a`. The representative Debian gate passed. Whole-lab parity and
migration safety remain open. No production rendering, jobs, service changes,
deployment or merge.

## Footprint

| Measure | Reference | Reduced | Reduction |
|---|---:|---:|---:|
| Tracked files including this report | 6,349 | 760 | 88.03% |
| All Python lines | 1,170,059 | 288,620 | 75.33% |
| Files in salt/ | 1,047 | 458 | 56.26% |
| Python lines in salt/ | 553,745 | 279,657 | 49.50% |
| Execution modules | 265 | 88 | 66.79% |
| States | 127 | 35 | 72.44% |
| Execution and state implementations combined | 392 | 123 | 68.62% |
| Grains | 12 | 9 | 25.00% |
| Utilities | 192 | 131 | 31.77% |
| Other plugin implementations | 193 | 73 | 62.18% |
| Regular files under tests/ | 2,452 | 2 | 99.92% |
| Test tree lines including fixtures | 612,138 | 227 | 99.96% |
| Test Python lines | 585,374 | 214 | 99.96% |
| Active GitHub workflow files | 31 | 1 | 96.77% |
| Declared runtime dependency names | 59 | 36 | 38.98% |
| Separate test and development requirements | 19 | 0 | 100% |

Run `python3 docs/measure.py` on a clean checkout. For the reference use
the same script from outside the reference checkout. Counts use tracked
paths and physical lines including comments, blank lines and docstrings.
Symlinks count only toward total files. Plugin counts exclude package
initializers and count Python files rather than virtual names. The script
lists other plugin directories and folds compatibility paths back into
their original categories. POP is included in total Python, outside tests/.
Requirements count unique names across markers in base, crypto, zeromq,
pytest and build inputs. Build-system requirements are separate.

| Python subsystem | Reference lines | Reduced lines |
|---|---:|---:|
| Execution | 210,251 | 90,249 |
| States | 66,868 | 36,800 |
| Grains | 4,443 | 3,587 |
| Utilities | 100,068 | 67,512 |
| Other plugin directories | 49,110 | 18,766 |
| Top-level runtime | 30,837 | 27,453 |
| Client | 15,867 | 3,597 |
| Channel | 7,527 | 2,727 |
| Transport | 7,035 | 6,259 |
| Cluster and topology | 15,769 | 180 |
| Configuration | 7,382 | 5,425 |
| Loader | 3,946 | 3,773 |
| Cloud, netapi, SPM and SQLAlchemy packages | 15,070 | 0 |
| Upstream tools and pkg | 15,412 | 0 |

At the runtime checkpoint `git diff -M --name-status c9d3750e5a 4349577d4a`
shows 5,598 deletions, 125 rename matches including empty initializers, 36
modifications and eight additions. This report adds one path. Net Python
removal is 881,439 lines. The 122 provider files in compatibility account
for 126,119 surviving lines plus one line in its package initializer.
The other 153,537 Salt lines include shared runtime and migration residue.
The installed wheel's 458 Salt members total 9,647,445 uncompressed bytes.
The reference source subtree was 19,113,156 bytes. The reference harness
ran source directly, so there is no comparable installed baseline.

## Retention decisions

See [the sanitized manifest](capabilities.md) for direct calls, conditional
checkout candidates, provider relationships, extension entry points, grain
selectors and discovery limits. Static analysis covered 1,193 infrastructure
files plus 13 readable configuration files. The repository has issues disabled.

* Core keeps the master, persistent minion, key verification, PAM external
  authentication, authorization, secret masking, ZeroMQ, TCP for local IPC
  and shared channel code, cache, job returns, targeting, scheduling, mine,
  local roots, pillar isolation, Jinja and YAML, state compilation and requisites.
  Control modules include state, test, config, cp, grains, pillar, saltutil,
  sys and event. Four control states remain in salt/states.
* Compatibility holds 67 execution files, 31 states, five grains and
  19 utilities. Debian package, service, file, command, account, storage,
  networking, Git, SSH authorization and Windows providers live there.
  The original package paths extend Python's search path. The lazy loader
  adds only the four bundled directories after external and core paths.
  No provider is duplicated. Direct imports and raw loading are tested.
* Retained Windows and Chocolatey by maintainer request. Windows package
  and service calls need task, Chocolatey uses win_path, and WinRepo uses
  shared Git providers. Linux Homebrew loads mac_brew_pkg. SELinux enforcement
  detection protects file relabeling. The stock SELinux state was removed.
  Bundled providers remain executable trusted code, with extraction pending.
* Removed Windows providers unrelated to the inventory, most macOS and
  other OS providers, enterprise networking, public clouds, databases,
  remote fileservers, Git pillar, Salt SSH deployment, REST by maintainer
  decision, proxy and syndic daemons, Raft, peer links, replicated cache,
  failover selection, WebSocket, SSDP discovery, SPM, example integrations,
  upstream releases, platform installers, Nox, pytest plugins, packaging
  tests and the upstream documentation build. Git worktree and push
  operations, sample test functions and platform grain branches were pruned.
* Root configuration rejects non-base environments. Internal saltenv
  parameters still carry base through the state compiler, pillar and
  extension interfaces. Only local roots ship. Shared WinRepo Git code
  survives under compatibility without GitFS or GitPillar backend classes.
  No automatic repository checkout, pinning or migration was added.

The default POSIX commands retained are `salt`, `salt-call`, `salt-cp`,
`salt-key`, `salt-master`, `salt-minion` and `salt-run`. Removed entry points
are `salt-api`, `salt-cloud`, `salt-ssh`, `salt-syndic`, `salt-proxy`,
`salt-pip` and `spm`. Both metadata versions declare Python >=3.8. Original
classifiers named 3.8–3.10. Only 3.13.15 was exercised here. The metadata
floor needs independent verification. Package identity is still salt.
Never install this over a production Salt installation.

Removed direct requirements include aiohttp, apache-libcloud, cheroot,
cherrypy, contextvars, filelock, frozenlist, immutables, jaraco.context,
jaraco.functools, jaraco.text, lxml, more-itertools, multidict, the four
OpenTelemetry packages, pyasn1, pymssql, pyopenssl, virtualenv and xmltodict.
Optional telemetry hooks remain disabled without their packages. Build
is setuptools>=77. No separate Python test dependency is needed.
The build inputs still have version ranges and security floors. They are
not a lockfile. Debian is pinned by release in tests/Dockerfile.

## Verification

Local tests used a disposable Debian 13.8 arm64 filesystem with a private
mount, PID and network namespace, loopback only, temporary /tmp and /dev,
a clean environment and an unprivileged process. The filesystem archive
SHA-256 was `6bf9dd8e528e8b59aba65241842ec43567ab9ff163d6d444bb4701ece0f11093`.
The parent namespace exits after each run. The suite generates synthetic
keys, ports, roots, cache and config, terminates the daemons and waits.
The second minion tests pending-key exclusion and per-target pillar data.

Commands below use D for the temporary workspace, with the project build
inputs copied into reduced/ and the isolated suite mounted as /work/suite.py.
The namespace wrapper set up loopback, proc, scratch filesystems and chroot
before dropping privileges. The Docker commands in README.rst are the
portable CI entry point. Docker and Podman were unavailable locally and the
hosted workflow has not run.

```sh
uv venv --python 3.13 "$D/env"
uv pip install --python "$D/env/bin/python" -r requirements/zeromq.txt setuptools wheel
sudo -n unshare --net --mount --pid --fork --kill-child --mount-proc /bin/bash "$D/isolated"
uv build --wheel --no-build-isolation --python "$D/env/bin/python" --out-dir "$D/installed" "$D/reduced"
uv pip install --python "$D/env/bin/python" --target "$D/packages" "$D"/installed/*.whl
uv build --python "$D/env/bin/python" --out-dir "$D/dist" "$D/reduced"
uv build --no-build-isolation --python "$D/env/bin/python" --out-dir "$D/final" "$D/reduced"
ruff check --no-cache --select F821 salt
ruff check --no-cache tests docs
python3 docs/measure.py
git diff --check c9d3750e5a
```

* The first two commands used the reference tree. Early harness runs
  exposed client creation before key readiness and default pillar masking.
  Waiting for the client key and checking both masked and explicitly
  unmasked synthetic responses resolved those failures.
* The reference and subsequent daemon, topology, compatibility wheel and
  final pruning checkpoints exited zero. A pending minion received no
  wildcard ping result. Both accepted minions answered. The pillar marker
  rendered only for its assigned minion. Debian base-files was already
  installed, pkg ran before file, dry run proposed creation without writing,
  apply transferred and rendered the file, repeat returned no changes,
  and a deliberately failing state blocked its dependent file. The expected
  failure logs an error. These are semantic assertions on independent
  fixtures, not a full differential comparison.
* The expanded wheel suite also checked invalid topology, roots and
  fileserver settings, aptpkg selection, direct compatibility imports,
  pkg_resource raw loading and a synthetic extension using __virtual__,
  __func_alias__ and __salt__. No reference source was on its import path.
  The clean resolution installed 37 packages including Salt. Rebuilt wheels
  were installed with --no-deps --reinstall into that target. Both sdist
  and wheel builds passed. Moving the license-files field to project metadata
  removed a setuptools deprecation. All 458 final package members matched
  the tested wheel byte for byte.
* Ruff 0.17.7 passed the two scopes above. Full upstream lint and test
  matrices were retired. The repeated AST import and literal dunder audit
  left optional generated salt._syspaths and runner mine calling salt.execute,
  which exists in runners/salt.py. Computed names remain outside this proof.

## Gaps and next reductions

1. Replay sanitized examples of actual top selection, generated names,
   custom resources, PAM authorization, scheduled mine, WinRepo and Windows
   branches. No PAM login, Windows host, package mutation, real extension,
   service manager or live tailnet was exercised. Resolve the missing extension
   providers listed in the manifest before further provider cuts.
2. Trace file, cmd, package, service, Git and network functions on those fixtures.
   Conditional logic remains inside shared providers. Trim the unused portions
   after confirming alias, requisite and internal callers. Separate remaining
   platform helpers and WinRepo's Git implementation.
3. Remove residual topology flags, disabled tracing hooks, legacy resource
   dispatch and environment merging as their callers are characterized.
   Root constraints do not prove removal of every multi-environment path.
   Test reconnect, denied credentials, shutdown under load, rollback, and
   independently initialized whole-lab parity before certification.
4. POP remains untouched. All 281 paths are ordinary files. The former
   gitlink at 2fbac0d554 recorded 23cc8b2ddaaecabe4cb9ddfa882e8df010957f84
   before the import at 93b675de54. Apache-2.0 is intended and POP metadata
   has an Apache classifier. A classifier cannot establish rights. Confirm
   the imported content against the source and resolve third-party notices
   and rights-holder authorization before integration.

Rollback is local. Return to the reference revision in a separate checkout
or revert the focused commits in reverse order. No installed services or
configuration require rollback.

## Phase 1B · PR [#5](https://github.com/Migijin/salt_zero/pull/5)

Reference ed72808e1193b17d7249af3db4c5177f7b2dbf69, runtime 0ebf57ce52.
The preceding sections are the historical Phase 1 record. The comparison
uses the same tracked-file method and the original c9d3750e5a reference.
A negative reduction means growth.

| Measure | Original | Phase 1 | Phase 1B | Reduction since Phase 1 | Overall reduction |
|---|---:|---:|---:|---:|---:|
| Tracked files | 6349 | 760 | 707 | 7.0% | 88.9% |
| Python LOC | 1170059 | 288620 | 257647 | 10.7% | 78.0% |
| Salt files | 1047 | 458 | 406 | 11.4% | 61.2% |
| Salt Python LOC | 553745 | 279657 | 248627 | 11.1% | 55.1% |
| Execution modules | 265 | 88 | 87 | 1.1% | 67.2% |
| States | 127 | 35 | 35 | 0.0% | 72.4% |
| Grains | 12 | 9 | 9 | 0.0% | 25.0% |
| Utilities | 192 | 131 | 117 | 10.7% | 39.1% |
| Other plugins | 193 | 73 | 59 | 19.2% | 69.4% |
| Test files | 2452 | 2 | 2 | 0.0% | 99.9% |
| Test tree lines | 612138 | 227 | 284 | -25.1% | 100.0% |
| Runtime requirements | 59 | 36 | 31 | 13.9% | 47.5% |
| Workflows | 31 | 1 | 1 | 0.0% | 96.8% |
| Execution LOC | 210251 | 90249 | 86786 | 3.8% | 58.7% |
| State LOC | 66868 | 36800 | 34924 | 5.1% | 47.8% |
| Grain LOC | 4443 | 3587 | 3518 | 1.9% | 20.8% |
| Utility LOC | 100068 | 67512 | 53902 | 20.2% | 46.1% |
| Other plugin LOC | 49110 | 18766 | 14839 | 20.9% | 69.8% |
| Engine LOC | 30837 | 27453 | 24132 | 12.1% | 21.7% |
| Configuration LOC | 7382 | 5425 | 3414 | 37.1% | 53.8% |
| Loader LOC | 3946 | 3773 | 3566 | 5.5% | 9.6% |
| Transport LOC | 7035 | 6259 | 5964 | 4.7% | 15.2% |
| Channel LOC | 7527 | 2727 | 2496 | 8.5% | 66.8% |
| Client LOC | 15867 | 3597 | 3383 | 5.9% | 78.7% |
| Cluster package LOC | 15769 | 180 | 0 | 100.0% | 100.0% |

Git reports 52 deletions, 63 modifications and three renames under salt/.
31,889 removed lines minus 859 additions yields **31,030 fewer runtime
Python lines**. The two package utility files moved unchanged into compat
(971 lines). Startup, ready and liveness sentinels moved to utils and
lost 13 lines net. Compatibility holds 120,667 lines. The remaining 127,960
include runtime and transitional code. The installed wheel contains 406
Salt members totaling 8,491,431 bytes uncompressed, down 12.0% from
9,647,445. All match the tracked files byte for byte. POP is unchanged.

### Decisions and remaining footprint

See the [file audit](runtime-audit.md) and [capability inventory](capabilities.md).
The audit covers imports, from-imports, literal dunder calls and virtual
names. A loader entry identifies dispatch potential. It does not establish
coverage of every function or platform.

* Local filesystem cache handles mine, jobs, pillar data and expiring auth
  tokens. Keep the separate localfs_key path for ID checks, key formats and
  permissions. Remove memory overlays, mmap, trie and sorted-key indexes,
  Redis token dispatch, migrations between backends and the extra job
  returner. Grain matching scans the local cache. T@ requires a registry.
  An atomic snapshot per hashed owner and a master writer lock preserve
  scoped updates across workers. Queries scan snapshots. Restart registration
  from trusted minions before relying on targeting after migration. Old
  mmap data is not imported. Concurrent owners of the same name, overlapping
  registration windows and large fleets need further testing.
* Remove cluster key generation, cross-master identity, syndic forwarding,
  peer acknowledgements, alternate top merge strategies and environment
  discovery in the highstate compiler. Keep base, includes, requisites,
  per-minion pillar compilation and the salt:// client API. Some parameters
  and file/URL parsing still carry environment names for legacy callers.
* Remove alternate worker handlers, their per-loop publishers, telemetry,
  beacons, engines, proxy routing, queue plugins, SDB, optional schemas,
  extra template engines, the legacy YAML loader, range targeting, splay,
  test wheel errors and unused output and serialization plugins. SDB URI
  configuration is unsupported. Keep state queue locks for concurrency.
  Preserve ordinary HTTP proxy settings and optional loader arguments used
  by extensions. The default master worker behavior still includes blocking
  calls. Replacing these is outside the reduction gate.
* The two largest files are file state and execution (8,447 lines each).
  Managed content, metadata, recursive copies, serialization, edits,
  links and archive dependencies share helpers. Removed unused patch,
  special-file, hardlink and retention operations. The minion (5,694)
  owns authentication, lifecycle, module refresh, resources, jobs and
  schedules. cmdmod (5,228) runs provider commands with environment, user,
  timeout and Windows handling. state.py (4,949) compiles and orders the
  state graph. pkg state (4,142), Git execution (3,982), master (3,948)
  and aptpkg (3,432) retain provider reconciliation, checkout operations,
  authorized job dispatch and Debian metadata respectively.
* Config, parsers and version still serve seven entry points, options,
  log setup, package identity and version comparisons. OptsDict supplies
  mutation isolation to loaders. Its nested proxies are unrelated to proxy
  minions. Logging supports redaction and diagnostics. Preserve event IPC,
  network discovery, minion target and ACL checks, schedule and data helpers
  for dispatch, mine, nested lookups and template filters. TCP also serves
  local IPC. Removing it on the strength of a ZeroMQ publication test
  would be unsafe. Keep HTTP for file and extension clients. Keep matchers
  for targeting and authorization, runners for administration and orchestration,
  wheel for key and root management, and JSON, YAML, Yamlex and MessagePack
  for rendering, merging and wire payloads.
* Debian network templates and Git identity wrappers support the retained
  providers. Existing setuptools metadata packages these and the compatibility
  paths. Removed upstream blame and release merge rules. Only the Debian
  integration workflow remains. No upstream publishing or PR templates.

### Dependency decisions

* Removed timelib, xxhash, attrs, importlib-metadata and zipp declarations.
  Hosted [failure 49655515657](https://github.com/Migijin/salt_zero/actions/runs/49655515657)
  involved a compiler-dependent timelib build. Existing dateutil covers
  calendar input, with numeric timestamp fallback. Relative natural-language
  dates are not certified. The standard library already handles entry points.
* Core imports include Jinja2, MarkupSafe, PyYAML, msgpack, pyzmq, tornado,
  cryptography, python-dateutil, croniter, psutil, distro, setproctitle,
  packaging, looseversion and jmespath. HTTP and trust consumers use
  requests, certifi and truststore. Keep security floors for urllib3,
  charset-normalizer, idna, cffi and pycparser on applicable dependency paths.
* Provider requirements include GitPython for WinRepo, python-gnupg for GPG,
  passlib and pycryptodomex for password helpers, and Windows markers for
  pythonnet, pywin32, wmi and tzdata. GitPython pulls gitdb and smmap.
  The isolated Linux resolution installed 31 packages including Salt.
  This differs from counting declared names across platforms. Setuptools
  remains a build requirement. No dedicated Python test packages were added.

### Validation and open gates

Hosted [baseline](https://github.com/Migijin/salt_zero/actions/runs/49656887212),
[scheduling and mine](https://github.com/Migijin/salt_zero/actions/runs/49682111512),
[worker reduction](https://github.com/Migijin/salt_zero/actions/runs/49683318154),
[top includes](https://github.com/Migijin/salt_zero/actions/runs/49683878316)
and [local token lifecycle](https://github.com/Migijin/salt_zero/actions/runs/49684150906)
passed. The last run tested 0ebf57ce52. CI built the Debian 13.8 image,
installed the project, ran pip check and invoked the unprivileged suite
without external networking.

Local commands below use the disposable directory D and the namespace
wrapper described above. The build input copy in src/ contained pyproject.toml,
README.rst, LICENSE, NOTICE, AUTHORS, requirements/ and the current salt/.
The installed run used no source-tree Salt on PYTHONPATH.

```sh
bash "$D/check"
uv build --python "$D/env/bin/python" --out-dir "$D/dist" "$D/src"
uv pip install --python "$D/env/bin/python" --target "$D/pkgfinal" "$D"/dist/*.whl
rsync -a --delete "$D/pkgfinal/" "$D/root/python/lib/python3.13/site-packages/"
cp tests/integration.py "$D/root/work/"
sudo -n unshare --net --mount --pid --fork --kill-child --mount-proc /bin/bash "$D/isolated"
"$D/lint/bin/ruff" check --no-cache --select F821 salt
"$D/lint/bin/ruff" check --no-cache tests docs
python3 docs/measure.py
git diff --check ed72808e11
```

The source checkpoints and final wheel passed after fixing two regressions.
A removed index helper block also contained the highstate target collapse
constant, which caused a ping failure. A deleted SQLite queue setting
was still read during daemon setup. Restored the constant and removed the
obsolete directory setup. The final wheel run exited zero on Python 3.13.15.
The suite retained the original authentication, highstate and isolation
assertions and added calendar and timestamp parsing, unsupported cache
rejection, local token expiry, included tops, scoped out-of-order registration,
T@ resolution, a scheduled file touch and cross-minion mine retrieval.
Synthetic token data exercises the configured auth type, not a live PAM
login. The config fallback deprecation and shutdown resource warnings
remain visible even on successful runs.

Next, replay generated calls against synthetic low states and test actual
Windows and WinRepo operations offline before cutting further. Check
non-base inputs at remaining fileclient and pillar boundaries, reduce leftover
configuration keys and loader shims, and characterize the scheduling and
CLI option sets before pruning them. Keep path and key validation in scope
during any cache simplification. No full-lab equivalence, production
certification, migration, merge or deployment occurred. Roll back this
development change as a unit to ed72808e11 with separate cache directories.

## Phase 1C

Reference master `b32011b6f64572d7b406657a33e495c362d8af9f`. Runtime
`1b549ee370`. Measured with `python3 docs/measure.py` after staging and
`git ls-files 'salt/*.py' | xargs wc -l`. Counts include both compatibility
and core. Test lines grew to cover additional behavior in the same suite.
Percentages use unrounded counts. Negative reductions denote growth.

| Measure | Original | Phase 1 | Phase 1B | Phase 1C | Reduction from 1B | Overall reduction |
|---|---:|---:|---:|---:|---:|---:|
| Tracked files | 6349 | 760 | 707 | 699 | 1.1% | 89.0% |
| Python LOC | 1170059 | 288620 | 257647 | 248530 | 3.5% | 78.8% |
| Salt files | 1047 | 458 | 406 | 397 | 2.2% | 62.1% |
| Salt Python LOC | 553745 | 279657 | 248627 | 239440 | 3.7% | 56.8% |
| Execution modules | 265 | 88 | 87 | 84 | 3.4% | 68.3% |
| States | 127 | 35 | 35 | 35 | 0.0% | 72.4% |
| Grains | 12 | 9 | 9 | 4 | 55.6% | 66.7% |
| Utilities | 192 | 131 | 117 | 116 | 0.9% | 39.6% |
| Other plugins | 193 | 73 | 59 | 59 | 0.0% | 69.4% |
| Test files | 2452 | 2 | 2 | 2 | 0.0% | 99.9% |
| Test tree lines | 612138 | 227 | 284 | 354 | -24.6% | 99.9% |
| Runtime requirements | 59 | 36 | 31 | 30 | 3.2% | 49.2% |
| Workflows | 31 | 1 | 1 | 1 | 0.0% | 96.8% |
| Execution LOC | 210251 | 90249 | 86786 | 82610 | 4.8% | 60.7% |
| State LOC | 66868 | 36800 | 34924 | 34063 | 2.5% | 49.1% |
| Grain LOC | 4443 | 3587 | 3518 | 1141 | 67.6% | 74.3% |
| Utility LOC | 100068 | 67512 | 53902 | 52451 | 2.7% | 47.6% |
| Other plugin LOC | 49110 | 18766 | 14839 | 14777 | 0.4% | 69.9% |
| Engine LOC | 30837 | 27453 | 24132 | 24035 | 0.4% | 22.1% |
| Configuration LOC | 7382 | 5425 | 3414 | 3274 | 4.1% | 55.6% |
| Loader LOC | 3946 | 3773 | 3566 | 3543 | 0.6% | 10.2% |
| Transport LOC | 7035 | 6259 | 5964 | 5964 | 0.0% | 15.2% |
| Channel LOC | 7527 | 2727 | 2496 | 2496 | 0.0% | 66.8% |
| Client LOC | 15867 | 3597 | 3383 | 3383 | 0.0% | 78.7% |
| Cluster package LOC | 15769 | 180 | 0 | 0 | unchanged | 100.0% |

### What changed

* `git diff --shortstat b32011b6f6 1b549ee370 -- salt` reports 9,884
  deletions and 697 insertions. Net runtime deletion is **9,187 lines**.
  Tests added 70 net lines. Git configuration parsing moved unchanged
  (274 lines). The resolver helper moved after reducing 1,245 lines to 110.
  Only its net loss counts. The compatibility tree holds 113,793 Python
  lines. The other 125,647 include shared runtime and CLI code.
* The installed wheel contained 397 salt/ files, 8,191,489 uncompressed
  bytes, down from 8,491,431. A Python zipfile check verified the path set
  and contents against every tracked package file. This excludes metadata,
  caches and dependencies. The isolated Linux target resolved 30 distributions
  including this project. The separate declared dependency count spans all
  markers. Removed distro by sharing os-release detection with version
  reporting. Phase 1B security floors, trust validation, provider packages
  and build requirements remain. psutil already supplies process monitoring
  and now supplies network addresses on minimal hosts lacking both network
  CLIs. No compiler, OS matrix or extra test dependency was added.
* The [grain audit](grains.md) records direct, targeting and indirect consumers.
  core.py dropped from 2,966 to 1,016 lines. Removed hardware inventory,
  per-disk probing, secure boot, trust store reporting, package metadata,
  unused process fields, forward FQDN lookups, GPU and memory reporting.
  The TLS trust path is independent. CPU flags, virtualization and LVM
  still have formula readers. WMI identity inputs stay local.
* Removed unsupported native service, IP, mount, account, timezone,
  locale, package group, patch and repository logic. Retained bsdtar
  detection for archive tooling and BSD/AIX partition labels as disk formats.
  Kept generic Linux/POSIX and platform-specific Windows and Darwin branches.
  Disabled native OS support does not limit external resource metadata.
* Configuration rejects active retired services and multi-master settings.
  Removed Thorium state dispatch, register persistence, SPM search roots,
  failback settings, duplicate minion loader and scheduler leader selection.
  Explicit base roots, a single scheduler, master liveness and the event
  bus remain. Extension sync no longer renders a top file to choose environments.
  Non-base sync fails before filesystem changes.

### Remaining large components

The [runtime audit](runtime-audit.md) tracks every Python file. These are
current reasons for retaining the largest files. Further cuts should use
fixtures for their specific interfaces.

| Component | Lines | Required behavior and next check |
|---|---:|---|
| states/file | 8,447 | Managed files, ownership, serialization, links, recursive trees and dry runs. Replay conditional checkout calls. |
| modules/file | 8,441 | Provider filesystem operations, hash and permission checks. Trace calls injected into other providers. |
| minion | 5,670 | Authentication, job lifecycle, schedule, mine and resource loaders. Verify full wire registration. |
| cmdmod | 5,200 | Shared provider commands, shell and Windows execution. Review shell and runas branches with fixtures. |
| state | 4,934 | Highstate compiler, ordering, requisites and failure propagation. Review remaining environment arguments. |
| modules/git | 3,982 | Formula checkout, configuration and revision operations. Exercise against a disposable local repository. |
| master | 3,948 | Key exchange, authorization, pillar isolation, events and job return routing. Retain security checks. |
| states/pkg | 3,721 | Installation, upgrade, removal and version handling. Exercise non-APT providers before narrowing aliases. |
| aptpkg | 3,432 | Package discovery, repository and transaction operations. Add isolated repository mutation coverage. |
| config | 3,010 | Daemon, client, root and security settings. Check remaining historical options against extension readers. |
| utils/parsers | 3,000 | Retained CLI argument and targeting contracts. Audit inherited switches independently. |

### Verification

The local wrapper used a disposable Debian 13.8 arm64 root, Python 3.13.15,
private network, mount and PID namespaces, loopback, synthetic fixtures,
temporary keys and non-root daemons. The baseline and intermediate source
runs used the same isolation. The wrapper paths below are local scratch
paths, with D denoting the private temporary directory.

```sh
bash "$D/check" integration
uv build --python "$D/env/bin/python" --out-dir "$D/dist4" "$D/src4"
uv pip install --python "$D/env/bin/python" --target "$D/pkg4" "$D"/dist4/*.whl
sudo -n unshare --net --mount --pid --fork --kill-child --mount-proc /bin/bash "$D/isolated" integration
ruff check --no-cache --select F821 salt tests
ruff check --no-cache tests docs
git diff --check b32011b6f6
```

The wrapper runs `python -u /work/integration.py` in the isolated root.
The first new network assertion failed on the minimal image. Adding the
psutil fallback fixed it without changing the assertion. A later run selected
an older wheel and failed the new multi-master rejection check. Selecting
the current build and verifying package contents resolved the mismatch.
The local harness still emits the client configuration fallback deprecation
and shutdown warnings for unclosed event and master objects.

Baseline, reduced source and final installed-wheel integration runs exited 0.
The [hosted runtime check](https://github.com/Migijin/salt_zero/actions/runs/49921116403)
also passed. Hosted commands were `docker build -f tests/Dockerfile -t reduced-salt .`
and `docker run --rm --network none --init reduced-salt`, including pip check
during the build. The two Ruff checks and diff whitespace check passed.
No OS matrix or production highstate was run.

A separate local probe called `salt.loader.grains(opts, force_refresh=True)`
six times on a synthetic minion and counted subprocess.Popen audit events by
basename. In the same minimal Debian root, the reference produced 73 keys
and launched which twice and dpkg once per warm refresh. The final wheel
produced 35 keys and launched dpkg once. Median of the five warm samples
fell from 191.65 ms to 93.50 ms. First calls took 2,325 ms and 1,713 ms
respectively. Timing depends on load, installation layout and available
binaries. An intermediate probe during integration took 296 ms warm.
This is a diagnostic sample, not a performance guarantee.

The gate covers Debian and synthetic cases. It does not certify Ubuntu,
Raspberry Pi OS, macOS or Windows execution, PAM login, full resource
publication, dynamic formula parity or coexistence on production hosts.
No POP or transport redesign was attempted. Revert the PR to restore the
Phase 1B runtime and previous discovery behavior.

## Phase 1D

### Reconciliation with the Z40 pytest suite

Merge 402a969ab3 incorporates master f4ae930d6b after PR #11. The salt/
tree is identical to 5345b269c2. Comparing with that master isolates the
runtime change from the test migration. Runtime Python fell from 239,440
to 236,691 lines, a net deletion of 2,749. Seven additional pytest cases
add 67 lines, giving a net repository Python reduction of 2,682 lines.
The merged tree has 710 tracked files versus 713 on master. The wheel
still contains 393 salt/ files and 8,105,015 uncompressed bytes.

The [pytest ledger](integration-coverage.md) covers the current commands
and the open Z40 gate. R1 already checked resource loading. D1 carries
forward the remaining structural assertions without restoring the old
runner. The historical measurements below use the earlier master.

The [hosted Debian PR check](https://github.com/Migijin/salt_zero/actions/runs/50202550894)
passed all 59 public cases with `python -m pytest`, including 27 comparisons
against independently initialized pinned Salt. Tornado emitted one event
loop deprecation warning. The five private cases were deselected in CI.
Offline replay with the documented extractor and
`python -m pytest -s -m private --tb=no --no-showlocals -q` passed all five
on each interpreter using controlled external commands and API substitutes.

### Original measurements

Z32 and Z34 compare merged PR #7 (`38ad144dbf`) with runtime `1d8c635f8f`.
The previous tables retain the upstream and earlier phase measurements.

| Measure | Phase 1C | Phase 1D | Net decrease |
|---|---:|---:|---:|
| Tracked files | 699 | 695 | 4 |
| All Python lines | 248530 | 245826 | 2704 |
| Directories under salt including salt | 43 | 39 | 4 |
| Regular packages under salt | 41 | 36 | 5 |
| Runtime Python files | 387 | 383 | 4 |
| Runtime Python lines | 239440 | 236691 | 2749 (1.15%) |
| Uncompressed wheel salt/ files | 397 | 393 | 4 |
| Uncompressed wheel salt/ bytes | 8191489 | 8105015 | 86474 |
| Declared runtime requirements | 30 | 30 | 0 |
| Debian workflows | 1 | 1 | 0 |

Use `python3 docs/measure.py` for repository totals. Count distinct non-dot
ancestors of tracked salt/ files, packages containing __init__.py and
physical lines from Python files using bytes.splitlines(). Sum uncompressed
salt/ member sizes in the wheel. The runtime diff adds 1,343 lines and removes
4,092 including moves. Only the net change counts toward reduction. Integration
coverage adds 45 lines. The pillar engine changes measurement groups from
plugins to engine because it now lives directly under salt/.

### Relocation and simplification

* The initial ACL and pillar moves preserved all 537 and 1,522 lines.
  Subsequent pillar changes share driver choice, remote initialization and
  request construction. Logging absorbed its private impl module. Comparing
  baseline sources with final destinations using SequenceMatcher on lines
  with autojunk disabled found 537, 1,352 and 1,049 matching lines respectively.
  The Debian and Git template directories still ship all nine assets.
* Five forwarding definitions disappeared from constructor and decorator paths
  (`Caller.factory`, `ZeroMQCaller.__init__`, `CkMinions.factory`,
  `salt.cache.factory` and the inner `ensure_unicode_args` wrapper).
  The cache factory name remains an alias. The CLI uses one Caller class.
  Two pool routing wrappers and an unused client constructor were removed.
  Loop selection has one implementation across three channel paths.
* Fourteen named runner sync operations share one dispatch implementation.
  Six obsolete sync functions covered tops, logging extensions and roster.
  No configured master tops provider was found. An optional template reference
  remains outside the repository. Configuring master_tops now fails explicitly.
  Custom logging plugins and private _logging.impl imports are unsupported.
* Configuration retains copy-on-write and the previous pickle argument slot.
  Enabling removed mutation tracing raises an error. Presence persistence
  replaces a generic cache factory and disk dictionary hierarchy. The unused
  context cache decorator and class were removed. No Python extension consumers
  were found for the removed cache and pool helpers.
* See the [runtime audit](runtime-audit.md) for package retention and consumers.
  Further consolidation of resource overlays, synchronous and asynchronous
  clients, transport implementations or loader contracts requires separate
  compatibility work. No provider migration or transport redesign occurred.

### Original verification before Z40

The local test root used Debian 13.8 arm64, a private physical copy of Python
3.13, a new empty dependency directory and a private build cache. The launcher
verified canonical destinations, rejected symlinked install paths and used
copy mode. The initial host launcher path for chroot was corrected before
running the suite. No production service, keys or state roots were used.

From a tracked archive, the disposable harness ran these commands with
absolute paths under its private temporary directory.

```sh
uv build --wheel --python "$PY" --out-dir "$D/dist" "$D/src"
uv pip install --only-binary :all: --python "$PY" --target "$D/root/deps" "$D/dist"/*.whl
diff -qr --exclude=__pycache__ "$D/src/salt" "$D/root/deps/salt"
sudo -n unshare --net --mount --pid --fork --kill-child --mount-proc /bin/bash "$D/isolated"
```

The last command mounted private proc, dev and tmp, enabled loopback and ran
`/python/bin/python3.13 -u /work/integration.py` as uid 65534 inside chroot
with PYTHONPATH=/deps. The wheel passed ZIP integrity and tree comparison.
Installed imports, ACL and pillar class pickle identity, log record pickle,
nested configuration isolation, old and current presence formats and expiry,
external pillar and resource plugin loading all have synthetic coverage.
`ruff check --no-cache --select F821 salt tests`,
`ruff check --no-cache tests docs salt/utils/cache.py` and
`git diff --check master` passed.

The isolated suite exited 0 at both 2ac498671e and 1d8c635f8f, with no skips.
The [hosted Debian run](https://github.com/Migijin/salt_zero/actions/runs/50137505162)
passed at 1d8c635f8f. Checks cover real master and minion authentication,
pending key exclusion, remote execution, scheduling, mine, resource registration
and targeting, pillar isolation, dry run, requisites, highstate, idempotence
and failure propagation. Client configuration deprecation and event cleanup
warnings remain under review. No live PAM, macOS, Windows or whole-lab
certification is implied.
