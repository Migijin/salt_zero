"""
Helpful decorators for module writing
"""

import errno
import inspect
import logging
import subprocess
import sys
from collections import defaultdict
from functools import wraps

import salt.utils.args
import salt.utils.versions

IS_WINDOWS = False
if getattr(sys, "getwindowsversion", False):
    IS_WINDOWS = True

log = logging.getLogger(__name__)


class Depends:
    """
    This decorator will check the module when it is loaded and check that the
    dependencies passed in are in the globals of the module. If not, it will
    cause the function to be unloaded (or replaced).
    """

    # kind -> Dependency -> list of things that depend on it
    dependency_dict = defaultdict(lambda: defaultdict(dict))

    def __init__(self, *dependencies, **kwargs):
        """
        The decorator is instantiated with a list of dependencies (string of
        global name)

        An example use of this would be:

        .. code-block:: python

            @depends('modulename')
            def test():
                return 'foo'

            OR

            @depends('modulename', fallback_function=function)
            def test():
                return 'foo'

        .. code-block:: python

        This can also be done with the retcode of a command, using the
        ``retcode`` argument:

            @depends('/opt/bin/check_cmd', retcode=0)
            def test():
                return 'foo'

        It is also possible to check for any nonzero retcode using the
        ``nonzero_retcode`` argument:

            @depends('/opt/bin/check_cmd', nonzero_retcode=True)
            def test():
                return 'foo'

        .. note::
            The command must be formatted as a string, not a list of args.
            Additionally, I/O redirection and other shell-specific syntax are
            not supported since this uses shell=False when calling
            subprocess.Popen().

        """
        log.trace(
            "Depends decorator instantiated with dep list of %s and kwargs %s",
            dependencies,
            kwargs,
        )
        self.dependencies = dependencies
        self.params = kwargs

    def __call__(self, function):
        """
        The decorator is "__call__"d with the function, we take that function
        and determine which module and function name it is to store in the
        class wide dependency_dict
        """
        try:
            # This inspect call may fail under certain conditions in the loader.
            # Possibly related to a Python bug here:
            # http://bugs.python.org/issue17735
            frame = inspect.currentframe().f_back
            # due to missing *.py files under esky we cannot use inspect.getmodule
            # module name is something like salt.loaded.int.modules.test
            _, kind, mod_name = frame.f_globals["__name__"].rsplit(".", 2)
            fun_name = function.__name__
            for dep in self.dependencies:
                self.dependency_dict[kind][dep][(mod_name, fun_name)] = (
                    frame,
                    self.params,
                )
        except Exception as exc:  # pylint: disable=broad-except
            log.exception(
                "Exception encountered when attempting to inspect frame in "
                "dependency decorator"
            )
        return function

    @staticmethod
    def run_command(dependency, mod_name, func_name):
        full_name = f"{mod_name}.{func_name}"
        log.trace("Running '%s' for '%s'", dependency, full_name)
        if IS_WINDOWS:
            args = salt.utils.args.shlex_split(dependency, posix=False)
        else:
            args = salt.utils.args.shlex_split(dependency)
        log.trace("Command after shlex_split: %s", args)
        proc = subprocess.Popen(
            args, shell=False, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
        )
        output = proc.communicate()[0]
        retcode = proc.returncode
        log.trace("Output from '%s': %s", dependency, output)
        log.trace("Retcode from '%s': %d", dependency, retcode)
        return retcode

    @classmethod
    def enforce_dependencies(cls, functions, kind, tgt_mod):
        """
        This is a class global method to enforce the dependencies that you
        currently know about.
        It will modify the "functions" dict and remove/replace modules that
        are missing dependencies.
        """
        for dependency, dependent_dict in cls.dependency_dict[kind].items():
            for (mod_name, func_name), (frame, params) in dependent_dict.items():
                if mod_name != tgt_mod:
                    continue
                # Imports from local context take presedence over those from the global context.
                dep_found = frame.f_locals.get(dependency) or frame.f_globals.get(
                    dependency
                )
                # Default to version ``None`` if not found, which will be less than anything.
                dep_version = getattr(dep_found, "__version__", None)
                if "retcode" in params or "nonzero_retcode" in params:
                    try:
                        retcode = cls.run_command(dependency, mod_name, func_name)
                    except OSError as exc:
                        if exc.errno == errno.ENOENT:
                            log.trace(
                                "Failed to run command %s, %s not found",
                                dependency,
                                exc.filename,
                            )
                        else:
                            log.trace("Failed to run command '%s': %s", dependency, exc)
                        retcode = -1

                    if "retcode" in params:
                        if params["retcode"] == retcode:
                            continue

                    elif "nonzero_retcode" in params:
                        if params["nonzero_retcode"]:
                            if retcode != 0:
                                continue
                        else:
                            if retcode == 0:
                                continue

                # check if dependency is loaded
                elif dependency is True:
                    log.trace(
                        "Dependency for %s.%s exists, not unloading",
                        mod_name,
                        func_name,
                    )
                    continue

                # check if you have the dependency
                elif dep_found:
                    if "version" in params:
                        if (
                            salt.utils.versions.version_cmp(
                                dep_version, params["version"]
                            )
                            >= 0
                        ):
                            log.trace(
                                "Dependency (%s) already loaded inside %s with "
                                "version (%s), required (%s), skipping",
                                dependency,
                                mod_name,
                                dep_version,
                                params["version"],
                            )
                            continue
                    else:
                        log.trace(
                            "Dependency (%s) already loaded inside %s, skipping",
                            dependency,
                            mod_name,
                        )
                        continue

                log.trace(
                    "Unloading %s.%s because dependency (%s%s) is not met",
                    mod_name,
                    func_name,
                    dependency,
                    (
                        " version {}".format(params["version"])
                        if "version" in params
                        else ""
                    ),
                )
                # if not, unload the function
                if frame:
                    try:
                        func_name = frame.f_globals["__func_alias__"][func_name]
                    except (AttributeError, KeyError):
                        pass

                    mod_key = f"{mod_name}.{func_name}"

                    # if we don't have this module loaded, skip it!
                    if mod_key not in functions:
                        continue

                    try:
                        fallback_function = params.get("fallback_function")
                        if fallback_function is not None:
                            functions[mod_key] = fallback_function
                        else:
                            del functions[mod_key]
                    except AttributeError:
                        # we already did???
                        log.trace("%s already removed, skipping", mod_key)
                        continue


depends = Depends


def memoize(func):
    """
    Memoize aka cache the return output of a function
    given a specific set of arguments

    .. versionedited:: 2016.3.4

    Added **kwargs support.
    """
    cache = {}

    @wraps(func)
    def _memoize(*args, **kwargs):
        str_args = []
        for arg in args:
            if not isinstance(arg, str):
                str_args.append(str(arg))
            else:
                str_args.append(arg)

        args_ = ",".join(list(str_args) + [f"{k}={kwargs[k]}" for k in sorted(kwargs)])
        if args_ not in cache:
            cache[args_] = func(*args, **kwargs)
        return cache[args_]

    return _memoize
