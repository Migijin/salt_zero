# Z01 capability manifest

Static lower bound. Read files under the three supplied roots, following directory
links once per real directory and file links on read. Excluded VCS internals,
bytecode, virtual environments and PKI. Read 108 state-tree files, 37 pillar-tree
files and 1,048 checkout files including non-template assets. Checked readable
master, minion and fragment configuration separately. No rendering, importing
extensions, executing setup scripts or resolving live targets. Python AST imports
and subscripts, literal calls, top and requisite patterns and metadata distinguish
the following evidence. Templates may generate more calls.

## Core

* Single master, persistent minion, signed key exchange, publisher ACLs, PAM
  external auth, local job cache, event bus, remote execution and state compiler.
  Configured mine.update schedule needs mine, network.fqdns and scheduler support.
  No active beacon, reactor, engine or custom returner identified in readable
  configuration. No demonstrated active orchestration runner. Keep state runner
  and saltutil.cmd for orchestration and extension dispatch.
* Local roots, base, salt://, cp.hash_file, includes, Jinja imports and macros,
  jinja|yaml, pillar.get, indexed pillar, grains.get/item/filter_by, slsutil.merge,
  renderer and serialize. Glob, compound and grain matching include G@ and P@.
  Grain keys include id, master, init, kernel, os, os_family, osarch, oscodename,
  cpuarch, virtual, pythonexecutable, ipv4, domain, osmajorrelease, osrelease_info,
  lvm and virtual_subtype. Platform branches include Debian, Ubuntu, Raspbian
  and Windows. No private grain values recorded.
* require, require_in, watch, watch_in, onchanges, onchanges_in, order, onlyif,
  unless, creates, use and module.run/wait. Failure must block dependents.

## Compatibility

* State tree calls archive.extracted, cmd.run, file.absent/directory/exists/managed/
  replace/serialize/symlink, group.present, user.present, mount.fstab_present/
  mounted, pkg.installed/latest/uptodate, pkgrepo.managed, service.dead/running,
  chocolatey.installed/uninstalled, test.fail_without_changes/nop, hassio.present,
  hermes.present and uv_tool_pkg.install.
* pkg.installed → virtual pkg → aptpkg on Debian → pkg_resource.parse_targets,
  lowpkg via dpkg_lowpkg, cmdmod as cmd, file, salt.utils.pkg.deb and apt/dpkg
  programs. pkgrepo uses aptpkg helpers directly. systemd_service and Debian
  fallback providers implement service. useradd/groupadd and linux_shadow
  provide accounts. Windows routes through win_pkg, win_file, win_service,
  win_useradd, registry helpers and Chocolatey. Retain chocolatey.list and
  chocolatey.chocolatey_version. Linux Homebrew explicitly loads mac_brew_pkg.
* Additional checkout candidates include file.append/blockreplace/line/prepend/
  recurse/rename, git.latest/config_set/checkout/current_branch, cron.present/absent,
  debconf.set, grains.present, host.present/absent, ini.options_present,
  kmod.present, locale.present/system, lvm.lv_present/pv_present/vg_present,
  mount.swap/unmounted/rm_fstab, network.managed/routes/system, pip.installed,
  pkg.purged/removed/refresh_db/mod_repo, pkgrepo.absent, ssh_auth.present/absent,
  sysctl.present, sysfs.write, timezone.system, partition.mklabel/mkpart/probe,
  xfs.mkfs, user.absent/chshell, reg.present, system.reboot/set_computer_name,
  dsc and wua. These include conditional branches in reusable formulas.
* Injected calls include cmd.retcode/run/run_all/shell/powershell, config.get,
  defaults.merge, dig.A/AAAA, environ.get/setenv, file.contains_regex/
  directory_exists/dirname/file_exists/get_user/gid_to_group, hashutil.base64_b64encode,
  hosts.list_hosts, log.debug/error/warning, mine.get, pkg.version,
  saltutil.refresh_grains, service.available/status/restart/systemctl_reload,
  sys.list_functions, user.info/primary_group. Preserve virtual names, aliases
  and injected __salt__, __utils__, __opts__, __context__ and __resource__.
* External code includes APK, Chocolatey, container, Homebrew, npm, Steam and uv
  tool package adapters, WSL, Linux host and netlink helpers, MooseFS, OVS,
  network checks and Tailscale. Calls include docker_container_pkg.filter_names/
  list_actionable, uv_tool_pkg.version, linux_netlink.ls, ovs_config.list/remove/set,
  tailscale.dns_diff/enroll/policy_reconcile/serve_diff/status. No live tests.
  Direct imports include salt.defaults.exitcodes, exceptions, loader.raw_mod,
  loader.states, state.HighState and utils.path/platform/resources/versions/yaml.
  One pyproject declares salt.loader and no project dependencies. Also found
  setup.py and requirements.txt. Imports include requests, Jinja2, YAML and
  evaluation code referencing gepa. Documentation tooling includes Sphinx.

## Remove

REST by maintainer decision, cloud deployment, unrelated OS providers,
database integrations, proxy examples and upstream publishing and test machinery.

## Unresolved

Verify generated Jinja dispatch, legacy aliases, Python-rendered SLS, conditional
checkout includes and module.run targets against sanitized fixtures. Confirm
sources for hassio, hermes, alternatives states, Open vSwitch and
pdbedit before certification. Stock availability varies even at the reference
revision. Three checkout Python files outside the usual provider directories have
Python 2 print syntax. One computed template subscript needs runtime evidence.
The configuration walk encountered two permission errors. The 13 readable
configuration files establish positive requirements only. No directories
were probed with elevated privileges for discovery. Confirm actual
Windows update and winrepo paths offline. No endpoint census was attempted.

## Phase 1B findings and compatibility limits

* Compound T@ is an observed top-file requirement. Resource extensions consume
  injected __resource__ and salt.utils.resources. Preserve registration, type
  and ID lookup, managing-minion expansion and resource grains. C@ strings
  in checkout material do not establish an active cluster. The compound
  parser recognizes unsupported engines and fails the match. Never replace
  an unknown negated term with a wildcard.
* Scheduled mine.update needs the scheduler, the network.fqdns provider and
  the master mine cache. Synthetic jobs exercise file.touch and grains.get,
  with a second accepted minion reading the published result. The integration
  suite checks an included base top, extension virtual and function aliases,
  and compound targeting against synthetic inventory.
* Checkout references include winrepo.update_git_repos with GitPython,
  Chocolatey bootstrap and upgrade, network.interfaces/ip_addrs/routes,
  status.uptime and test.succeed_without_changes. WinRepo checkout support
  is independent of GitFS. win_pkg reads installed software through its own
  registry routine. The unused WinSoftware inventory class has no import
  or literal dispatch edge. Keep Windows provider and registry APIs.
* Keep status.master for connection monitoring and status.pid for service
  checks. Keep file.not_cached for archive cleanup. Keep direct_call and
  sudo for executor selection. Keep PAM and local token storage. A token
  round trip exercises the cache and expiry logic, without PAM credentials.
* Static scans found no use of standalone file.patch, hardlink, mknod,
  tidied, pruned or retention_schedule. This does not exclude constructed
  names. The production trees were never rendered. Verify computed calls,
  platform selection and optional includes before migration.

[Runtime audit](runtime-audit.md) records direct consumers, loader names and
the disposition of the Phase 1 Python files.

## Phase 1C platform boundary

Daemon startup accepts Linux IDs debian, ubuntu and raspbian from os-release.
Raspberry Pi OS reporting debian retains Debian identity. Only minions also
accept Darwin and Windows. The native check does not constrain external
resource types. See the [grain allowlist](grains.md) for producer and consumer
edges. Windows, Chocolatey, WinRepo, macOS and Homebrew paths remain in scope.
Debian exercises aptpkg. Other native environments have no execution evidence
in this pass. There is no equivalent macOS provider for every Linux state.

Retained disk.blkid feeds mount resolution and disk.fstype is referenced by
checkout code. Alternatives uses update-alternatives for install, remove and
auto, plus show_current. Computer name and description operations remain.
Systemd, Debian service and Ubuntu fallback dispatch remain. Extension sync
accepts base and single-element base collections, defaults to base and rejects
other environments before cache changes. Enabled reactor, engine, beacon,
Thorium root and multi-master options are configuration errors.

## Z40 reachability review

The [integration contract](integration-coverage.md) distinguishes top assignments,
reachable source, controlled replay and observed execution. No production rendering
or endpoint queries inform these counts.

* The read-only walk followed resolved directories once per tree. It counted
  88 UTF-8 files and 22 binary assets in the state tree, 38 pillar files and
  1,045 UTF-8 files plus one binary in the checkout tree. Exclusions include
  VCS directories, key material, environment directories and caches. Thirteen
  configuration inputs were readable. Two paths were inaccessible. The
  configured base has 14 file roots and one pillar root.
* Safe YAML parsing of the two static tops found 14 state target groups with
  27 distinct direct assignments and 12 pillar groups with 29. Literal SLS
  include traversal in root order reached 45 distinct state files, including
  18 checkout files. It found 26 literal include edges. The 45 files contain
  133 Jinja conditionals, 16 loops, 12 from-imports and 113 calls. The scan
  resolved 28 pillar assignments with five conditionals and seven calls.
  One pillar assignment still needs private resolution. A reachable file
  can contain dormant branches. Counts are source observations.
* Across reusable checkout templates the parser found 846 conditionals,
  193 loops, 189 from-imports, 15 template includes and 864 calls. Thirteen
  templates failed vanilla Jinja parsing. Three checkout Python files
  failed Python 3 parsing. The wider state tree has 60 conditionals, 14
  loops and 103 calls. These populations overlap the assignment graph.
* The computed `salt[...query_method]` resolves via the checkout map to
  C → config.get, G → grains.get and I → pillar.get. The unqualified YAML
  branch is separate. The dynamic fixture uses all three lookups.
  Literal indexed calls in the assigned closure include cmd.retcode,
  file.file_exists, file.gid_to_group, pillar.get, service.available,
  sys.list_functions, test.exception and user.info. Direct module.run
  usage includes uv_tool_pkg.install. Checkout targets such as
  pkg.refresh_db, pkg.mod_repo, service.restart, winrepo.update_git_repos,
  file.rename, git.checkout and user.chshell require branch evidence.
* State top selectors include G@, P@ and T@, three compound and three grain
  match clauses. Pillar top includes two grain and one compound match clause.
  Resource host and policy overlays dispatch different Tailscale state
  implementations. Discovery and enrollment must remain isolated per owner.
  Keep the [grain allowlist](grains.md). No private identifiers or values
  are needed to describe these dependencies.

### Argument evidence

Each row aggregates literal two-space state declarations in the 45-file
closure. Each dot separates distinct combinations of recognized argument
names. A dash means no recognized key in the immediate argument lines.
The 102 projections across 32 functions omit values, template-generated
keys, differently indented blocks and private arguments. This is a lower
bound, separate from the wider compatibility list above. In particular,
macpackage.installed and test.show_notification need branch and provider
verification. No site-specific names or contents are retained.

| State | Observed argument projections |
|---|---|
| chocolatey.installed | — |
| chocolatey.uninstalled | — |
| cmd.run | name, onchanges · name, onchanges, order · name, onchanges, require · name, onchanges, require, runas, shell · name, onchanges, require_in · name, onchanges, runas, shell · name, onlyif, require · name, require, runas, unless · name, require, unless · name, unless |
| file.absent | force, name · name · name, require, watch_in · name, watch_in |
| file.directory | — · group, makedirs, mode, name, user · group, makedirs, name, onlyif, recurse, require, require_in, user · group, mode, name, user · group, mode, unless, user · group, name, require, user · group, name, user · group, names, recurse, require, user · group, names, recurse, user · makedirs, mode · makedirs, require_in |
| file.exists | name |
| file.managed | — · contents, group, makedirs, mode, name, require, user · contents, group, makedirs, mode, name, user · contents, group, makedirs, mode, user · contents, group, mode, name, require, user · contents, group, mode, name, user · contents, name, order · context, group, mode, name, onlyif, source, template, user · context, group, mode, name, source, template, user · context, group, mode, order, require, source, template, user, watch_in · defaults, group, makedirs, mode, require, source, template, user · group, makedirs, mode, name, source, user · group, mode, name, replace, user · group, mode, name, require, source, user · group, mode, name, require_in, source, unless, user · group, mode, name, source, template, user · group, mode, name, source, template, user, watch_in · group, mode, order, require, source, user · name, onlyif, require_in, source, watch_in · name, require_in, source · name, source |
| file.recurse | context, name, source, template · name, source · name, source, template |
| file.replace | name, pattern, repl · name, pattern, repl, require |
| file.symlink | force, require, require_in |
| git.config_set | name, onlyif, require, require_in, user |
| git.latest | name, onlyif, require, require_in, user · name, require, require_in |
| group.present | name |
| macpackage.installed | force, name, onchanges_in, require_in, unless |
| module.run | name · name, onlyif, shell |
| moosefs.client_usable | name |
| mount.fstab_present | mount, name, require |
| mount.mounted | fstype, name, opts, persist, require |
| pkg.installed | name · name, require_in, version · name, require_in, version, watch_in · name, require_in, watch_in · name, version · pkgs · pkgs, require_in · require · require_in |
| pkg.latest | name · name, require · pkgs |
| pkg.uptodate | refresh · refresh, require, user · refresh, user |
| pkgrepo.managed | file, name, refresh, require |
| service.dead | enable · enable, name, require |
| service.running | enable · enable, name · enable, name, require · enable, name, require, watch · enable, watch |
| tailscale.dns_managed | — |
| tailscale.enrolled | require |
| tailscale.policy_managed | — |
| tailscale.serve_managed | require |
| test.fail_without_changes | name |
| test.nop | — · name · name, require · name, require, require_in |
| test.show_notification | — · name |
| user.present | name, require · name, require, shell · shell |

### Z40 follow-up evidence after PR #8

A read-only rescan of SLS, Jinja, Python and packaging sources confirmed
the host and policy split and a module-style salt.loader entry point. X2
uses installed-layout metadata. L3 now discovers both reviewed providers
through one synthetic package with a resource override. Neither imports
private checkout initialization code.

Of the 29 distinct direct pillar assignments, 24 resolve to literal YAML
mappings and four have templates using grains. Two of the four contain
conditionals. The unmatched assignment has no direct SLS or init file
and no case-insensitive stem match in the pillar tree. Literal mappings
contain lists up to eight levels below the root. P2 uses synthetic nested
mappings, sequences and integers. No private key or value is copied.
Static file presence cannot establish target activation.

An independent traversal of direct assignments and simple literal include
lists across the 14 configured roots reached a 40-file subset of the
earlier closure. One file in this subset references test.show_notification,
one references macpackage.installed and three use file.recurse. These counts
are lower bounds. They do not supersede the 45-file reachability review.

The state tree contains file.file_exists, sys.list_functions, cmd.retcode,
user.info, pillar.get, P@ and watch_in. Checkout sources add file.gid_to_group,
file.recurse, query_method and onchanges_in. Eight checkout SLS files
reference test.show_notification with text. H3 exercises the function on
both sides of a generated include branch. The reduced tree had removed
this state. Native macpackage.installed remains missing in the candidate.
See the [ledger](integration-coverage.md) for the cases and open limits.

A5 verifies the observed external authentication boundary with a temporary
credential and a target-restricted group ACL. H4 covers the indexed
test.exception call during rendering and a corrected pillar override.
F4 combines group.present, user.present with shell, file.directory with
names and inherited attributes, require and watch. This establishes
convergence for existing accounts only. Account creation and privileged
ownership changes still require separate evidence.

## Final Z40 source review after PR #12

The 14 configured base roots resolved all 27 distinct direct state
assignments. This pass followed comment-separated includes, Jinja control
lines and relative SLS names, using the parent package for ordinary files
and the package itself for init.sls. Both arms of conditions contribute to
the source inventory. All 31 literal include edges resolved, including two
relative references. The resulting 49-file closure has 18 template import
or include expressions. Nine use literal paths and nine derive paths from
tplroot. All 18 have a source in the configured roots. No Python renderer
header or computed SLS include list item appeared in that closure. This
resolves source locations only. Template code, macro output and custom
grain conditions can still change which declarations execute.

The 49 files have 198 two-space state declarations across the same 32
functions in the argument table. Within the 27 direct files, 58 declarations
of 13 distinct functions occur outside lexical Jinja if, for and macro
blocks. This narrower group is a separate denominator for the
[coverage ledger](integration-coverage.md#requirement-level-evidence).
Neither denominator counts observed production executions. The earlier
102 argument projections remain a lower bound.

The single configured pillar root resolves 28 of 29 direct assignments.
The unmatched literal target refers to an absent same-name SLS. Neither
the flat nor init form exists, neither has a commit in the available
pillar history, and there is no alternate configured pillar root or
external pillar declaration in the readable inputs. A subsequent owner confirmation and
consumer review distinguish the active resource from the obsolete rule. The two unreadable directories
do not match a configured include, default fragment directory or root.
One is referenced for key material. No elevated access, key inspection or
rendering was used to classify them.

The direct Salt package formula is reachable. Its macpackage.installed
declaration requires the macOS branch, package installation enabled and
a package source. The formula merges pillar into its defaults. A literal
override before any template condition in an all-target pillar assignment
disables installation. No other assignment sets that flag. This provider
is inactive under those inputs. Recheck the decision if the map, target
selection or overrides change. Neither native macOS nor Windows behavior
was executed.

The actual resource extension imports pillar_resources_tree. The installed
Salt implementation exposes it, while the pinned source dropped it. The
candidate restores the configurable lookup for legacy extensions without
using pillar as global inventory. The online registration mechanism still
calls discover on the enabled types.

## OpenWrt resource follow-up after PR #15

The [dedicated mapping review](pre-migration-gates.md#dedicated-pillar-rule-and-active-resource)
confirmed an active external router. The installed extension reads the
managing target's host inventory, supplies resource identity and OS grains,
and offers a resource-specific pkg provider. The direct OS grain rule
uses pkg.uptodate, which calls pkg.list_upgrades and conditionally pkg.upgrade.
The provider's virtual check calls openwrt.run to locate APK remotely.
That execution function is a required indirect dependency. Preserve these
calls and manager-scoped pillar access. Remote APK availability and optional
checkout command activation were not tested. Never load this provider against
a live target for discovery.
