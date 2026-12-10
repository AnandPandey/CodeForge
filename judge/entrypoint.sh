#!/bin/sh
# Block all network traffic from sandbox users (uids 1500-1507). The judge server
# itself (root) can still accept HTTP requests from the web application.
set -e
if iptables -A OUTPUT -m owner --uid-owner 1500-1507 -j REJECT 2>/dev/null \
   && ip6tables -A OUTPUT -m owner --uid-owner 1500-1507 -j REJECT 2>/dev/null; then
  echo "[judge] network egress blocked for sandbox users"
else
  # Fall back to the legacy backend (some kernels only support it)
  if iptables-legacy -A OUTPUT -m owner --uid-owner 1500-1507 -j REJECT 2>/dev/null; then
    ip6tables-legacy -A OUTPUT -m owner --uid-owner 1500-1507 -j REJECT 2>/dev/null || true
    echo "[judge] network egress blocked for sandbox users (iptables-legacy)"
  elif [ "$JUDGE_ALLOW_NETWORK" = "1" ]; then
    echo "[judge] WARNING: could not install firewall rules; sandbox network is NOT blocked (JUDGE_ALLOW_NETWORK=1)"
  else
    echo "[judge] ERROR: could not install firewall rules (needs NET_ADMIN). Refusing to start." >&2
    echo "[judge] Set JUDGE_ALLOW_NETWORK=1 to start anyway (not recommended)." >&2
    exit 1
  fi
fi
exec node /srv/server.mjs
