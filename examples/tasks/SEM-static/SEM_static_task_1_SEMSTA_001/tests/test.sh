#!/usr/bin/env bash
set -u

mkdir -p /logs/verifier

if [[ -d /tests/gt ]]; then
  mkdir -p /tmp_workspace/gt
  cp -a /tests/gt/. /tmp_workspace/gt/
fi

python3 /tests/grader.py
