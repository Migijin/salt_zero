Salt Zero
=========

Experimental Salt fork for one master and persistent minions. The package
and commands still use Salt names. Install only in disposable environments.
See ROADMAP.md and docs/capabilities.md for scope and migration risks.

Debian integration
------------------

From a clean checkout with Docker installed::

    set -eu
    ref=c9d3750e5afbbddb29365e0d9daefdb54601469f
    scratch=$(mktemp -d /tmp/salt-contract.XXXXXXXX)
    test "$(realpath "$scratch")" = "$scratch"
    test -z "$(git ls-tree -r "$ref" salt | grep '^120000' || true)"
    git archive -o "$scratch/source.tar" "$ref" salt
    tar -xf "$scratch/source.tar" -C "$scratch"
    docker build --build-context reference="$scratch" -f tests/Dockerfile -t reduced-salt .
    docker run --rm --network none --init reduced-salt

The image runs pytest. Select a subsystem, a single test or a marker with
standard pytest arguments::

    docker run --rm --network none --init reduced-salt integration/test_auth.py
    docker run --rm --network none --init reduced-salt 'integration/test_highstate.py::test_compilation[low]'
    docker run --rm --network none --init reduced-salt -m differential

The test uses synthetic data and isolated keys. Never run it against a live
master. Keep production configuration, keys and state trees outside the image.

The default run excludes private replay and the four disposable system tests.
The latter use separate fresh Docker layers on an expendable CI VM, including
a read-only container with a private mount namespace. Never run those steps
on the production master. See docs/integration-coverage.md for the commands,
assertions, limitations and private replay.
