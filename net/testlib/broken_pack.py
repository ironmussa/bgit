#!/usr/bin/python3 -I
"""`git-upload-pack` whose output is damaged: BREAK=cut:N | flip:N:X | insert:N:HEX | whole (and log the length)."""
import os, subprocess, sys, threading
kind, _, arg = os.environ.get("BREAK", "whole:").partition(":")
p = subprocess.Popen(["git-upload-pack", *sys.argv[1:]], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
def pump():
    try:
        while (b := os.read(0, 65536)): p.stdin.write(b); p.stdin.flush()
    except OSError: pass
    try: p.stdin.close()
    except OSError: pass
threading.Thread(target=pump, daemon=True).start()
at = 0; log = b""
a = arg.split(":")
while (b := os.read(p.stdout.fileno(), 65536)):
    end = at + len(b); stop = False
    if kind == "whole": log += b
    else:
        n = int(a[0])
        if at <= n < end:
            i = n - at; open(os.environ['BREAKHIT'], 'w').close()
            if kind == "cut": b = b[:i]; stop = True
            elif kind == "flip": b = b[:i] + bytes([b[i] ^ int(a[1])]) + b[i + 1:]
            elif kind == "insert": b = b[:i] + bytes.fromhex(a[1]) + b[i:]
    try: os.write(1, b) if b else None
    except OSError: break
    at = end
    if stop: p.kill(); os._exit(1)
if kind == "whole" and os.environ.get("BREAKLOG"): open(os.environ["BREAKLOG"], "wb").write(log)
os._exit(p.wait())
