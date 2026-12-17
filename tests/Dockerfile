FROM debian:13.8
RUN apt-get update && apt-get install -y --no-install-recommends python3-venv ca-certificates iproute2 \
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
COPY tests/*.py tests/verify /work/
RUN printf '%s\n' 'auth required pam_exec.so expose_authtok /work/verify' \
    'account required pam_permit.so' > /etc/pam.d/contract
WORKDIR /tmp
USER nobody
CMD ["python", "-u", "/work/compare.py"]
