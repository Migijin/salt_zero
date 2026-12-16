# Z37 native grain allowlist

This list governs bundled producers. Static grains from extra.config, minion
configuration, custom grain modules and resource providers remain extensible.
Filtering the combined dictionary would break targeting, state_runs_disabled
and site-specific data. No production templates were evaluated.

The local scan followed symlinks once per real directory across the state,
pillar, checkout and readable configuration roots. It excluded VCS metadata,
virtual environments, node_modules, bytecode and PKI. It matched literal
subscripts, dotted access, get/item calls, grain arguments to filter_by and
G@ and P@ selectors. Runtime analysis removed docstrings with the AST and
checked membership tests, aliases, loader caches and provider selection.
“Formula” includes reusable checkout branches. Computed keys and opaque
extension calls remain a parity risk. A match proves a reference, not that
a particular branch executed.

L covers Debian, Ubuntu and Raspberry Pi OS, M covers macOS and W covers
Windows. Producers below live in compat/grains/core.py unless qualified.
Conditional keys appear only when their source is available.

| Grain names | Producer | Platform | Consumer |
|---|---|---|---|
| id | id_ | All | Formula, master identity, mod_random |
| master | get_master | All | Formula service selection |
| kernel, kernelrelease, nodename | os_data via uname | All | Formula, kernel selects accounts, services, kmod and network |
| cpuarch | os_data | All | Formula, aptpkg, dpkg_lowpkg and Chocolatey |
| num_cpus | _linux_cpudata or processor environment | L W | Formula sizing |
| cpu_flags | _linux_cpudata | L | Formula feature checks |
| os, os_family | os_data | All | Formula, filter_by, grain matching and virtual pkg/service selection |
| osfullname | os_data | L M W | debian_ip and release fingerprint, W requires WMI |
| osrelease, osrelease_info | os_data and _osrelease_data | All | Formula, aptpkg, dpkg_lowpkg, debian_ip, Chocolatey and loader tuple restoration |
| osmajorrelease | _osrelease_data | L M when numeric | Formula and localemod |
| osfinger | os_data and _osrelease_data | All | Formula and service state |
| osversion | os_data | W | Formula and win_dism |
| osarch | dpkg or machine architecture | L M | Formula, aptpkg and dpkg_lowpkg |
| oscodename | os_data | L | Formula, aptpkg, localemod and pkgrepo |
| lsb_distrib_codename, lsb_distrib_description | _parse_lsb_release and codename fallback | L | Formula, description requires lsb-release |
| init | _linux_init_system or os_data | All | Formula |
| ps | os_data | All | status.pid |
| virtual, virtual_subtype | _virtual or _windows_virtual | All | Formula, subtype only on positive detection |
| fqdn, host, domain | hostname | All | Formula host and DNS naming |
| ipv4, ipv6 | ip_fqdn | All | Subnet targeting in utils.minions, formula IPv4 |
| ip_interfaces | ip_interfaces | All | Formula interface lookup |
| dns | dns via utils.dns.parse_resolv | L M | Formula resolver configuration |
| lvm | lvm.lvm | L with LVM | Formula storage checks |
| pythonversion, pythonexecutable | pythonversion, pythonexecutable | All | Formula Python environment selection |
| saltversion, saltversioninfo | saltversion, saltversioninfo | All | Formula version checks and saltutil |
| saltpath | saltpath | All | Installed package path contract tested by integration.py |
| shell | extra.shell | All | cmdmod default shell, file, git and state execution |
| pid | salt/grains/minion_process.py | All | minion execution module |

The systemd version dictionary had one indirect reader. kmod now checks for
systemctl and localectl directly when selecting its persistence file. Buffer
sizing uses psutil directly. Windows keeps WMI manufacturer, model and BIOS
version as local virtualization inputs only. The execution call network.fqdns
remains available to mine independently of startup grain collection.

Resource grains travel separately through Minion._collect_resource_grains
and the resource_grains cache. A fixture exercises two IDs with a non-native
OS value and verifies context restoration. Registry replacement, owner lookup
and T@ type matching exercise the master side. Full resource extension discovery
and publication over the wire still need an end-to-end fixture.
