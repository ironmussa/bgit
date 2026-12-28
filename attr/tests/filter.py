"""A filter for the tests: swaps upper and lower case. `once clean|smudge LOG PATH`, or `long CAPABILITIES LOG` for the protocol, where
`die` ends before the answer. A path with `error` or `abort` gets that status. Every call goes to LOG."""
import sys

def log(p, s):
    with open(p, 'a') as f: f.write(s + '\n')

I, O = sys.stdin.buffer, sys.stdout.buffer
if sys.argv[1] == 'once':
    log(sys.argv[3], f'{sys.argv[2]} {sys.argv[4]}')
    d = I.read()
    if 'error' in sys.argv[4]: sys.exit(3)
    O.write(d.swapcase()); sys.exit(0)

def take():
    h = I.read(4)
    if not h: sys.exit(0)
    n = int(h, 16)
    return None if n == 0 else I.read(n - 4)
def items():
    v = []
    while (x := take()) is not None: v.append(x)
    return v
def send(*a):
    for x in a: O.write(b'0000' if x is None else b'%04x' % (len(x) + 4) + x)
    O.flush()

able, where = sys.argv[2].split(','), sys.argv[3]
log(where, 'start')
hello = items()
assert hello == [b'git-filter-client\n', b'version=2\n'], hello
send(b'git-filter-server\n', b'version=2\n', None)
caps = items()
send(*[f'capability={c}\n'.encode() for c in (['clean', 'smudge'] if able == ['die'] else able)], None)
while True:
    head = items()
    log(where, ' '.join(x.decode().strip() for x in head))
    data = b''.join(items())
    if able == ['die']: sys.exit(1)
    name = head[1].decode()
    if 'error' in name or 'abort' in name: send(b'status=error\n' if 'error' in name else b'status=abort\n', None); continue
    data = data.swapcase()
    send(b'status=success\n', None, *[data[i:i + 65000] for i in range(0, len(data), 65000)], None, None)
