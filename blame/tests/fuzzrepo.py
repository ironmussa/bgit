"""Makes a repository with a random history. Usage: fuzzrepo.py DIR SEED
Merges with edits, renames with edits, copies, deletions, files that come back, equal and decreasing dates."""
import os, random, subprocess, sys
d, seed = sys.argv[1], int(sys.argv[2])
r = random.Random(seed)
os.makedirs(d)
git = ['git', '-c', 'gc.auto=0', '-C', d]
subprocess.run(git + ['init', '-q', '-b', 'master'], check=True)
vocab = r.choice([4, 12, 60, 2000])
step = r.choice([0, 0, 1, 60])
def line():
    k = r.randrange(vocab)
    if k % 9 == 0: return b'\n'
    return b'\t' * (k % 4) + b'word%d %s\n' % (k, b'x' * (k % 13))
def content(n): return [line() for _ in range(n)]
def edit(c):
    c = list(c)
    for _ in range(r.choice([1, 1, 2, 5])):
        at = r.randrange(len(c) + 1)
        k = r.randrange(5)
        if k == 0: del c[at:at + r.randrange(1, 5)]
        elif k == 1: c[at:at] = content(r.randrange(1, 6))
        elif k == 2: c[at:at + 1] = content(1)
        elif k == 3 and c: a = r.randrange(len(c)); c[at:at] = c[a:a + r.randrange(1, 9)]
        elif c: c[at:at + 3] = content(r.randrange(0, 5))
    return c or content(2)
names = ['a.txt', 'b.txt', 'dir/a.txt', 'dir/c.c', 'dir/sub/d', 'e', 'dir-x', 'dir.y/a.txt', 'z/a.txt', 'z/e']
out = bytearray()
blobs = {}
def blob(c):
    data = b''.join(c)
    if data not in blobs:
        blobs[data] = len(blobs) + 1
        out.extend(b'blob\nmark :%d\ndata %d\n%s\n' % (blobs[data], len(data), data))
    return blobs[data]
def clash(t, n): return any(p != n and (p.startswith(n + '/') or n.startswith(p + '/')) for p in t)
commits = []
n = r.randrange(5, 60)
when = 1700000000
for i in range(n):
    if not commits or r.random() < 0.02: parents = []
    else:
        k = 1 if r.random() < 0.7 else r.choice([2, 2, 2, 3])
        parents = []
        for _ in range(k):
            p = max(0, len(commits) - 1 - int(r.random() ** 2 * r.choice([1, 4, 8])))
            if p not in parents: parents.append(p)
    tree = {}
    for p in reversed(parents):
        for f, c in commits[p].items():
            if clash(tree, f): continue
            if f in tree and r.random() < 0.6:
                # Lines from both sides.
                a, b = tree[f], c
                x = r.randrange(min(len(a), len(b)) + 1)
                tree[f] = (a[:x] + b[x:]) or a
            else: tree[f] = c
    if not tree: tree['a.txt'] = content(r.randrange(1, 60)); tree['dir/c.c'] = content(20)
    if len(parents) < 2 or r.random() < 0.3:
        for _ in range(r.choice([1, 1, 2, 4])):
            f = r.choice(sorted(tree)); k = r.random()
            if k < 0.55: tree[f] = edit(tree[f])
            elif k < 0.8:
                g = r.choice(names)
                if g not in tree and not clash({q: 0 for q in tree if q != f}, g):
                    c = tree.pop(f)
                    tree[g] = c if r.random() < 0.4 else edit(c)
            elif k < 0.9:
                g = r.choice(names)
                if not clash(tree, g): tree[g] = tree[f] if r.random() < 0.5 else edit(tree[f])
            elif len(tree) > 1: del tree[f]
    if r.random() < 0.05: f = r.choice(sorted(tree)); tree[f] = tree[f][:-1] + [tree[f][-1].rstrip(b'\n') + b'!']
    commits.append(tree)
    marks = {f: blob(c) for f, c in tree.items()}
    when += step if r.random() < 0.9 else -5 * step
    msg = b'commit %d' % i
    out += b'commit refs/heads/master\nmark :%d\ncommitter A U Thor <a@example.com> %d +0000\ndata %d\n%s\n' % (100000 + i, when, len(msg), msg)
    if parents:
        for j, p in enumerate(parents): out += b'%s :%d\n' % (b'from' if j == 0 else b'merge', 100000 + p)
    else: out += b'' if i == 0 else b'from 0000000000000000000000000000000000000000\n'
    out += b'deleteall\n'
    for f, m in marks.items(): out += b'M %s :%d %s\n' % (b'100755' if m % 7 == 0 else b'100644', m, f.encode())
subprocess.run(git + ['fast-import', '--quiet', '--force'], input=bytes(out), check=True)
subprocess.run(git + ['reset', '-q', '--hard'], check=True)
# Loose objects, one pack, or a pack with a commit-graph.
kind = seed % 4
if kind == 0: subprocess.run('for p in .git/objects/pack/*.pack; do [ -e $p ] || continue; mv $p t.pack; rm -f .git/objects/pack/*; git unpack-objects -q < t.pack; rm t.pack; done', shell=True, cwd=d, check=True)
if kind >= 1: subprocess.run(git + ['repack', '-q', '-adf'], check=True)
if kind == 2: subprocess.run(git + ['commit-graph', 'write', '--no-progress', '--reachable'], check=True, stderr=subprocess.DEVNULL)
if kind == 3: subprocess.run(git + ['commit-graph', 'write', '--no-progress', '--reachable', '--split'], check=True, stderr=subprocess.DEVNULL)
if r.random() < 0.3:
    f = r.choice(sorted(commits[-1])); open(os.path.join(d, f), 'wb').write(b''.join(edit(commits[-1][f])))
