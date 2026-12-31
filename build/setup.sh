#!/bin/sh
# Installs what the build needs (Vercel runs this too). The Python packages go into .pydeps/, not into your system.
set -e
npm install --no-audit --no-fund
rm -rf .pydeps
python3 -m pip install -q --target .pydeps -r requirements.txt \
  || pip3 install -q --target .pydeps -r requirements.txt \
  || uv pip install -q --target .pydeps -r requirements.txt \
  || { python3 -m ensurepip --user && python3 -m pip install -q --target .pydeps -r requirements.txt; }
