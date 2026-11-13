#!/usr/bin/env bash
# SessionStart hook: make sure microsoft/markitdown is installed.
command -v markitdown >/dev/null 2>&1 && exit 0
pip install -q 'markitdown[all]' >/dev/null 2>&1 \
  || pip install -q --break-system-packages 'markitdown[all]' >/dev/null 2>&1 \
  || echo "markitdown install failed; documents will be read raw" >&2
exit 0
