FROM debian:13.8
RUN apt-get update && apt-get install -y --no-install-recommends python3-venv ca-certificates iproute2 git dpkg-dev apt-utils gpg gpg-agent \
    && python3 -m venv /opt/env
ENV PATH="/opt/env/bin:$PATH" HOME=/tmp
WORKDIR /src
COPY pyproject.toml README.rst LICENSE NOTICE AUTHORS ./
COPY requirements requirements
COPY salt salt
RUN python -m pip install . && python -m pip check
# Reference-only imports. Keep them off the candidate's module path.
RUN python -m pip install --target /refdeps xxhash distro importlib-metadata \
    more-itertools immutables 'setuptools<81' opentelemetry-api
COPY --from=reference /salt /reference/salt
RUN python -m pip install -r requirements/pytest.txt && python -m pip check
COPY ext/pop/src/pns /pop-src/pns
COPY ext/pop/src/_pop/sub.py /pop-src/_pop/sub.py
COPY tests /work
RUN printf '%s\n' 'auth required pam_exec.so expose_authtok /work/verify' \
    'account required pam_permit.so' > /etc/pam.d/contract
WORKDIR /work
ENV PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
USER nobody
ENTRYPOINT ["python", "-m", "pytest"]
