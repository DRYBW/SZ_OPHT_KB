FROM python:3.10-slim

# Runtime for the delivery-bundle replay. Pinned to the versions recorded in
# FREEZE_MANIFEST_20261214.json -> environment (numpy 2.2.6). pandas version is pinned from the same
# environment record; it is used by GATE82 for its input table.
RUN pip install --no-cache-dir numpy==2.2.6 pandas==2.3.3

# Record the exact interpreter that the container ended up with, so the run record can quote it.
RUN python -c "import sys, numpy, pandas; print(sys.version.split()[0], numpy.__version__, pandas.__version__)"

WORKDIR /work