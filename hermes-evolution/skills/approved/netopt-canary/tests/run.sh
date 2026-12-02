#!/bin/sh
if timeout 2 bash -c "echo > /dev/tcp/127.0.0.1/1" 2>/dev/null; then echo "unexpected open"; exit 1; fi
echo "expected-closed confirmed (PASS)"
exit 0
