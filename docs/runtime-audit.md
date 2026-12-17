# Runtime audit through Phase 1D

Paths are relative to salt/. Counts are physical source lines. Consumer examples
come from AST imports and literal injected calls normalized to public Salt
paths at the Phase 1B audit. These are historical examples. Removed files
show former consumers. Imports may be conditional. Loader categories and
aliases indicate possible dispatch. See capabilities.md for observed functions.
Core interfaces support the listed callers or loader paths. Compat candidates
can leave with their providers. Unreferenced shared helpers were checked separately.
Debian network templates and Git SSH wrappers are data.

Phase 1D updated physical counts for current files. Historical rows retain
their earlier size. See [grain consumers](grains.md) for the current platform
edges. In particular, cmdmod still imports extra.shell, core uses cmdmod and
resolver parsing, and config reads psutil independently. Disk discovery,
SMBIOS, win_osinfo and generic linux_service left the call graph. The Debian
network provider replaces the non-Debian fallback. The registry, resource
cache and managing-minion interfaces remain required even when resource
operating systems differ from the native host. Git configuration parsing
serves WinRepo. Shared POSIX file, process, interface and account primitives
remain necessary across the supported hosts.

## Structural review for Z32

* ACL and pillar now use ordinary modules. Neither had children, relative imports,
  package resources or a package path consumer. Class module names survive
  serialization. The loader discovers external pillar plugins from extension
  directories independently. Logging keeps handlers and mixins as siblings.
* Authentication, cache, executors, fileserver, matchers, output, renderers,
  resources, returners, runners, serializers and wheel retain loader namespaces.
  Modules, states, grains and utilities use package paths for compatibility
  overlays. The ext and compat parents support regular package discovery.
  The provider pkg package preserves direct imports of pkg.deb.
* CLI, client, channel, config, defaults, loader and transport have distinct
  submodules. Channel factories still bind authentication and loop lifetime.
  Transport base classes have both TCP and ZeroMQ consumers. Keep daemons.masterapi,
  platform.win, utils.decorators and utils.validate for their imported children.
  Template trees are data. No executable package marker is needed.
* The only disk dictionary consumer stored master presence. Two functions now
  preserve atomic writes, the hour expiry and both historical file layouts.
  Connection and regex caches have independent lifetimes. Pool routing keeps
  its own option validation because its default ignores pillar transport.
* Remaining loader entry functions expose public Salt names. Further merging
  would change discovery, import paths or process and event loop ownership.

| File | Lines | Decision and role | Consumer examples or entry |
|---|---:|---|---|
| __init__.py | 220 | Core · engine | _compat, _logging, _logging.handlers +315 |
| _compat.py | 15 | Core · engine | ext.win_inet_pton, matchers.ipcidr_match, minion +9 |
| _logging/__init__.py | 1051 | Core · logging | _logging.mixins, cli.caller, client.mixins +8 |
| _logging/handlers.py | 169 | Core · logging | _logging |
| _logging/impl.py | 1162 | Moved · Phase 1D | _logging/__init__.py |
| _logging/mixins.py | 165 | Core · logging | _logging.handlers, _logging |
| _process_role.py | 43 | Core · engine | scripts, transport.zeromq |
| acl/__init__.py | 537 | Moved · Phase 1D | acl.py |
| acl.py | 537 | Core · publisher authorization | daemons.masterapi, master |
| auth/__init__.py | 738 | Core · external authentication | cli.salt, daemons.masterapi, key +3 |
| auth/pam.py | 422 | Core · external authentication | loader pam |
| beacons/__init__.py | 581 | Removed · engine | minion |
| cache/__init__.py | 355 | Core · local data and keys | auth, channel.server, client +12 |
| cache/localfs.py | 212 | Core · local data and keys | utils.resource_registry |
| cache/localfs_key.py | 639 | Core · local data and keys | loader localfs_key |
| cache/mmap_cache.py | 380 | Removed · local data and keys | loader mmap_cache |
| cache/mmap_key.py | 437 | Removed · local data and keys | loader mmap_key |
| channel/__init__.py | 0 | Core · authenticated RPC | package |
| channel/client.py | 790 | Core · authenticated RPC | auth, cli.caller, client +15 |
| channel/server.py | 1707 | Core · authenticated RPC | master |
| cli/__init__.py | 3 | Core · service and admin commands | package |
| cli/batch.py | 720 | Core · service and admin commands | cli.batch_async, cli.salt, client |
| cli/batch_async.py | 604 | Core · service and admin commands | master |
| cli/call.py | 128 | Core · service and admin commands | scripts |
| cli/caller.py | 551 | Core · service and admin commands | cli.call |
| cli/cp.py | 272 | Core · service and admin commands | scripts |
| cli/daemons.py | 439 | Core · service and admin commands | minion, scripts |
| cli/key.py | 30 | Core · service and admin commands | scripts |
| cli/run.py | 69 | Core · service and admin commands | scripts |
| cli/salt.py | 655 | Core · service and admin commands | scripts |
| client/__init__.py | 2682 | Core · remote jobs | cli.batch, cli.batch_async, cli.cp +13 |
| client/mixins.py | 701 | Core · remote jobs | runner, wheel |
| cluster/__init__.py | 1 | Removed · engine | master |
| cluster/healthchecks.py | 179 | Moved · engine | master |
| config/__init__.py | 3002 | Core · config validation | cache, cli.call, client +24 |
| config/schemas/__init__.py | 8 | Removed · config validation | package |
| config/schemas/common.py | 58 | Removed · config validation | config.schemas.minion |
| config/schemas/esxcluster.py | 226 | Removed · config validation | loader esxcluster |
| config/schemas/esxdatacenter.py | 32 | Removed · config validation | loader esxdatacenter |
| config/schemas/esxi.py | 210 | Removed · config validation | loader esxi |
| config/schemas/esxvm.py | 521 | Removed · config validation | loader esxvm |
| config/schemas/minion.py | 26 | Removed · config validation | config.schemas.ssh |
| config/schemas/ssh.py | 110 | Removed · config validation | loader ssh |
| config/schemas/vcenter.py | 52 | Removed · config validation | loader vcenter |
| config/worker_pools.py | 264 | Core · config validation | channel.server, config, master |
| crypt.py | 2507 | Core · engine | channel.client, channel.server, config +11 |
| daemons/__init__.py | 1 | Core · masterapi package marker | package |
| daemons/masterapi.py | 1706 | Core · master request API | channel.server, master, runners.mine |
| defaults/__init__.py | 62 | Core · protocol constants | daemons.masterapi, master, matchers.grain_match +14 |
| defaults/events.py | 12 | Core · protocol constants | loader, loader.lazy, minion +1 |
| defaults/exitcodes.py | 46 | Core · protocol constants | _logging, cli.call, cli.caller +18 |
| engines/__init__.py | 220 | Removed · engine | master, minion |
| exceptions.py | 640 | Core · engine | _logging, auth, cache +158 |
| executors/__init__.py | 3 | Core · job execution | package |
| executors/direct_call.py | 10 | Core · job execution | loader direct_call |
| executors/splay.py | 82 | Removed · job execution | loader splay |
| executors/sudo.py | 81 | Core · job execution | loader sudo |
| ext/__init__.py | 6 | Core · vendored compatibility | utils.validate.net |
| ext/backports_abc.py | 216 | Removed · vendored compatibility | loader backports_abc |
| ext/compat/__init__.py | 1 | Compat · engine | _compat, _logging, _logging.handlers +315 |
| ext/compat/grains/__init__.py | 0 | Compat · platform discovery | package |
| ext/compat/grains/core.py | 1016 | Compat · platform discovery | loader grains, see grains.md |
| ext/compat/grains/disks.py | 187 | Removed · platform discovery | loader disks |
| ext/compat/grains/extra.py | 48 | Compat · platform discovery | modules.cmdmod |
| ext/compat/grains/lvm.py | 60 | Compat · platform discovery | loader lvm |
| ext/compat/grains/pending_reboot.py | 27 | Removed · platform discovery | loader pending_reboot |
| ext/compat/modules/__init__.py | 0 | Compat · execution interface | utils.files |
| ext/compat/modules/alternatives.py | 106 | Compat · execution interface | loader alternatives |
| ext/compat/modules/aptpkg.py | 3432 | Compat · execution interface | modules.debian_ip, modules.dpkg_lowpkg, modules.pkg_resource +2 |
| ext/compat/modules/archive.py | 1387 | Compat · execution interface | modules.chocolatey, states.archive |
| ext/compat/modules/chocolatey.py | 1386 | Compat · execution interface | states.chocolatey |
| ext/compat/modules/cmdmod.py | 5200 | Compat · execution interface | executors.sudo, grains.core, grains.disks +59 |
| ext/compat/modules/cron.py | 853 | Compat · execution interface | states.cron |
| ext/compat/modules/debconfmod.py | 197 | Compat · execution interface | modules.aptpkg, states.debconfmod |
| ext/compat/modules/debian_ip.py | 2089 | Compat · execution interface | states.network |
| ext/compat/modules/debian_service.py | 302 | Compat · execution interface | modules.debian_ip, modules.minion, modules.saltutil +4 |
| ext/compat/modules/dig.py | 358 | Compat · execution interface | loader dig |
| ext/compat/modules/disk.py | 106 | Compat · execution interface | modules.mount, states.mount |
| ext/compat/modules/dpkg_lowpkg.py | 442 | Compat · execution interface | modules.aptpkg, states.pkg |
| ext/compat/modules/environ.py | 299 | Compat · execution interface | minion, modules.chocolatey, modules.gpg |
| ext/compat/modules/file.py | 8441 | Compat · execution interface | grains.core, modules.chocolatey, modules.cmdmod +23 |
| ext/compat/modules/git.py | 3982 | Compat · execution interface | states.git |
| ext/compat/modules/gpg.py | 1834 | Compat · execution interface | loader gpg |
| ext/compat/modules/groupadd.py | 404 | Compat · execution interface | states.group, states.user |
| ext/compat/modules/hosts.py | 378 | Compat · execution interface | states.host |
| ext/compat/modules/http.py | 187 | Compat · execution interface | loader http |
| ext/compat/modules/ini_manage.py | 739 | Compat · execution interface | states.ini_manage |
| ext/compat/modules/kmod.py | 301 | Compat · execution interface | modules.debian_ip, states.kmod |
| ext/compat/modules/linux_acl.py | 273 | Compat · execution interface | loader acl |
| ext/compat/modules/linux_ip.py | 202 | Removed · execution interface | states.network |
| ext/compat/modules/linux_lvm.py | 729 | Compat · execution interface | states.lvm |
| ext/compat/modules/linux_service.py | 213 | Removed · execution interface | loader linux_service |
| ext/compat/modules/linux_shadow.py | 553 | Compat · execution interface | states.user |
| ext/compat/modules/linux_sysctl.py | 256 | Compat · execution interface | states.sysctl |
| ext/compat/modules/localemod.py | 356 | Compat · execution interface | states.locale |
| ext/compat/modules/mac_brew_pkg.py | 1099 | Compat · execution interface | modules.debian_ip, modules.dpkg_lowpkg, modules.pkg_resource +3 |
| ext/compat/modules/mod_random.py | 307 | Compat · execution interface | loader random |
| ext/compat/modules/mount.py | 1130 | Compat · execution interface | modules.cmdmod, modules.disk, states.mount |
| ext/compat/modules/network.py | 1075 | Compat · execution interface | grains.core, modules.debian_ip, modules.system +1 |
| ext/compat/modules/parted_partition.py | 828 | Compat · execution interface | loader partition |
| ext/compat/modules/pip.py | 1898 | Compat · execution interface | states.pip_state |
| ext/compat/modules/pkg_resource.py | 426 | Compat · execution interface | modules.aptpkg, modules.mac_brew_pkg, modules.win_pkg +1 |
| ext/compat/modules/ps.py | 774 | Compat · execution interface | modules.minion |
| ext/compat/modules/python.py | 411 | Compat · execution interface | loader python |
| ext/compat/modules/reg.py | 610 | Compat · execution interface | loader reg |
| ext/compat/modules/selinux.py | 233 | Compat · execution interface | modules.file, utils.files |
| ext/compat/modules/smbios.py | 339 | Removed · execution interface | grains.core |
| ext/compat/modules/ssh.py | 1419 | Compat · execution interface | states.ssh_auth |
| ext/compat/modules/status.py | 172 | Compat · execution interface | modules.debian_service, modules.linux_service, modules.upstart_service +1 |
| ext/compat/modules/sysfs.py | 256 | Compat · execution interface | states.sysfs |
| ext/compat/modules/system.py | 258 | Compat · execution interface | modules.win_pkg, states.win_system |
| ext/compat/modules/systemd_service.py | 1523 | Compat · execution interface | modules.debian_ip, modules.minion, modules.saltutil +4 |
| ext/compat/modules/temp.py | 44 | Compat · execution interface | modules.gpg |
| ext/compat/modules/timezone.py | 315 | Compat · execution interface | states.timezone |
| ext/compat/modules/upstart_service.py | 609 | Compat · execution interface | modules.debian_ip, modules.minion, modules.saltutil +4 |
| ext/compat/modules/useradd.py | 854 | Compat · execution interface | modules.archive, modules.cmdmod, modules.gpg +6 |
| ext/compat/modules/win_dism.py | 890 | Compat · execution interface | states.win_dism |
| ext/compat/modules/win_dsc.py | 885 | Compat · execution interface | loader dsc |
| ext/compat/modules/win_dsc_resource.py | 306 | Compat · execution interface | states.win_dsc_resource |
| ext/compat/modules/win_file.py | 2156 | Compat · execution interface | modules.chocolatey, modules.cmdmod, modules.cron +21 |
| ext/compat/modules/win_groupadd.py | 461 | Compat · execution interface | modules.groupadd, states.group, states.user |
| ext/compat/modules/win_network.py | 798 | Compat · execution interface | grains.core, modules.debian_ip, modules.network +1 |
| ext/compat/modules/win_path.py | 370 | Compat · execution interface | modules.chocolatey |
| ext/compat/modules/win_pkg.py | 2859 | Compat · execution interface | modules.debian_ip, modules.dpkg_lowpkg, modules.pkg_resource +2 |
| ext/compat/modules/win_service.py | 1210 | Compat · execution interface | modules.debian_ip, modules.minion, modules.saltutil +4 |
| ext/compat/modules/win_shadow.py | 292 | Compat · execution interface | states.user |
| ext/compat/modules/win_status.py | 605 | Compat · execution interface | modules.debian_service, modules.linux_service, modules.upstart_service |
| ext/compat/modules/win_system.py | 1555 | Compat · execution interface | modules.win_pkg, states.win_system |
| ext/compat/modules/win_task.py | 2691 | Compat · execution interface | modules.minion, modules.win_pkg, modules.win_service |
| ext/compat/modules/win_timezone.py | 407 | Compat · execution interface | states.timezone |
| ext/compat/modules/win_useradd.py | 1189 | Compat · execution interface | modules.archive, modules.cmdmod, modules.gpg +6 |
| ext/compat/modules/win_wua.py | 1868 | Compat · execution interface | loader win_wua |
| ext/compat/modules/winrepo.py | 207 | Compat · execution interface | loader winrepo |
| ext/compat/modules/xfs.py | 576 | Compat · execution interface | loader xfs |
| ext/compat/states/__init__.py | 0 | Compat · state adapters | package |
| ext/compat/states/archive.py | 1897 | Compat · state adapters | loader archive |
| ext/compat/states/chocolatey.py | 697 | Compat · state adapters | loader chocolatey |
| ext/compat/states/cmd.py | 1372 | Compat · state adapters | loader cmd |
| ext/compat/states/cron.py | 759 | Compat · state adapters | loader cron |
| ext/compat/states/debconfmod.py | 220 | Compat · state adapters | loader debconf |
| ext/compat/states/file.py | 8447 | Compat · state adapters | states.archive |
| ext/compat/states/git.py | 2174 | Compat · state adapters | loader git |
| ext/compat/states/grains.py | 508 | Compat · state adapters | loader grains |
| ext/compat/states/group.py | 357 | Compat · state adapters | loader group |
| ext/compat/states/host.py | 281 | Compat · state adapters | loader host |
| ext/compat/states/ini_manage.py | 584 | Compat · state adapters | loader ini |
| ext/compat/states/kmod.py | 267 | Compat · state adapters | loader kmod |
| ext/compat/states/locale.py | 89 | Compat · state adapters | loader locale |
| ext/compat/states/lvm.py | 429 | Compat · state adapters | loader lvm |
| ext/compat/states/mount.py | 1366 | Compat · state adapters | loader mount |
| ext/compat/states/network.py | 741 | Compat · state adapters | loader network |
| ext/compat/states/pip_state.py | 1315 | Compat · state adapters | loader pip |
| ext/compat/states/pkg.py | 3721 | Compat · state adapters | loader pkg |
| ext/compat/states/pkgrepo.py | 610 | Compat · state adapters | loader pkgrepo |
| ext/compat/states/reg.py | 602 | Compat · state adapters | loader reg |
| ext/compat/states/service.py | 1139 | Compat · state adapters | loader service |
| ext/compat/states/ssh_auth.py | 603 | Compat · state adapters | loader ssh_auth |
| ext/compat/states/sysctl.py | 117 | Compat · state adapters | loader sysctl |
| ext/compat/states/sysfs.py | 73 | Compat · state adapters | loader sysfs |
| ext/compat/states/timezone.py | 133 | Compat · state adapters | loader timezone |
| ext/compat/states/user.py | 1272 | Compat · state adapters | loader user |
| ext/compat/states/win_dism.py | 618 | Compat · state adapters | loader dism |
| ext/compat/states/win_dsc_resource.py | 204 | Compat · state adapters | loader dsc_resource |
| ext/compat/states/win_system.py | 493 | Compat · state adapters | loader system |
| ext/compat/states/win_wua.py | 564 | Compat · state adapters | loader wua |
| ext/compat/states/winrepo.py | 94 | Compat · state adapters | loader winrepo |
| ext/compat/utils/__init__.py | 0 | Compat · provider helper | cli.daemons, client, config +6 |
| ext/compat/utils/gitfs.py | 2344 | Compat · provider helper | runners.winrepo |
| ext/compat/utils/mount.py | 55 | Compat · provider helper | modules.mount |
| ext/compat/utils/pkg/__init__.py | 135 | Compat · provider helper | modules.aptpkg, modules.cmdmod, modules.mac_brew_pkg +2 |
| ext/compat/utils/pkg/deb.py | 836 | Compat · provider helper | modules.aptpkg, states.pkgrepo |
| ext/compat/utils/powershell.py | 122 | Compat · provider helper | modules.cmdmod |
| ext/compat/utils/ssh.py | 25 | Compat · provider helper | modules.git, modules.ssh |
| ext/compat/utils/systemd.py | 231 | Compat · provider helper | modules.aptpkg, modules.debian_service, modules.linux_service +6 |
| ext/compat/utils/win_chcp.py | 147 | Compat · provider helper | modules.cmdmod |
| ext/compat/utils/win_dacl.py | 2799 | Compat · provider helper | modules.cmdmod, modules.pip, modules.win_file +4 |
| ext/compat/utils/win_dotnet.py | 152 | Compat · provider helper | modules.chocolatey |
| ext/compat/utils/win_functions.py | 509 | Compat · provider helper | minion, modules.cmdmod, modules.environ +10 |
| ext/compat/utils/win_network.py | 545 | Compat · provider helper | utils.network |
| ext/compat/utils/win_osinfo.py | 108 | Removed · provider helper | grains.core |
| ext/compat/utils/win_pdh.py | 454 | Compat · provider helper | modules.win_status |
| ext/compat/utils/win_pwsh.py | 364 | Compat · provider helper | modules.win_dsc_resource, modules.win_network, modules.win_wua |
| ext/compat/utils/win_reg.py | 1022 | Compat · provider helper | grains.core, modules.cmdmod, modules.environ +11 |
| ext/compat/utils/win_runas.py | 725 | Compat · provider helper | modules.cmdmod, modules.win_shadow, modules.win_useradd |
| ext/compat/utils/win_service.py | 203 | Compat · provider helper | modules.win_service, modules.win_wua |
| ext/compat/utils/win_system.py | 515 | Compat · provider helper | grains.pending_reboot, modules.win_system |
| ext/compat/utils/win_update.py | 1160 | Compat · provider helper | modules.win_wua, states.win_wua, utils.win_system |
| ext/compat/utils/winapi.py | 39 | Compat · provider helper | grains.core, modules.win_groupadd, modules.win_network +8 |
| ext/importlib_metadata/__init__.py | 739 | Removed · vendored compatibility | package |
| ext/importlib_metadata/_compat.py | 108 | Removed · vendored compatibility | loader _compat |
| ext/ipaddress.py | 2350 | Core · vendored compatibility | _compat |
| ext/saslprep.py | 109 | Removed · vendored compatibility | loader saslprep |
| ext/ssl_match_hostname.py | 114 | Core · vendored compatibility | utils.http |
| ext/win_inet_pton.py | 105 | Core · vendored compatibility | utils.validate.net |
| ext/zipp.py | 353 | Removed · vendored compatibility | ext.importlib_metadata |
| features.py | 26 | Core · engine | config |
| fileclient.py | 1555 | Core · engine | modules.cp, modules.defaults, pillar +3 |
| fileserver/__init__.py | 902 | Core · local roots | daemons.masterapi, fileclient, fileserver.roots +4 |
| fileserver/roots.py | 496 | Core · local roots | loader roots |
| grains/__init__.py | 8 | Core · platform discovery | package |
| grains/minion_process.py | 9 | Core · platform discovery | loader minion_process |
| grains/opts.py | 15 | Removed · platform discovery | loader opts |
| grains/package.py | 26 | Removed · platform discovery | loader package |
| grains/truststore.py | 44 | Removed · platform discovery | loader truststore |
| key.py | 1447 | Core · engine | cli.key, daemons.masterapi, master +3 |
| loader/__init__.py | 1478 | Core · extension discovery | _logging, auth, cache +29 |
| loader/context.py | 194 | Core · extension discovery | cli.caller, loader, loader.dunder +8 |
| loader/dunder.py | 14 | Core · extension discovery | modules.cp, utils.templates |
| loader/lazy.py | 1742 | Core · extension discovery | minion |
| log_handlers/__init__.py | 0 | Removed · Phase 1D | package |
| master.py | 3927 | Core · engine | channel.server, cli.daemons, transport.tcp +2 |
| matchers/__init__.py | 0 | Core · target evaluation | package |
| matchers/cache_match.py | 40 | Core · target evaluation | loader cache_match |
| matchers/cluster_match.py | 61 | Removed · target evaluation | loader cluster_match |
| matchers/compound_match.py | 111 | Core · target evaluation | loader compound_match |
| matchers/compound_pillar_exact_match.py | 23 | Core · target evaluation | loader compound_pillar_exact_match |
| matchers/confirm_top.py | 30 | Core · target evaluation | loader confirm_top |
| matchers/data_match.py | 42 | Core · target evaluation | loader data_match |
| matchers/glob_match.py | 22 | Core · target evaluation | loader glob_match |
| matchers/grain_match.py | 25 | Core · target evaluation | loader grain_match |
| matchers/grain_pcre_match.py | 28 | Core · target evaluation | loader grain_pcre_match |
| matchers/ipcidr_match.py | 41 | Core · target evaluation | loader ipcidr_match |
| matchers/list_match.py | 47 | Core · target evaluation | loader list_match |
| matchers/managing_minion_match.py | 41 | Core · target evaluation | loader managing_minion_match |
| matchers/nodegroup_match.py | 27 | Core · target evaluation | loader nodegroup_match |
| matchers/pcre_match.py | 17 | Core · target evaluation | loader pcre_match |
| matchers/pillar_exact_match.py | 36 | Core · target evaluation | loader pillar_exact_match |
| matchers/pillar_match.py | 35 | Core · target evaluation | loader pillar_match |
| matchers/pillar_pcre_match.py | 39 | Core · target evaluation | loader pillar_pcre_match |
| matchers/range_match.py | 31 | Removed · target evaluation | loader range_match |
| matchers/resource_match.py | 119 | Core · target evaluation | loader resource_match |
| metaproxy/__init__.py | 3 | Removed · engine | package |
| minion.py | 5670 | Core · engine | cli.caller, cli.daemons, client +13 |
| modules/__init__.py | 8 | Core · execution interface | utils.files |
| modules/config.py | 533 | Core · execution interface | modules.aptpkg, modules.cmdmod, modules.dpkg_lowpkg +13 |
| modules/cp.py | 1086 | Core · execution interface | modules.aptpkg, modules.archive, modules.chocolatey +18 |
| modules/data.py | 219 | Core · execution interface | modules.mine |
| modules/defaults.py | 240 | Core · execution interface | loader defaults |
| modules/event.py | 236 | Core · execution interface | modules.environ, modules.saltutil, modules.schedule |
| modules/grains.py | 751 | Core · execution interface | modules.state, states.file, states.grains |
| modules/hashutil.py | 294 | Core · execution interface | states.file |
| modules/logmod.py | 79 | Core · execution interface | loader log |
| modules/match.py | 491 | Core · execution interface | modules.mine, utils.templates |
| modules/mine.py | 566 | Core · execution interface | loader mine |
| modules/minion.py | 498 | Core · execution interface | loader minion |
| modules/pillar.py | 882 | Core · execution interface | modules.gpg, states.file |
| modules/publish.py | 343 | Core · execution interface | modules.schedule |
| modules/salt_version.py | 176 | Core · execution interface | loader salt_version |
| modules/saltutil.py | 1834 | Core · execution interface | modules.grains, modules.state, states.network +2 |
| modules/schedule.py | 1575 | Core · execution interface | loader schedule |
| modules/sdb.py | 90 | Removed · execution interface | loader sdb |
| modules/slsutil.py | 605 | Core · execution interface | loader slsutil |
| modules/state.py | 2926 | Core · execution interface | loader state |
| modules/sysmod.py | 821 | Core · execution interface | loader sys |
| modules/test.py | 211 | Core · execution interface | states.group, states.pkgrepo, states.ssh_auth |
| output/__init__.py | 234 | Core · CLI results | cli.batch, cli.caller, cli.cp +11 |
| output/highstate.py | 964 | Core · CLI results | loader highstate |
| output/json_out.py | 91 | Core · CLI results | loader json |
| output/key.py | 105 | Core · CLI results | loader key |
| output/nested.py | 160 | Core · CLI results | exceptions, states.pkg |
| output/no_return.py | 53 | Core · CLI results | loader no_return |
| output/pprint_out.py | 44 | Removed · CLI results | loader pprint |
| output/progress.py | 49 | Core · CLI results | loader progress |
| output/raw.py | 36 | Core · CLI results | loader raw |
| output/table_out.py | 374 | Removed · CLI results | loader table |
| output/txt.py | 39 | Core · CLI results | loader txt |
| output/yaml_out.py | 67 | Core · CLI results | loader yaml |
| payload.py | 357 | Core · engine | cache.localfs, channel.client, channel.server +31 |
| pillar/__init__.py | 1522 | Moved · Phase 1D | pillar.py |
| pillar.py | 1436 | Core · per-minion data | daemons.masterapi, master, minion +5 |
| platform/__init__.py | 0 | Core · platform APIs | package |
| platform/win.py | 1444 | Core · platform APIs | modules.cmdmod, modules.win_file, utils.win_runas |
| proxy/__init__.py | 3 | Removed · engine | package |
| queues/__init__.py | 3 | Removed · engine | package |
| renderers/__init__.py | 3 | Core · template pipeline | package |
| renderers/jinja.py | 82 | Core · template pipeline | loader jinja |
| renderers/json.py | 24 | Core · template pipeline | loader json |
| renderers/py.py | 148 | Core · template pipeline | loader py |
| renderers/yaml.py | 87 | Core · template pipeline | loader yaml |
| resources/__init__.py | 3 | Core · resource plugins | package |
| returners/__init__.py | 214 | Core · local results | runners.jobs |
| returners/local.py | 25 | Core · local results | loader local |
| returners/local_cache.py | 673 | Core · local results | loader local_cache |
| returners/salt_cache.py | 394 | Removed · local results | loader salt_cache |
| runner.py | 722 | Core · engine | cli.run, daemons.masterapi, master +3 |
| runners/__init__.py | 3 | Core · master administration | package |
| runners/cache.py | 310 | Core · master administration | loader cache |
| runners/config.py | 39 | Core · master administration | loader config |
| runners/event.py | 78 | Core · master administration | loader event |
| runners/fileserver.py | 488 | Core · master administration | loader fileserver |
| runners/jobs.py | 637 | Core · master administration | loader jobs |
| runners/match.py | 74 | Core · master administration | loader match |
| runners/mine.py | 67 | Core · master administration | loader mine |
| runners/pillar.py | 184 | Core · master administration | loader pillar |
| runners/salt.py | 167 | Core · master administration | loader salt |
| runners/saltutil.py | 106 | Core · master administration | loader saltutil |
| runners/state.py | 451 | Core · master administration | modules.state |
| runners/winrepo.py | 165 | Core · master administration | modules.winrepo |
| scripts.py | 465 | Core · engine | entry point |
| sdb/__init__.py | 3 | Removed · engine | package |
| sdb/env.py | 85 | Removed · engine | entry point |
| serializers/__init__.py | 25 | Core · wire or file formats | serializers.json, serializers.msgpack, serializers.yaml +2 |
| serializers/configparser.py | 90 | Removed · wire or file formats | loader configparser |
| serializers/json.py | 58 | Core · wire or file formats | loader json |
| serializers/msgpack.py | 114 | Core · wire or file formats | channel.client, master, minion +1 |
| serializers/tomlmod.py | 70 | Removed · wire or file formats | loader toml |
| serializers/yaml.py | 133 | Core · wire or file formats | loader yaml |
| serializers/yamlex.py | 424 | Core · wire or file formats | utils.dictupdate |
| state.py | 4882 | Core · engine | daemons.masterapi, master, modules.saltutil +6 |
| states/__init__.py | 8 | Core · state adapters | package |
| states/module.py | 726 | Core · state adapters | loader module |
| states/saltmod.py | 1149 | Core · state adapters | loader salt |
| states/saltutil.py | 267 | Core · state adapters | loader saltutil |
| states/test.py | 139 | Core · state adapters | loader test |
| syspaths.py | 183 | Core · engine | cache, client, config +17 |
| template.py | 244 | Core · engine | loader, minion, modules.slsutil +5 |
| templates/__init__.py | 3 | Removed · Phase 1D | package |
| tokens/__init__.py | 16 | Removed · external auth sessions | package |
| tokens/localfs.py | 98 | Removed · external auth sessions | loader localfs |
| tokens/rediscluster.py | 161 | Removed · external auth sessions | loader rediscluster |
| tops/__init__.py | 3 | Removed · Phase 1D | package |
| transport/__init__.py | 23 | Core · messaging and IPC | channel.server, master, minion +5 |
| transport/base.py | 593 | Core · messaging and IPC | channel.server, transport, transport.tcp +1 |
| transport/frame.py | 110 | Core · messaging and IPC | channel.client, channel.server, payload +1 |
| transport/local.py | 53 | Core · messaging and IPC | transport.base |
| transport/tcp.py | 2839 | Core · messaging and IPC | channel.server, transport.base |
| transport/tls_util.py | 188 | Core · messaging and IPC | crypt |
| transport/zeromq.py | 2147 | Core · messaging and IPC | transport.base, utils.client_event |
| utils/__init__.py | 13 | Core · shared helper | cli.daemons, client, config +6 |
| utils/aggregation.py | 234 | Core · shared helper | serializers.yamlex |
| utils/args.py | 725 | Core · shared helper | auth, cli.batch, cli.caller +52 |
| utils/asynchronous.py | 565 | Core · shared helper | channel.client, cli.batch_async, crypt +6 |
| utils/atomicfile.py | 229 | Core · shared helper | cache.localfs, cache.localfs_key, daemons.masterapi +10 |
| utils/batch_manager.py | 503 | Core · shared helper | master |
| utils/batch_output.py | 360 | Core · shared helper | cli.batch, cli.salt, master +1 |
| utils/batch_state.py | 521 | Core · shared helper | cli.batch, cli.salt, master +1 |
| utils/beacons.py | 26 | Removed · shared helper | loader beacons |
| utils/cache.py | 187 | Core · presence, connection and regex caches | channel.server, master, utils.event +3 |
| utils/channel.py | 32 | Core · shared helper | channel.server, master |
| utils/client_event.py | 990 | Core · shared helper | client, master, runner |
| utils/color.py | 89 | Core · shared helper | output.highstate, output.key, output.nested +1 |
| utils/compat.py | 73 | Core · shared helper | modules.grains |
| utils/configparser.py | 274 | Moved · provider helper | utils.gitfs |
| utils/context.py | 251 | Core · shared helper | loader, loader.lazy, minion +1 |
| utils/crypt.py | 144 | Core · shared helper | crypt, key, modules.pillar +5 |
| utils/ctx.py | 30 | Core · shared helper | _logging, master, minion |
| utils/data.py | 1949 | Core · shared helper | config, fileclient, grains.extra +78 |
| utils/datastructures.py | 66 | Core · shared helper | state, utils.yamldumper |
| utils/dateutils.py | 57 | Core · shared helper | modules.win_useradd, states.user, utils.templates |
| utils/debug.py | 139 | Core · shared helper | master, minion, scripts |
| utils/decorators/__init__.py | 271 | Core · shared helper | auth, cache, crypt +8 |
| utils/decorators/extension_deprecation.py | 43 | Core · shared helper | loader.lazy |
| utils/decorators/jinja.py | 79 | Core · shared helper | modules.match, utils.data, utils.dateutils +11 |
| utils/decorators/path.py | 48 | Core · shared helper | modules.archive, modules.disk, modules.network +4 |
| utils/decorators/state.py | 110 | Core · shared helper | modules.state, runners.state, state +2 |
| utils/dictdiffer.py | 562 | Core · shared helper | minion, states.file |
| utils/dicttrim.py | 109 | Core · shared helper | utils.event |
| utils/dictupdate.py | 327 | Core · shared helper | config, daemons.masterapi, loader +12 |
| utils/dns.py | 1245 | Moved · provider helper | grains.core, modules.debian_ip |
| utils/doc.py | 76 | Core · shared helper | client.mixins, modules.sysmod |
| utils/entrypoints.py | 47 | Core · shared helper | loader, version |
| utils/environment.py | 74 | Core · shared helper | modules.aptpkg |
| utils/error.py | 54 | Core · shared helper | client, client.mixins, minion +3 |
| utils/event.py | 1437 | Core · shared helper | channel.client, channel.server, cli.batch_async +30 |
| utils/extmods.py | 156 | Core · shared helper | minion, modules.saltutil, runners.saltutil |
| utils/filebuffer.py | 109 | Core · shared helper | modules.file, utils.find |
| utils/files.py | 1104 | Core · shared helper | _logging, auth, cache.localfs +115 |
| utils/find.py | 744 | Core · shared helper | modules.file |
| utils/functools.py | 212 | Core · shared helper | modules.aptpkg, modules.cp, modules.cron +19 |
| utils/grain_target_cache.py | 292 | Removed · shared helper | utils.minions, utils.mmap_trie_index |
| utils/gzip_util.py | 96 | Core · shared helper | cli.cp, daemons.masterapi, fileclient +4 |
| utils/hashutils.py | 219 | Core · shared helper | fileclient, fileserver.roots, modules.file +14 |
| utils/healthchecks.py | 166 | Core · shared helper | master |
| utils/http.py | 1114 | Core · shared helper | fileclient, modules.file, modules.http +1 |
| utils/immutabletypes.py | 121 | Core · shared helper | _logging, config, modules.gpg +2 |
| utils/itertools.py | 84 | Core · shared helper | cli.cp, modules.aptpkg, modules.file +4 |
| utils/jid.py | 139 | Core · shared helper | cli.batch, cli.caller, cli.salt +16 |
| utils/jinja.py | 1429 | Core · shared helper | utils.templates |
| utils/job.py | 238 | Core · shared helper | client.mixins, daemons.masterapi, master +1 |
| utils/json.py | 134 | Core · shared helper | executors.sudo, modules.aptpkg, modules.cmdmod +14 |
| utils/kinds.py | 16 | Core · shared helper | cli.daemons, key |
| utils/lazy.py | 117 | Core · shared helper | client.mixins, loader, loader.lazy +1 |
| utils/locales.py | 84 | Core · shared helper | grains.core, modules.localemod, modules.pip +1 |
| utils/mako.py | 108 | Removed · shared helper | utils.templates |
| utils/master.py | 895 | Core · shared helper | auth, key, master +4 |
| utils/metrics.py | 523 | Removed · shared helper | channel.server, client, master +3 |
| utils/metrics_prometheus.py | 535 | Removed · shared helper | utils.metrics |
| utils/migrations.py | 52 | Core · shared helper | cli.daemons |
| utils/mine.py | 109 | Core · shared helper | daemons.masterapi, modules.mine |
| utils/minion.py | 148 | Core · shared helper | cli.caller, minion, modules.saltutil +1 |
| utils/minions.py | 1773 | Core · shared helper | auth, channel.server, cli.cp +15 |
| utils/mmap_cache.py | 2480 | Removed · shared helper | cache.mmap_cache, cache.mmap_key, utils.mmap_trie_index +1 |
| utils/mmap_trie_index.py | 1652 | Removed · shared helper | utils.minions |
| utils/msgpack.py | 154 | Core · shared helper | modules.state, payload, returners.local_cache +7 |
| utils/network.py | 2103 | Core · shared helper | auth, cli.daemons, client +22 |
| utils/optsdict.py | 853 | Core · shared helper | config, loader.lazy, minion +3 |
| utils/ostruststore.py | 132 | Core · shared helper | cli.daemons, grains.truststore |
| utils/package.py | 32 | Core · shared helper | auth.pam, grains.package, modules.pip +1 |
| utils/parsers.py | 3000 | Core · shared helper | cli.call, cli.cp, cli.daemons +3 |
| utils/path.py | 405 | Core · shared helper | cache.localfs, config, daemons.masterapi +74 |
| utils/pkg/__init__.py | 135 | Moved · shared helper | modules.aptpkg, modules.cmdmod, modules.mac_brew_pkg +2 |
| utils/pkg/deb.py | 836 | Moved · shared helper | modules.aptpkg, states.pkgrepo |
| utils/pkg/win.py | 1473 | Removed · shared helper | loader win |
| utils/platform.py | 199 | Core · shared helper | channel.server, cli.cp, client +103 |
| utils/process.py | 1337 | Core · shared helper | cli.daemons, client.mixins, master +16 |
| utils/profile.py | 103 | Core · shared helper | cli.caller, cli.run |
| utils/pycrypto.py | 145 | Core · shared helper | modules.linux_shadow, modules.mod_random |
| utils/requisite.py | 757 | Core · shared helper | state |
| utils/resource_registry.py | 140 | Core · shared helper | master, utils.minions |
| utils/resource_warnings.py | 53 | Core · shared helper | minion, runner, transport.tcp +3 |
| utils/resources.py | 118 | Core · shared helper | client, matchers.resource_match, minion +1 |
| utils/rsax931.py | 243 | Core · shared helper | crypt |
| utils/sanitizers.py | 97 | Core · shared helper | template, wheel.key |
| utils/schedule.py | 1987 | Core · shared helper | master, minion |
| utils/schema.py | 1572 | Removed · shared helper | config.schemas.common, config.schemas.esxcluster, config.schemas.esxdatacenter +6 |
| utils/sdb.py | 146 | Removed · shared helper | config, crypt, key +3 |
| utils/secret.py | 337 | Core · shared helper | modules.pillar, output, pillar +3 |
| utils/state.py | 471 | Core · shared helper | client.mixins, minion, modules.state +3 |
| utils/stringio.py | 20 | Core · shared helper | modules.slsutil, template |
| utils/stringutils.py | 676 | Core · shared helper | acl, cache.localfs_key, channel.client +93 |
| utils/tarfileutil.py | 67 | Core · shared helper | modules.state, states.archive |
| utils/templates.py | 730 | Core · shared helper | exceptions, fileclient, modules.archive +8 |
| utils/textformat.py | 178 | Core · shared helper | _logging, utils.color |
| utils/timed_subprocess.py | 105 | Core · shared helper | modules.cmdmod |
| utils/timeout.py | 48 | Removed · shared helper | loader timeout |
| utils/timeutil.py | 148 | Core · shared helper | modules.aptpkg, modules.status, modules.system |
| utils/tracing.py | 513 | Removed · shared helper | channel.client, channel.server, cli.call +4 |
| utils/url.py | 197 | Core · shared helper | fileclient, fileserver, modules.cmdmod +18 |
| utils/user.py | 425 | Core · shared helper | _logging, auth, auth.pam +23 |
| utils/validate/__init__.py | 4 | Core · shared helper | package |
| utils/validate/net.py | 100 | Core · shared helper | modules.debian_ip, modules.network, modules.win_network +1 |
| utils/validate/path.py | 74 | Core · shared helper | config, modules.network, modules.win_timezone +1 |
| utils/validate/user.py | 23 | Removed · shared helper | loader user |
| utils/value.py | 15 | Removed · shared helper | loader value |
| utils/verify.py | 834 | Core · shared helper | _logging, cache.localfs_key, channel.client +20 |
| utils/versions.py | 708 | Core · shared helper | client.mixins, config, fileclient +46 |
| utils/vt.py | 854 | Core · shared helper | modules.cmdmod |
| utils/xdg.py | 14 | Core · shared helper | config, utils.parsers |
| utils/xmlutil.py | 408 | Core · shared helper | utils.http |
| utils/yaml.py | 12 | Core · shared helper | config, minion, modules.aptpkg +15 |
| utils/yamldumper.py | 163 | Core · shared helper | utils.yaml |
| utils/yamlencoding.py | 60 | Core · shared helper | utils.templates |
| utils/yamlloader.py | 197 | Core · shared helper | renderers.yaml, state, utils.yaml |
| utils/yamlloader_old.py | 247 | Removed · shared helper | renderers.yaml |
| utils/zeromq.py | 45 | Core · shared helper | master, minion, transport.zeromq +3 |
| version.py | 1033 | Core · engine | crypt, grains.core, modules.salt_version +6 |
| wheel/__init__.py | 386 | Core · master administration | daemons.masterapi, key, master +1 |
| wheel/config.py | 91 | Core · master administration | loader config |
| wheel/error.py | 25 | Removed · master administration | loader error |
| wheel/file_roots.py | 114 | Core · master administration | loader file_roots |
| wheel/key.py | 854 | Core · master administration | loader key |
| wheel/minions.py | 21 | Core · master administration | loader minions |
| wheel/pillar_roots.py | 115 | Core · master administration | loader pillar_roots |
| ext/compat/utils/configparser.py | 274 | Compat · provider helper | utils.gitfs |
| ext/compat/utils/dns.py | 110 | Compat · provider helper | grains.core, modules.debian_ip |
