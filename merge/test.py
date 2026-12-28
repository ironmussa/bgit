#!/usr/bin/env python3
"""Compares bgit's merges with git 2.43: python3 -I merge/test.py [--quick] [--seed N]

files    random texts through `git merge-file`
trees    random histories through `git merge-tree --stdin`: renames on both sides, folders, types, links, submodules, criss-cross
shapes   small merges, one for each rule that random trees seldom meet
options  merge-tree and merge-file on the command line, attributes
gitgit   the merge commits of git.git made again (all of them without --quick)
steps    fixed command sequences of merge, cherry-pick, revert and rebase: output, status, files, index, refs, reflogs, state files
stash    the same for stash
rerere   the same for rerere
cherry   `git cherry`
ranges   `git range-diff`
order    output and errors in one file
bisect   the same for bisect; `bisections` asks and answers in random histories
random   random command sequences in random histories, by git, by bgit, and by both in turn
damage   broken objects and state files: an error, never a trap or a hang
"""
import atexit, difflib, os, random, re, shlex, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = ROOT + '/work/merge'
# MERGE_BIN and BGIT name other binaries to test, with --no-build.
BIN = os.environ.get('MERGE_BIN', ROOT + '/bin/merge')
BGIT = os.environ.get('BGIT', W + '/bgit')
GITGIT = os.environ.get("REPOS", "/home/claude/bench/repos") + "/git.git"
QUICK = '--quick' in sys.argv
SEED = int(sys.argv[sys.argv.index('--seed') + 1]) if '--seed' in sys.argv else 0
# Every run has a folder of its own: two at once must not delete each other's repositories.
T = f'{W}/run-{os.getpid()}'
atexit.register(lambda: shutil.rmtree(T, ignore_errors=True))
# GIT_CEILING_DIRECTORIES: where a repository is missing, git must not find that of the project, which is above.
ENV = dict(GIT_CEILING_DIRECTORIES=':'.join([T, W, ROOT + '/work', ROOT]), PATH=os.environ['PATH'], HOME='/nonexistent', GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL='/dev/null', LC_ALL='C', TERM='dumb', GIT_EDITOR=':',
           GIT_AUTHOR_NAME='An Author', GIT_AUTHOR_EMAIL='a@x', GIT_COMMITTER_NAME='C O Mitter', GIT_COMMITTER_EMAIL='c@x',
           GIT_AUTHOR_DATE='1700000000 +0100', GIT_COMMITTER_DATE='1700000100 -0230')
passed = {}
failed = {}
crashed = 0
quirks = 0


def check(area, ok, what='', *detail):
    d = passed if ok else failed
    d[area] = d.get(area, 0) + 1
    if not ok and failed[area] <= int(os.environ.get("SHOW", 5)):
        print('FAIL', area, what)
        for x in detail:
            print('    ' + str(x)[:1500].replace('\n', '\n    '))
    return ok


def run(cmd, cwd=None, data=None, env={}, limit=120):
    env = {**ENV, **env}
    if cmd[0] != 'git':
        # bgit does not know the variable, so it only runs where there is a repository, or for texts.
        del env['GIT_CEILING_DIRECTORIES']
        if 'file' not in cmd and 'merge-file' not in cmd and not (os.path.exists(f'{cwd}/.git') or os.path.exists(f'{cwd}/HEAD')):
            raise RuntimeError(f'no repository in {cwd}')
    r = subprocess.run(cmd, cwd=cwd or T, env=env, capture_output=True, timeout=limit, **({'input': data} if data is not None else {'stdin': subprocess.DEVNULL}))
    return r.returncode, r.stdout, r.stderr


def fresh(name):
    d = f'{T}/{name}'
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    return d


def show(a, b):
    a, b = (x.replace(b'\0', b'\n').split(b'\n') for x in (a, b))
    return '\n'.join(x.decode('latin1') for x in list(difflib.diff_bytes(difflib.unified_diff, a, b, b'git', b'bgit', n=1, lineterm=b''))[:30])


WARNED = rb'3\0[^\0]+\0[^\0]+\0[^\0]+\0Directory rename skipped since directory was renamed on both sides\0[^\0]*\0'


def ordered(r):
    """The warnings about files that do not follow one folder come in the order of a hash map of git; bgit sorts them by path. All else has to be the same."""
    return r[0], re.sub(rb'(?:' + WARNED + rb')+', lambda m: b''.join(sorted(re.findall(WARNED, m[0]))), r[1])


# A file that goes although a folder of the other side has its name: git tells of it as "directory in the way", unless it began the search for renames
# again. bgit always tells of it if renames were searched for (NOTES.md). The first path is the one to which the file would have been moved.
WAY = re.compile(rb'(?<=\0)2\0([^\0]+)\0[^\0]+\0CONFLICT \(file/directory\)\0CONFLICT \(file/directory\): directory in the way of [^\0]*\0|(?m:^)CONFLICT \(file/directory\): directory in the way of .*; moving it to (.*) instead\.\n')
told = answered = 0


def alike(g, m):
    """The same, or but for such a message; not if the file is in the index, as then it is a real conflict."""
    global told
    g, m = ordered(g), ordered(m)
    if g == m:
        return True
    gone = lambda r: WAY.sub(lambda x: x[0] if b'\t' + (x[1] or x[2]) + (b'\0' if x[1] else b'\n') in r[1] else b'', r[1])
    if g[0] != m[0] or gone(g) != gone(m):
        return False
    told += 1
    return True


# ---- files ----
def files(count):
    d = fresh('files')
    base = ['a', 'b', 'c', '}', '{', '', '  x', 'foo bar', 'int main', 'return 0;']
    sets = [[], ['--diff3'], ['--zdiff3'], ['--ours'], ['--theirs'], ['--union'], ['--diff3', '--union']]
    for seed in range(SEED, SEED + count):
        r = random.Random(seed)
        words = base + [str(i) for i in range(r.choice([0, 5, 60]))]
        end = r.choice(['\n', '\n', '\r\n'])

        def edit(l):
            l = list(l)
            for _ in range(r.randint(0, 6)):
                i, k = r.randint(0, len(l)), r.randint(0, 4)
                l[i:i + k] = [r.choice(words) + end for _ in range(r.randint(0, 4))] if r.random() < .5 else []
            if r.random() < .1:
                l = [x.replace('\r\n', '\n') if '\r\n' in x else x.replace('\n', '\r\n') for x in l]
            if l and r.random() < .2:
                l[-1] = l[-1].rstrip('\r\n')
            return l
        b = [r.choice(words) + end for _ in range(r.randint(0, 40))]
        for n, l in (('b', b), ('o', edit(b)), ('t', edit(b))):
            with open(f'{d}/{n}', 'wb') as f:
                f.write(''.join(l).encode())
        for o in r.sample(sets, 2):
            g, m = run(['git', 'merge-file', '-p', *o, 'o', 'b', 't'], d), run([BIN, 'file', *o, 'o', 'b', 't'], d)
            check('files', g[:2] == m[:2], f'seed {seed} {o}', show(g[1], m[1]), m[2])


# ---- trees ----
NAMES = ['a', 'b', 'c', 'a.c', 'lib', 'x-y', 'x', 'README', 'z.txt', 'm.h', 't']


def text(r, n=None):
    n = r.choice([0, 1, 3, 8, 20, 40]) if n is None else n
    return b''.join(b'%d %s\n' % (r.randint(0, 400), r.choice([b'alpha', b'beta', b'gamma', b''])) for _ in range(n))


def mutate(r, d):
    l = d.split(b'\n')
    for _ in range(r.randint(1, 4)):
        i = r.randint(0, len(l))
        if r.random() < .6:
            l.insert(i, b'new %d' % r.randint(0, 99))
        else:
            del l[i:i + r.randint(1, 3)]
    return b'\n'.join(l)


def path(r, t, deep=3):
    dirs = sorted({p.rsplit('/', 1)[0] for p in t if '/' in p})
    if dirs and r.random() < .6:
        return r.choice(dirs) + '/' + r.choice(NAMES) + r.choice(['', '1', '2'])
    return '/'.join(r.choice(NAMES) + r.choice(['', '', '1']) for _ in range(r.randint(1, deep)))


def put(t, p, v):
    for q in list(t):
        if q == p or q.startswith(p + '/') or p.startswith(q + '/'):
            del t[q]
    t[p] = v


def step(r, t, modules):
    t = dict(t)
    for _ in range(r.choice([1, 2, 3, 5, 9])):
        ps, k = sorted(t), r.random()
        if not ps or k < .12:
            put(t, path(r, t), (r.choice(['100644'] * 8 + ['100755']), text(r)))
            continue
        p = r.choice(ps)
        v = t[p]
        if k < .35:
            t[p] = ('160000', '%040x' % r.randint(1, 9)) if v[0] == '160000' else (v[0], mutate(r, v[1]))
        elif k < .52:
            del t[p]
            n = path(r, t) if r.random() < .7 else path(r, t).rsplit('/', 1)[0] + '/' + p.rsplit('/', 1)[-1]
            if r.random() < .5 and v[0][:3] == '100':
                v = (v[0], mutate(r, v[1]))
            put(t, n, v)
        elif k < .68:
            ds = sorted({'/'.join(q.split('/')[:i]) for q in ps for i in range(1, q.count('/') + 1)})
            if not ds:
                continue
            d, n = r.choice(ds), path(r, t, 2)
            if r.random() < .15:
                n = ''
            if n == d or n.startswith(d + '/'):
                continue
            mv = [q for q in ps if q.startswith(d + '/')]
            if r.random() < .3:
                mv = [q for q in mv if r.random() < .8]
            for q, x in [(q, t.pop(q)) for q in mv]:
                put(t, (n + '/' if n else '') + q[len(d) + 1:], x)
        elif k < .76:
            del t[p]
        elif k < .80:
            for q in ps:
                if '/' in p and q.startswith(p.rsplit('/', 1)[0] + '/'):
                    del t[q]
        elif k < .84:
            put(t, p, ('120000', r.choice([b'a', b'b', b'lib/x'])))
        elif k < .87:
            if modules:
                put(t, p, ('160000', '%040x' % r.randint(1, 9)))
        elif k < .90:
            put(t, p, ('100755' if v[0] == '100644' else '100644', v[1] if v[0] != '160000' else b'x\n'))
        elif k < .93:
            put(t, p, ('100644', b'\0bin' + text(r, 2)))
        elif k < .96:
            put(t, p + '/' + r.choice(NAMES), v)
        else:
            put(t, path(r, t), v)
    return t


def history(r, d, modules=True, attributes=False):
    """A random history with branches c0, c1, ... in the new repository d; how many."""
    run(['git', 'init', '-q', '-b', 'main', d])
    t = {}
    for _ in range(r.choice([3, 6, 12, 30])):
        put(t, path(r, t), ('100644', text(r)))
    n = r.randint(5, 14)
    trees, parents, out = [t], [[]], []
    for i in range(1, n):
        ps = [r.randrange(max(0, i - 4), i)] if r.random() < .9 else [0]
        if i > 3 and r.random() < .35:
            q = r.randrange(0, i)
            if q != ps[0]:
                ps.append(q)
        b = dict(trees[ps[0]])
        for q, v in (trees[ps[1]] if len(ps) > 1 else {}).items():
            if r.random() < .5:
                put(b, q, v)
        trees.append(step(r, b, modules))
        parents.append(ps)
    for i, t in enumerate(trees):
        m = b'commit %d%s' % (i, r.choice([b'', b'\n', b'\n\nmore text\n', b'\n\nSigned-off-by: X <x@y>\n']))
        out.append(b"commit refs/heads/c%d\nmark :%d\nauthor O'Au thor <o@x> %d +0200\ncommitter a <a@x> %d +0000\ndata %d\n%s" % (i, i + 1, 900000000 + i, 1000000000 + i * r.randint(0, 2), len(m), m))
        for j, q in enumerate(parents[i]):
            out.append(b'\n%s :%d' % (b'merge' if j else b'from', q + 1))
        out.append(b'\ndeleteall\n')
        for p in sorted(t):
            m, v = t[p]
            out.append(b'M 160000 %s %s\n' % (v.encode(), p.encode()) if m == '160000' else b'M %s inline %s\ndata %d\n%s\n' % (m.encode(), p.encode(), len(v), v))
    run(['git', 'fast-import', '--quiet', '--force'], d, b''.join(out))
    run(['git', 'symbolic-ref', 'HEAD', 'refs/heads/c0'], d)
    return n


def trees(count):
    global crashed, answered
    for seed in range(SEED, SEED + count):
        d = fresh('trees')
        r = random.Random(seed)
        n = history(r, d)
        cfg = []
        if r.random() < .5:
            cfg.append(('merge.directoryRenames', r.choice(['true', 'false', 'conflict'])))
        if r.random() < .3:
            cfg.append(('merge.conflictStyle', r.choice(['diff3', 'zdiff3'])))
        if r.random() < .1:
            cfg.append(('merge.renameLimit', '1'))
        for k, v in cfg:
            run(['git', 'config', k, v], d)
        if r.random() < .3:
            with open(d + '/.gitattributes', 'w') as f:
                f.write(''.join('%s %s\n' % (r.choice(['*', 'a*', '*.c', 'lib', '/x', '*.h']), r.choice(['merge=union', '-merge', 'merge=binary', 'conflict-marker-size=%d' % r.randint(-1, 12), 'merge', 'binary'])) for _ in range(3)))
        pairs = [(i, j) for i in range(n) for j in range(n) if i != j]
        r.shuffle(pairs)
        pairs = pairs[:40]
        data = b''.join(b'c%d c%d\n' % p for p in pairs)
        tree = ['git', 'merge-tree', '--allow-unrelated-histories', '--stdin']
        g, m = run(tree, d, data), run([BIN, '-C', d, 'tree'], d, data)
        if g[0] == 0 and ordered(g) == ordered(m):
            passed['trees'] = passed.get('trees', 0) + len(pairs)
            continue
        for p in pairs:
            data = b'c%d c%d\n' % p
            g, m = run(tree, d, data), run([BIN, '-C', d, 'tree'], d, data)
            if g[0] < 0:
                # git fails an assertion of its own: we refuse, or have a result where the closed folders of git got in its way.
                crashed += 1
                answered += m[0] == 0
                check('trees', m[0] == 0 or m[0] == 128 and b'unsupported: the renames around' in m[2], f'seed {seed} {p} git crashes', m)
            else:
                check('trees', alike(g, m), f'seed {seed} {p} {cfg}', show(g[1], m[1]), g[2], m[2])


# ---- shapes ----
def shapes():
    """Small merges, each for one rule that random trees seldom meet. Values are texts, or (mode, text); all is compared, with the messages of clean merges too."""
    x, y, z = [''.join(f'{c} {i}\n' for i in range(20)) for c in 'xyz']
    near = ''.join(f'x {i}\n' for i in range(18)) + 'q\nq\n'
    union, binary = '* merge=union\n', 'a -merge\n'
    attributes = [(None, union, None), (None, None, union), (union,) * 3, (binary, binary, union), (binary, union, binary), (union, union, None), (union, None, union), (None, binary, union), (None, union, binary), ('x x\n', union, binary), ('x x\n', union, 'x x\n')]
    on = [('merge.directoryRenames', 'true')]
    cases = [
        # A folder in place of a file, with and without a search for renames, and one that makes git begin again.
        ({'c': 'f\n', 'z': x}, {'c/x': y, 'z': x}, {'c': 'f\n', 'z': x}, []), ({'c': 'f\n', 'z': x}, {'c/z': x}, {'c': 'f\n', 'z': x + '1\n'}, []), ({'c': 'f\n', 'z': x}, {'c/z': x}, {'c': 'f\n'}, []),
        ({'c': 'f\n', 'z': x}, {'r': x, 'c/z': y}, {'c': 'f\n', 'z': x + '1\n'}, []), ({'c': x + 'c\n', 'z': y}, {'c/z': y}, {'c': x}, []), ({'c': 'f\n', 'z': ''}, {'c/a/b': y}, {'c': 'f\n'}, []),
        *[({'t': 'f\n', 'q': x, **{f'd/f{i}': f'{i}\n' for i in range(n)}}, {('t/r' if in_t else 'r'): x, 't/z': y}, {'t': 'f\n', 'q': x + '1\n', **{f'd/f{i}': f'{i}\n' for i in range(n)}}, []) for n in (7, 8, 9, 20) for in_t in (0, 1)],
        # Which of several files is the renamed one.
        ({'X': x, 'Y': near + 'y\n'}, {'Z': near}, {'X': x, 'Y': near + 'y\nmore\n'}, []), ({'a/F': x, 'c/F': y}, {'b/F': near, 'b/G': x + '1\n'}, {'a/F': x + 'more\n', 'c/F': y}, []),
        *[({'s/x': x, **f}, {a: x, b: x}, f, []) for f in ({}, {'a': y}) for a, b in (('a/c', 'b/q'), ('a/c', 'n/m/x'), ('a/c', 'q'), ('a/c', 'a/x'))],
        *[({'o/f': x, 'o/e': y}, {'n/f': near, 'n/e': y, 'v/f': near + 'r\n'}, t, [('merge.renameLimit', '1')]) for t in ({}, {'o/e': y}, {'o/f': x + '1\n', 'o/e': y})],
        # Both sides have the file to which one side renamed another.
        *[c for o, t in (({'d/b': x}, {'d/b': x, 'a': '1\n' + x}), ({'d/b': x + '2\n'}, {'d/b': x + '2\n', 'a': '1\n' + x}), ({'d/b': x + '2\n'}, {'d/b': x, 'a': '1\n' + x})) for c in (({'a': x}, o, t, []), ({'a': x}, t, o, []))],
        ({'a': x}, {'b': x + '1\n'}, {'b': x + '2\n'}, [('merge.conflictStyle', 'diff3')]), ({'a': x}, {'a': x + '1\n'}, {'b': x + '2\n'}, [('merge.conflictStyle', 'diff3')]),
        # Each side renames the file to another path, and both sides have one of the two paths, alike or not: clean and with a conflict inside.
        *[c for cf in ([], on) for n1, n2 in (('1\n' + x, x + '2\n'), (x + '1\n', x + '2\n')) for e in (n2, x, y) for b in ({}, {'q': e}) for o in ({'p': n1, 'q': e},)
          for c in (({'a': x, **b}, o, {'q': n2}, cf), ({'a': x, **b}, {'q': n2}, o, cf))],
        # Files that follow folders: back to where they were, below a file, in place of a folder, to where another one comes.
        *[c for cf in ([], on) for o, t in (({'d/a': y, 'd/b': z, 'd/p': x}, {'a': y, 'b': z, 'p': x}), ({'d/a': y, 'd/b': z, 'd/p': x}, {'a': y, 'b': z, 'p': x + '2\n'}), ({'d/a': y, 'd/b': z, 'd/p': x + '1\n'}, {'a': y, 'b': z, 'p': x + '2\n'}))
          for c in (({'p': x, 'd/a': y, 'd/b': z}, o, t, cf), ({'p': x, 'd/a': y, 'd/b': z}, t, o, cf))],
        *[c for cf in ([], on) for b, o, t in (({'x/a': x, 'x/b': y}, {'x/a': x, 'x/b': y, 'x/s/t': 'n\n', 'x/n': 'n\n'}, {'y/a': x, 'y/b': y, 'y/s': 'f\n'}), ({'m': 'm\n', 'x/a': x}, {'x/a': x, 'x/m/t': 't\n', 'x/n': 'n\n'}, {'a': x}),
                                              ({'x/t/c': x}, {'x/t': y}, {'a/t/c': x}), ({'x/b': x, 'r': y}, {'x/b': x, 'x/t': y}, {'a/b': x, 'a/t/c': 'c\n', 'r': y + '1\n'}),
                                              ({'m/a/z': x, 't/c': y}, {'t/R/a': '1\n2\n', 't/R/z': x, 't/n': 'n\n'}, {'m/a/a': '1\n3\n', 'u/b/c': y})) for c in ((b, o, t, cf), (b, t, o, cf))],
        # A folder at the place to which a file would follow, in one tree or more.
        *[c for cf in ([], on) for b, o, t in (({'t/q': z}, {'t/q': z}, {}), ({'t/q': z}, {}, {}), ({}, {'t/q': z}, {}), ({'t/q': z}, {'t/q': z + '1\n', 't/n': 'n\n'}, {}), ({'t': z}, {'t/q': z}, {}))
          for x1, x2 in [({'a': x, 'b': y, **o}, {'m/a': x, 'm/b': y, 'm/t': 'new\n', **t})] for c in (({'m/a': x, 'm/b': y, **b}, x1, x2, cf), ({'m/a': x, 'm/b': y, **b}, x2, x1, cf))],
        # Which attributes tell how to normalise.
        *[tuple({'a': x + n, **({'.gitattributes': v} if v else {})} for n, v in zip(('', '1\n', '2\n'), a)) + ([('merge.renormalize', 'true')],) for a in attributes],
    ]
    for n, (*trees, cfg) in enumerate(cases):
        d = fresh('shapes')
        run(['git', 'init', '-q', '-b', 'main', d])
        for k, v in cfg:
            run(['git', 'config', k, v], d)
        out = []
        for i, t in enumerate(trees):
            out.append('commit refs/heads/c%d\nmark :%d\ncommitter a <a> %d +0000\ndata 1\nx\n%sdeleteall\nM 100644 inline k\ndata 1\nk\n' % (i, i + 1, 1700000000 + i, 'from :1\n' if i else ''))
            out += ['M %s inline %s\ndata %d\n%s\n' % (*(('100644', v) if isinstance(v, str) else v)[:1], q, len(v), v) for q, v in t.items()]
        run(['git', 'fast-import', '--quiet', '--force'], d, ''.join(out).encode())
        g, m = run(['git', 'merge-tree', '--write-tree', '--messages', 'c1', 'c2'], d), run([BGIT, 'merge-tree', '--write-tree', '--messages', 'c1', 'c2'], d)
        check('shapes', alike(g, m), f'{n}: {cfg}', show(g[1], m[1]), g[2], m[2])


# ---- options ----
def options(count):
    for seed in range(SEED, SEED + count):
        d = fresh('options')
        r = random.Random(seed)
        n = history(r, d)
        run(['git', 'checkout', '-q', '-f', 'c0'], d)
        for _ in range(12):
            a = ['merge-tree', '--write-tree']
            for o in (['-z'], ['--name-only'], ['--messages'], ['--no-messages'], ['--allow-unrelated-histories'], ['-X', 'ours'], ['-X', 'theirs'], ['-X', 'find-renames=80%'], ['-Xrename-threshold=20'], ['--merge-base', 'c%d' % r.randrange(n)]):
                if r.random() < .25:
                    a += o
            a += ['c%d' % r.randrange(n), 'c%d' % r.randrange(n)]
            g, m = run(['git'] + a, d), run([BGIT] + a, d)
            if g[0] < 0:
                continue
            check('options', g == m, f'seed {seed} {a}', show(g[1] + g[2], m[1] + m[2]), g[0], m[0])
    d = fresh('options')
    run(['git', 'init', '-q', d])
    for n, t in (('a', 'x\ny\n'), ('b', 'x\n'), ('c', 'x\nz\n'), ('n', 'x\0'), ('e', '')):
        with open(f'{d}/{n}', 'w') as f:
            f.write(t)
    for a in (['a', 'b', 'c'], ['-p', 'a', 'b', 'c'], ['-L', 'X', '-p', 'a', 'b', 'c'], ['-L', 'X', '-L', 'Y', '-L', 'Z', '--diff3', '-p', 'a', 'b', 'c'], ['--marker-size=3', '-p', 'a', 'b', 'c'],
              ['-q', 'a', 'b', 'n'], ['a', 'b', 'n'], ['a', 'gone', 'c'], ['-p', 'e', 'e', 'c'], ['--union', 'a', 'b', 'c'], ['--ours', '-p', 'a', 'b', 'c']):
        res = []
        for prog in ('git', BGIT):
            with open(d + '/a', 'w') as f:
                f.write('x\ny\n')
            res.append(run([prog, 'merge-file'] + a, d) + (open(d + '/a').read(),))
        check('options', res[0] == res[1], f'merge-file {a}', *res)


# ---- git.git ----
def gitgit(count):
    d = T + '/gg.git'
    shutil.rmtree(d, ignore_errors=True)
    run(['git', 'clone', '-q', '--bare', '--shared', GITGIT, d])
    pairs = [l.split()[1:3] for l in run(['git', 'rev-list', '--min-parents=2', '--max-parents=2', '--parents', 'HEAD'], d)[1].splitlines()][:count]
    for i in range(0, len(pairs), 1000):
        part = pairs[i:i + 1000]
        data = b''.join(b'%s %s\n' % tuple(p) for p in part)
        g, m = run(['git', 'merge-tree', '--allow-unrelated-histories', '--stdin'], d, data, limit=3600), run([BIN, '-C', d, 'tree'], d, data, limit=3600)
        if ordered(g) == ordered(m):
            passed['gitgit'] = passed.get('gitgit', 0) + len(part)
        else:
            check('gitgit', False, f'merges {i}..', show(g[1], m[1]), m[2])
    shutil.rmtree(d, ignore_errors=True)


# ---- commands ----
def without_help(text):
    """A todo list without the explanations of the commands: programs do not read them, and those of bgit are its own. They are the one long run of comments; `# Rebase ...` at its start stays, as do all other comments."""
    v = text.split(b'\n')
    at = 0
    while at < len(v):
        n = at
        while n < len(v) and v[n][:1] in (b'', b'#'):
            n += 1
        if n - at > 15:
            return b'\n'.join(v[:at] + [l for l in v[at:n] if l.startswith(b'# Rebase ')] + [b'<help>'] + v[n:])
        at = n + 1
    return text


def snap(d):
    """Everything a command may change."""
    o = {'status': run(['git', 'status', '--porcelain=v1', '-uall'], d)[1], 'index': run(['git', 'ls-files', '-s'], d)[1], 'refs': run(['git', 'for-each-ref'], d)[1], 'head': open(d + '/.git/HEAD').read()}
    g = d + '/.git'
    for r, ds, fs in os.walk(d):
        ds.sort()
        if r == g:
            ds[:] = [x for x in ds if x in ('sequencer', 'rebase-merge', 'logs', 'rr-cache')]
        if r.startswith(g + '/') and '/logs' not in r:
            o['dir ' + os.path.relpath(r, d)] = 1
        for f in fs:
            p = os.path.join(r, f)
            k = os.path.relpath(p, d)
            if k.endswith('.git/index') or k in ( '.git/HEAD', '.git/COMMIT_EDITMSG', '.git/config', '.git/description'):
                continue
            if k == '.git/packed-refs' and all(l[:1] == b'#' for l in open(p, 'rb')):
                continue  # git makes an empty one when it deletes refs
            o[k] = 'link ' + os.readlink(p) if os.path.islink(p) else open(p, 'rb').read().replace(d.encode() + b"'", b"<D>'") + (b' x' if os.stat(p).st_mode & 0o100 else b'')
            if k in ('.git/rebase-merge/git-rebase-todo', '.git/rebase-merge/git-rebase-todo.backup', '.git/seen'):
                o[k] = without_help(o[k])
    return o


def differences(a, b):
    f = lambda v: v[-500:] if isinstance(v, bytes) else v
    return ['%s:\n   git  %r\n   bgit %r' % (k, f(a.get(k)), f(b.get(k))) for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]


def same_output(g, u, dg, du):
    out = []
    if g[0] != u[0]:
        out.append(f'status {g[0]} {u[0]}')
    if b'erge base' in g[2] and b'[' in g[2] and g[2].count(b' ', g[2].index(b'['), g[2].index(b']')) > 1:
        # With more than two good commits git has overwritten the name of the merge base before it prints it.
        g, u = [(x[0], x[1], re.sub(rb'(commit is|the merge base|been fixed) between \w+ and( \w+)?|The merge base \w+', b'', x[2])) for x in (g, u)]
    # `git apply` below `stash push -S` warns about blanks at line ends.
    g = (g[0], g[1], re.sub(rb"(?m)^<stdin>:\d+: .*\n.*\n|^warning: (\d+ lines? adds?|squelched) .*\n|^warning: unable to access '.*gitattributes': .*\n|^error: '.*' appears as both a file and as a directory\n", b'', g[2]))
    g, u = ((x[0], x[1], re.sub(rb'Cannot merge binary files: .*', b'', x[2])) for x in (g, u))
    for k, n in ((1, 'output'), (2, 'errors')):
        a, b = g[k].replace(dg.encode(), b'<D>'), u[k].replace(du.encode(), b'<D>')
        if a != b:
            out.append(f'{n}:\n{show(a, b)}')
    return out


SETUP = r'''git init -q -b main . && printf 'a\nb\nc\nd\ne\nf\ng\n' >f && printf 'x\n' >g && git add . && git commit -qm base
git checkout -q -b topic; sed -i s/b/B/ f; git commit -qam "topic one"; echo new >n; git add n; git commit -qm "topic two

body text"; sed -i s/g/G/ f; git commit -qam "topic three"
git checkout -q main; sed -i s/b/bb/ f; git commit -qam "main one"; echo y >>g; git commit -qam "main two"
git branch side main~1; git checkout -q side; echo s >s; git add s; git commit -qm side1; echo s2 >>s; git commit -qam side2; git checkout -q main
'''
FIX = '!echo resolved >f; git add f'
TODO = lambda s, **k: dict(GIT_SEQUENCE_EDITOR='sed -i "%s"' % s, **k)
EMPTY = """git checkout -q topic~3; for x in 'em:' 'so:Signed-off-by: C O Mitter <c@x>\\n' 'cm:# only\\n'; do git branch ${x%%:*} $(printf "${x#*:}" | git commit-tree side^{tree} -p HEAD); done
echo a >a; git add a; git commit -qm a;"""
STEPS = [
    # The sign-off goes before comments and an old list of conflicts at the end. A pick takes any message, also none.
    *(([x], "printf 'a\\n' >.git/n; printf 'a\\n\\n' >.git/q;") for x in ('merge --no-commit -F .git/n side', 'merge --no-commit -F .git/q side', 'merge --no-commit --log -F .git/n side', 'merge -F .git/n topic', 'merge --no-ff -F .git/q side')),
    *(([x], ': >.git/e;') for x in ('merge --no-ff -F .git/e side', 'merge --no-commit -F .git/e side', 'merge -F .git/e topic', 'merge --no-ff --signoff -F .git/e side')),
    *(([x], "printf 't\\n\\nbody\\n\\n# a comment\\n\\nConflicts:\\n\\tf\\n' >.git/m;") for x in ('merge --signoff --no-ff --no-edit -F .git/m side', 'merge --signoff --no-commit -F .git/m side')),
    *(([x, 'cherry-pick --abort'], EMPTY) for x in ('cherry-pick em', 'cherry-pick -s em', 'cherry-pick -s so', 'cherry-pick -x -s em', 'cherry-pick -e em', 'cherry-pick --cleanup=strip cm', 'cherry-pick -s em so topic~2')),
    (['merge -m text k', 'merge -m text topic~3'], 'git branch k $(git commit-tree side^{tree} -p main -m k);'), (['cherry-pick main', 'revert --no-edit gone'], 'git branch gone $(git commit-tree main~1^{tree} -p main -m gone);'),
    (['cherry-pick topic~2 topic~1', '!git add f; git commit -qm x', 'revert --no-edit main~1'],),
    # What earlier commands have left: a text stays above the conflicts of --squash; other merges clear it away.
    (['merge --squash topic'], 'echo old >.git/MERGE_MSG;'), (['merge --squash topic'], 'printf old >.git/MERGE_MSG;'), (['merge --squash side'], 'echo old >.git/MERGE_MSG;'),
    *(([x], 'git branch k $(git commit-tree side^{tree} -p main -m k); for f in MERGE_MSG AUTO_MERGE MERGE_MODE; do echo old >.git/$f; done; : >.git/MERGE_RR;') for x in ('merge k', 'merge --squash k', 'merge side', 'merge topic~3')),
    (['merge topic main', 'merge --abort', 'merge main side~1 side'],), (['merge topic topic', 'merge --abort', 'merge main'],), (['cherry-pick -n topic~2', 'cherry-pick -n topic', 'revert -n topic'], 'git config merge.conflictStyle merge;'),
    (['cherry-pick -m 1 root', 'cherry-pick --abort', 'revert --no-edit -m 2 root'], 'git tag root $(git rev-list --max-parents=0 main);'), (['cherry-pick odd', 'cherry-pick --abort', 'cherry-pick -x odd'], "t=$(git rev-parse topic~2^{tree}); git branch odd $(printf 'odd  one\\n\\n\\n# x\\nno end' | git commit-tree $t -p topic~3); git config commit.cleanup strip;"),
    (['cherry-pick topic~2 mm', '!git checkout -q -f topic~2 f; git add f', 'cherry-pick --continue'], 'git checkout -q -b mm main~1; git merge -q --no-ff --no-edit side; git checkout -q main;'),
    (['merge side~1', 'merge side'],), (['merge --ff-only main', 'merge -q side', 'merge side'],), (['merge side~1 --no-ff'],), (['merge -m msg side', 'merge side'],),
    (['merge topic', 'merge topic', FIX, 'merge --continue'],), (['merge topic', 'merge --abort'],), (['merge topic', 'merge --quit'],), (['merge --abort'],), (['merge --continue'],),
    (['merge --squash side'],), (['merge --squash topic'],), (['merge --no-commit side', 'merge --continue'],), (['merge --ff-only topic'],), (['merge topic~2'],), (['merge topic^^^ --no-ff'],),
    (['!echo z >>g', 'merge side'],), (['!echo z >n', 'merge topic'],), (['merge v1'], 'git tag -a -m "tag text" v1 side'), (['merge -X ours topic'],), (['merge -n side'],),
    (['merge --signoff side'],), (['merge nothing'],), (['merge -'], 'git checkout -q side; git checkout -q main'),
    (['merge other', 'merge --allow-unrelated-histories other'], 'git checkout -q --orphan other; git commit -qm other; git checkout -q main'),
    (['cherry-pick side'],), (['cherry-pick -x side'],), (['cherry-pick -s side~1'],), (['cherry-pick -n side~1'],), (['cherry-pick --ff side'],), (['cherry-pick --ff side'], 'git reset -q --hard side~1'),
    (['cherry-pick topic~2', FIX, 'cherry-pick --continue'],), (['cherry-pick topic~2', 'cherry-pick --abort'],), (['cherry-pick topic~2', 'cherry-pick --skip'],), (['cherry-pick topic~2', 'cherry-pick --quit'],),
    (['cherry-pick topic~3..topic', 'cherry-pick topic', FIX, 'cherry-pick --continue'],), (['cherry-pick side~2..side topic~3..topic', FIX, 'cherry-pick --continue'],),
    (['cherry-pick -x side~1 topic~2 side', 'cherry-pick --skip'],), (['cherry-pick side~1 topic~2 side', 'cherry-pick --abort'],),
    (['cherry-pick side~1 topic~2 side', FIX + '; git commit -qm mine', 'cherry-pick --skip', 'cherry-pick --continue'],), (['cherry-pick side~1 topic~2 side', FIX + '; git commit -qm mine', 'cherry-pick --abort'],),
    (['cherry-pick -X theirs --allow-empty topic~3..topic'],), (['cherry-pick side~1 topic~2 side', 'cherry-pick --quit', 'cherry-pick --continue'],), (['cherry-pick main~1', 'cherry-pick --skip'],),
    (['cherry-pick --allow-empty --keep-redundant-commits main~1'],), (['cherry-pick nothing'],), (['cherry-pick --continue'],), (['cherry-pick --abort'],), (['cherry-pick --skip'],),
    (['revert main'],), (['revert --no-edit main~1 main', 'revert --no-edit HEAD', 'revert --no-edit HEAD', 'revert --no-edit HEAD'],), (['revert -n main'],), (['revert --no-edit main~2..main'],),
    (['revert --no-edit topic~2', FIX, 'revert --continue'],), (['revert topic~2', 'revert --abort'],), (['revert main', 'revert -m 1 main'], 'git merge -q side~1 --no-ff -m M'),
    (['cherry-pick -m 1 mm', 'cherry-pick -m 3 mm'], 'git checkout -q -b mm side; git merge -q --no-ff -m M main; git checkout -q main'), (['!echo q >>g; git add g', 'cherry-pick side'],),
    (['rebase mm tt', 'rebase --continue'], 'git checkout -q -b tt main~2; seq 1 30 >R; seq 1 99 >G; mkdir k; echo k >k/k; git add .; git commit -qm more; git branch mm; sed -i s/^3$/three/ R; git commit -qam t1; git mv G H; git commit -qm t2; git checkout -q mm; git mv R k/x; sed -i s/^9$/nine/ G; git commit -qam m1'),
    (['rebase side'],), (['rebase main topic', 'rebase --abort'],), (['rebase main topic', FIX, 'rebase --continue', FIX, 'rebase --continue'],), (['rebase main topic', 'rebase --continue', 'rebase side'],),
    (['rebase main topic', 'rebase --skip'],), (['rebase main topic', 'rebase --quit'],), (['rebase main~1', 'rebase main~1 side'],), (['rebase --onto main topic~2 topic'],), (['rebase -f main~2'],), (['rebase --root'],),
    (['rebase --onto side --root'],), (['rebase --exec true main~2'],), (['!echo z >>g', 'rebase side'],), (['!git checkout -q --detach', 'rebase side'],), (['rebase --signoff side'],), (['rebase --keep-base side'],),
    (['rebase topic'], 'git cherry-pick topic~1'), (['rebase --reapply-cherry-picks topic'], 'git cherry-pick topic~1'), (['rebase side'], 'git commit -q --allow-empty -m emp'), (['rebase --stat side'],),
    (['rebase'], 'git branch -q -u side'), (['rebase -X ours main topic'],), (['rebase --continue'],), (['rebase --abort'],),
    ([('rebase -i --autosquash main~2', {})], 'echo 1 >>g; git commit -qam "fixup! main one"; echo 2 >>g; git commit -qam "squash! main two"; echo 3 >>s3; git add s3; git commit -qm "fixup! main two"'),
    ([('rebase -i main~2', TODO('1s/pick/edit/;2s/pick/squash/')), '!echo ed >>n2; git add n2', 'rebase --continue'],),
    ([('rebase -i main~2', TODO('1s/pick/reword/;2s/pick/drop/', GIT_EDITOR='sed -i "1s/^/RE /"'))],),
    ([('rebase -i main~2', TODO('1a break')), ('rebase --edit-todo', TODO('')), 'rebase --continue'],),
    ([('rebase -i main~2', TODO('1i exec false')), 'rebase --continue'],), ([('rebase -i main~2', TODO('1s/pick/blah/')), 'rebase --abort'],), ([('rebase -i main~2', TODO('d'))],),
    ([('rebase -i main~2', TODO('2s/pick/fixup/'))],), ([('rebase -i topic~3 topic', TODO('1s/pick/edit/;2,3s/pick/squash/')), 'rebase --continue'],),
    ([('rebase -i main topic', TODO('2,3s/pick/fixup/')), 'rebase --skip', 'rebase --continue'],),
]


def another_step(g, u, a, b, x1, x2):
    """Which commit to test when the best one was skipped is left open by git's documentation, and bgit has a rule of its own (see NOTES.md). So its choice
    may differ there, and only there. Returns what is wrong with it; afterwards bgit's repository is where git's is, so that the next answers can be compared."""
    step = re.compile(rb'\ABisecting: (-?\d+) revisions? (left to test after this \(roughly \d+ steps?\))\n\[(\w{40})\] [^\n]*\n\Z')
    m1, m2 = step.match(g[1]), step.match(u[1])
    refs = dict(l.decode().split(' ')[::-1] for l in run(['git', 'for-each-ref', '--format=%(objectname) %(refname)', 'refs/bisect'], b)[1].splitlines())
    skipped = [v for k, v in refs.items() if '/skip-' in k]
    if not (m1 and m2 and skipped and m1[3] != m2[3] and g[0] == u[0] == 0):
        return ['not a choice after `skip`']
    log = [l for l in open(b + '/.git/BISECT_LOG').read().split('\n') if l.startswith('git bisect start')][0]
    names = shlex.split(open(b + '/.git/BISECT_NAMES').read())
    names = ['--'] + [x for x in names if x != '--'] if names else []
    bad = [v for k, v in refs.items() if not re.search('/(skip|good|old|fine)-', k)]
    good = ['^' + v for k, v in refs.items() if re.search('/(good|old|fine)-', k)]
    listed = lambda x: run(['git', 'rev-list'] + ['--first-parent'] * ('--first-parent' in log) + [x] + good + names, b)[1].decode().split()
    all_ = listed(bad[0])
    value = lambda x: min(len(listed(x)), len(all_) - len(listed(x)))
    out, mine = [], m2[3].decode()
    if len(bad) != 1 or mine not in all_ or mine in skipped:
        out.append(f'{mine} is not one to test')
    if (m1[1], m1[2]) != (m2[1], m2[2]):
        out.append(f'other numbers: {m1[0]} {m2[0]}')
    if max(map(value, [x for x in skipped if x in all_] or [mine])) < max(value(x) for x in all_ if x not in skipped):
        out.append('the best commit was not skipped')
    head = '.git/BISECT_HEAD' if '--no-checkout' in log else 'head'
    for x, d, id_ in ((x1, a, m1[3]), (x2, b, m2[3])):
        if x.get(head, b'').strip() not in (id_, id_.decode()) or x['.git/BISECT_EXPECTED_REV'].strip() != id_ or head == 'head' and run(['git', 'diff', '--quiet', id_.decode(), '--'], d)[0] != run(['git', 'diff', '--quiet', 'HEAD', '--'], d)[0]:
            out.append(f'{d} is not at {id_}')
    if x1['.git/BISECT_LOG'] != x2['.git/BISECT_LOG'] or x1['refs'] != x2['refs'] or g[2] != u[2] and head != 'head':
        out.append('log, refs or messages differ')
    shutil.rmtree(b)
    shutil.copytree(a, b, symlinks=True)
    run(['git', 'update-index', '-q', '--refresh'], b)
    return out


def nonsense(args, g, u, x2):
    """The bad commit is called good as well. If there are other good commits farther back, git no longer sees that they are ancestors and says so; bgit does."""
    m = re.match(rb'(\w{40}) was both \w+ and \w+\n\Z', u[1])
    if not m or g[0] != 1 or u[0] != 1 or b'revs are not ancestors of the' not in g[2] or u[2]:
        return False
    if args[0] == 'start':  # that leaves no refs
        revs = [x for x in ' '.join(args).split(' -- ')[0].split(' ')[1:] if x[:2] != '--']
        return revs[0] in revs[1:]
    return re.search(r'refs/bisect/(good|fine|old)-' + m[1].decode(), x2['refs'].decode())


def same_end(g, u, x1, x2):
    """`bisect run` with skipped commits: other steps on the way, but the same result."""
    end = lambda x: (x['.git/BISECT_LOG'] + b'# only skipped').split(b'# only skipped')[1]
    return b'# skip: ' in x2['.git/BISECT_LOG'] and g[0] == u[0] and g[2] == u[2] and end(x1) and end(x1) == end(x2)


def steps(name='steps', all_=STEPS):
    for i, x in enumerate(all_):
        a, b = fresh('steps/git'), fresh('steps/bgit')
        for d in (a, b):
            subprocess.run(SETUP + (x[1] if len(x) > 1 else ''), shell=True, cwd=d, env=ENV, capture_output=True)
        for c in x[0]:
            c, env = c if isinstance(c, tuple) else (c, {})
            if c[0] == '!':
                for d in (a, b):
                    subprocess.run(c[1:], shell=True, cwd=d, env=ENV, capture_output=True)
                continue
            g, u = run(['git'] + c.split(' '), a, env=env), run([BGIT] + c.split(' '), b, env=env)
            x1, x2 = snap(a), snap(b)
            if name == 'octopus':
                # git's labels are the names of its temporary files; and it puts local changes away and brings them back, which leaves traces.
                for y in (x1, x2):
                    for k in y:
                        if isinstance(y[k], bytes) and not k.startswith('.git'):
                            y[k] = re.sub(rb'(?m)^([<>]{7}) .*', rb'\1', y[k])
                    if g[0] == 2:
                        y.pop('.git/AUTO_MERGE', 0), y.pop('.git/logs/HEAD', 0)
            e = same_output(g, u, a, b) + differences(x1, x2)
            if e and name == 'bisect' and nonsense(c.split(' ')[1:], g, u, x2):
                if os.path.exists(b + '/.git/BISECT_ANCESTORS_OK'):
                    os.remove(b + '/.git/BISECT_ANCESTORS_OK')
                e = differences(x1, {k: v for k, v in x2.items() if k != '.git/BISECT_ANCESTORS_OK'})
            if e and name == 'bisect' and c.startswith('bisect run') and same_end(g, u, x1, x2):
                check(name, True)
                break
            if e and name == 'bisect' and g[1] != u[1] and not c.startswith('bisect run'):
                e = another_step(g, u, a, b, x1, x2) and e
            if not check(name, not e, f'{i}: {x[0]} at {c}', *e):
                break


def order():
    """Output and errors in one file come in the order in which git writes them."""
    gone = 'git branch gone $(git commit-tree main~1^{tree} -p main -m gone);'
    for x, setup in ((['cherry-pick main~1', 'cherry-pick --continue', 'revert --no-edit gone'], gone), (['cherry-pick topic~3 main~1 topic', 'cherry-pick --skip'], ''), (['rebase main topic', FIX, 'rebase --continue'], ''),
                     (['rebase -x true -x false main~1', 'rebase --continue'], ''), (['merge --autostash topic', 'merge --abort'], 'echo z >>g;'), (['merge --no-ff side'], ''), (['revert --no-edit topic'], '')):
        ds = fresh('order/git'), fresh('order/bgit')
        for d in ds:
            subprocess.run(SETUP + setup, shell=True, cwd=d, env=ENV, capture_output=True)
        for c in x:
            if c[0] == '!':
                for d in ds:
                    subprocess.run(c[1:], shell=True, cwd=d, env=ENV, capture_output=True)
                continue
            g, u = (subprocess.run([b] + c.split(' '), cwd=d, env=ENV, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout for b, d in (('git', ds[0]), (BGIT, ds[1])))
            if not check('order', g == u, f'{x} at {c}', show(g, u)):
                break


AUTOSTASH = [
    # The changes do not fit any more, with rerere at work: nothing may be left of that.
    (['merge --autostash k'], 'git config rerere.enabled true; git checkout -q -b k; sed -i s/x/kk/ g; git commit -qam k; git checkout -q main; sed -i s/x/ww/ g; git add g;'), (['merge --autostash --no-ff k'], 'git config rerere.enabled true; git checkout -q -b k; sed -i s/x/kk/ g; git commit -qam k; git checkout -q main; sed -i s/x/ww/ g; git add g;'), (['merge --autostash --squash k'], 'git config rerere.enabled true; git checkout -q -b k; sed -i s/x/kk/ g; git commit -qam k; git checkout -q main; sed -i s/x/ww/ g; git add g;'),
    (['merge --autostash topic'],), (['merge --autostash --squash side'],),
    (['!echo z >>g', 'merge --autostash topic', FIX, 'stash', 'stash list'],),
    (['!echo z >>g', 'merge --autostash side~1', 'merge --autostash side'],), (['!echo z >>g; git add g; echo y >>g', 'merge --autostash side'],), (['!echo z >>g', 'merge --autostash --no-ff side'],), (['merge --autostash side'],),
    (['!echo z >s; git add s', 'merge --autostash side'],), (['!echo z >>g', 'merge --autostash topic', 'merge --abort'],), (['!echo z >>g', 'merge --autostash topic', 'merge --quit', 'stash list'],), (['!echo z >>g', 'merge --autostash topic', FIX, 'merge --continue'],),
    (['!echo z >>f', 'merge --autostash topic', FIX, 'merge --continue', 'stash list'],), (['!echo z >>g', 'merge --squash side', 'merge --autostash --squash side'],), (['!echo z >>g', 'merge --no-commit side', 'merge --continue'], 'git config merge.autostash true'),
    (['!echo z >>g; echo u >s', 'merge --autostash side'],), (['!git reset -q --hard main~2; echo z >>g; echo u >s', 'merge --autostash side'],), (['!echo z >>g', 'merge --autostash --ff-only topic'],), (['!echo z >>g', 'merge --autostash main'],),
    (['!echo z >>g', 'rebase --autostash side'],), (['!echo z >>g; git add g', 'rebase side'], 'git config rebase.autostash true'), (['!echo z >>f', 'rebase --autostash main topic', 'rebase --abort'],), (['!echo z >>g', 'rebase --autostash main topic', 'rebase --quit', 'stash list'],),
    (['!echo z >>g', 'rebase --autostash main topic', FIX, 'rebase --continue', FIX, 'rebase --continue'],), (['!echo z >>f', 'rebase --autostash topic~3 topic'],), (['!echo z >>g', 'rebase --autostash main~1'],), (['!echo z >>g', ('rebase -i --autostash main~2', TODO('d'))],),
    (['!echo z >>g', 'rebase --autostash nothing'],), (['rebase --autostash side'],), (['!git checkout -q topic; echo z >>f', 'rebase --autostash --onto main topic~1', 'stash list'],), (['!echo z >>f; echo q >>g', 'rebase --autostash side main'],),
]
MANY = 'git branch far main~2; git checkout -q far; echo q >q; git add q; git commit -qm far1; git checkout -q -b low main~2; echo l >l; echo 2 >>g; git add l g; git commit -qm low1; git checkout -q main;'
OCTOPUS = [
    (['merge far d3'], MANY + 'git checkout -q -b top main~2; mkdir b; echo 1 >b/a; echo 1 >b/c; git add b; git commit -qm top; git checkout -q -b d3; git rm -qr b; echo b >b; git add b; git commit -qm d3; git checkout -q -b m1 top; echo 2 >>b/a; git commit -qam m1;'),
    (['merge side far'], MANY), (['merge side far low'], MANY), (['merge low side far'], MANY), (['merge side topic'], MANY), (['merge topic side'], MANY), (['merge side side~1 far'], MANY), (['merge side main~1'], MANY), (['merge main~1 main~2'], MANY),
    (['merge --squash side far'], MANY), (['merge --no-commit side far', 'merge --continue'], MANY), (['merge -m msg side far'], MANY), (['merge --ff-only side far'], MANY), (['!git reset -q --hard main~2', 'merge side far'], MANY), (['!git reset -q --hard main~2', 'merge --no-ff side far'], MANY),
    (['!echo z >>g; git add g', 'merge side far'], MANY), (['!echo z >>g', 'merge --autostash side far'], MANY), (['merge side v1 far~0'], MANY + 'git tag -a -m "tag text" v1 low~0;'), (['merge v1 v2'], MANY + 'git tag -a -m "tag text" v1 side; git tag -a -m "other text" v2 far;'),
    (['merge -s octopus side far'], MANY), (['merge -s ours side'], MANY), (['merge -s ours side far'], MANY), (['merge side nothing'], MANY), (['merge side far~1^{tree}'], MANY), (['merge --log side far low'], MANY), (['merge side far --no-log'], MANY + 'git config merge.log 1;'),
    (['merge side chg'], MANY + 'git checkout -q -b chg main~2; chmod +x g; git rm -q f; git commit -qam chg; git checkout -q main;'), (['merge side d1'], MANY + 'git checkout -q -b d1 main~2; git rm -q g; mkdir g; echo x >g/x; git add g; git commit -qam d1; git checkout -q main;'),
    (['merge side d2'], MANY + 'git checkout -q -b d2 main~2; git rm -q f; mkdir f; echo x >f/x; git add f; git commit -qam d2; git checkout -q main;'), (['merge side bb'], MANY + 'git hash-object -w /dev/null; git checkout -q -b bb main~2; echo s >s; chmod +x s; git add s; git commit -qam bb; git checkout -q main;'),
]
LOG = 'git branch feature side; git config branch.feature.description "what it is\nfor";'
TITLES = [
    (['merge --log topic~1 -X ours'],), (['merge --log=1 topic -X theirs'],), (['merge --log -m text side'],), (['merge side'], 'git config merge.log true'), (['merge side'], 'git config merge.log 1'), (['merge --no-log side'], 'git config merge.log 1'),
    (['merge --log feature'], LOG + 'git config merge.branchdesc true'), (['!git checkout -q -b new', 'merge side'],), (['!git checkout -q -b new', 'merge --into-name main side'],), (['!git checkout -q -b new', 'merge side'], 'git config merge.suppressDest "n*"'),
    (['merge refs/heads/side'],), (['merge heads/side'],), (['merge origin/side'], 'git update-ref refs/remotes/origin/side side'), (['merge', 'merge'], 'git branch -q -u side'), (['merge'],), (['merge --log v1'], 'git tag -a -m "tag text" v1 side'),
    (['merge FETCH_HEAD'], 'git fetch -q . side'), (['merge FETCH_HEAD'], 'git fetch -q . side topic~3'), (['merge FETCH_HEAD'], MANY + 'git fetch -q . side far tag v1; git tag -a -m t v1 far; git fetch -q . side far v1'), (['merge FETCH_HEAD'], 'git fetch -q ./.git HEAD side'), (['merge FETCH_HEAD'],),
    (['fmt-merge-msg -F .git/FETCH_HEAD', 'fmt-merge-msg --log -F .git/FETCH_HEAD', 'fmt-merge-msg --log=1 -m text -F .git/FETCH_HEAD', 'fmt-merge-msg --into-name x -F .git/FETCH_HEAD'], MANY + 'git tag -a -m t v1 far; git fetch -q . side low v1'),
    (['fmt-merge-msg --log -F .git/FETCH_HEAD'], 'git checkout -q side; for p in ann bob ann cy; do echo $p >>s; GIT_AUTHOR_NAME=$p git commit -qam "by $p"; done; git checkout -q main; git fetch -q . side'),
    # Lines that name their repository or not, twice the same one, two tags, a description, names of committers, and lines that mean nothing.
    (['fmt-merge-msg -F l', 'fmt-merge-msg --log=1 -F l', 'fmt-merge-msg --log -m "text\n\n" -F l', 'fmt-merge-msg --into-name main -F l'], MANY + 'git tag -a -m one t1 side; git tag -a -m "" t2 far; for x in "side:branch \'side\' of /x" "far:tag \'q\' of /x" "low:/x" "low:/y" "t1:tag \'t1\' of ." "t2:tag \'t2\' of ." "far:\'odd\' of /x" "side:branch \'side\'"; do printf "%s\t\t%s\n" $(git rev-parse ${x%%:*}) "${x#*:}"; done >l'),
    (['-c core.bare=true fmt-merge-msg --log -F l'], 'printf "%s\t\tbranch \'side\' of .\n" $(git rev-parse side) >l'),
    (['fmt-merge-msg --log -F l'], LOG + 'git config merge.branchdesc true; printf "%s\t\tbranch \'feature\' of .\n" $(git rev-parse feature) >l'),
    (['fmt-merge-msg --log=3 -F l', 'fmt-merge-msg --log=9 -F l'], 'git checkout -q side; for p in ann bob cy bob; do echo $p >>s; GIT_AUTHOR_NAME=$p GIT_COMMITTER_NAME=by-$p git commit -qam "by $p"; done; GIT_COMMITTER_NAME=joiner git merge -q --no-ff -m j topic; git checkout -q main; printf "%s\t\tbranch \'side\' of .\n" $(git rev-parse side) >l'),
    (['fmt-merge-msg -F l', 'fmt-merge-msg -F m', 'fmt-merge-msg -F n', 'fmt-merge-msg -F o'], 'i=$(git rev-parse side); printf "$i\n" >l; printf "$i\tx\ty\n" >m; printf "$i\t\tbranch \'side\'\n\n" >n; printf "$i\tnot-for-merge\tbranch \'side\'\n" >o'),
]
ATTR = "printf 'f merge=mine\n' >.gitattributes; git add .gitattributes; git commit -qm attr; git config merge.mine.name 'my own';"
RENORM = "git checkout -q main; git checkout -q -b lf main~2; printf '* text=auto\n' >.gitattributes; git add .gitattributes; git commit -qm attr; printf 'a\\r\\nb\\r\\nc\\r\\n' >w; git -c core.autocrlf=false add w; git commit -qm w; git checkout -q -b one; printf 'a\nB\nc\n' >w; git add w; git commit -qm lines; git checkout -q -f lf; rm .gitattributes; printf 'a\\r\\nb\\r\\nc\\r\\nd\\r\\n' >w; git rm -q --cached .gitattributes; git add w; git commit -qm more; git checkout -q -f one;"
DRIVERS = [
    (['merge topic'], ATTR + "git config merge.mine.driver 'cat %A %B >x.tmp; mv x.tmp %A; echo said %P %L; echo loud >&2'"), (['merge topic', FIX, 'merge --continue'], ATTR + "git config merge.mine.driver 'echo mine >>%A; exit 1'"), (['merge topic'], ATTR + "git config merge.mine.driver 'exit 200'"),
    (['merge topic'], ATTR), (['merge topic'], ATTR + "git config merge.mine.driver ''"), (['merge topic'], ATTR + "git config merge.mine.driver 'head -n 1 %O >>%A; echo 100%%%% %z >>%A'"), (['cherry-pick topic~2', 'cherry-pick topic'], ATTR + "git config merge.mine.driver 'cp %B %A'"),
    (['rebase main topic'], ATTR + "git config merge.mine.driver 'cp %B %A; echo ran'"), (['merge topic'], "git config merge.default mine; git config merge.mine.driver 'cp %B %A'"), (['merge-tree --write-tree main topic'], ATTR + "git config merge.mine.driver 'cp %B %A; echo ran'"),
    (['merge lf'], RENORM), (['merge -X renormalize lf'], RENORM), (['merge lf'], RENORM + 'git config merge.renormalize true'), (['merge -X no-renormalize lf'], RENORM + 'git config merge.renormalize true'),
] + [(['merge -X %s blank' % x], "git checkout -q -b blank main~2; sed -i 's/$/ /; s/d/d  d/; s/e/E/' f; git commit -qam blank; git checkout -q main; sed -i 's/d/d d/; s/f/F /' f; git commit -qam ours") for x in ('ours', 'ignore-space-change', 'ignore-all-space', 'ignore-space-at-eol', 'ignore-cr-at-eol')]
HOOKS = r"""mkdir -p .git/hooks; for h in pre-merge-commit commit-msg prepare-commit-msg post-merge post-rewrite pre-rebase post-commit pre-commit post-checkout; do
cat >.git/hooks/$h <<'E'
#!/bin/sh
n=${0##*/}
echo "$n $* [$GIT_INDEX_FILE|$GIT_EDITOR|$GIT_AUTHOR_NAME]" >>.git/hooklog
cat >>.git/hooklog
echo "out of $n"; echo "err of $n" >&2
test -f .git/fail-$n && exit 3
case $n in prepare-commit-msg) test -f .git/add-line && echo "line from hook" >>$1;; esac
exit 0
E
chmod +x .git/hooks/$h; done; rm -f .git/hooklog;"""
# What the hook for refs is told, without git's deletions of refs that are not there.
REFS = r"""mkdir -p .git/hooks; cat >.git/hooks/reference-transaction <<'E'
#!/bin/sh
l=$(grep -v '^00* 00* '); test -n "$l" && test $1 != aborted && echo "$1 $l" >>.git/reflog-seen
test $1 = prepared && test -f .git/fail && echo "$l" | grep -q "$(cat .git/fail)" && exit 1
exit 0
E
chmod +x .git/hooks/reference-transaction; rm -f .git/reflog-seen;"""
HOOKED = [
    (['merge --no-ff side', 'merge topic', 'merge --abort'], REFS), (['cherry-pick side~1', 'revert --no-edit HEAD'], REFS), (['rebase side'], REFS), (['rebase side~1 topic', 'rebase --abort'], REFS), (['!echo z >>g', 'stash', 'stash pop'], REFS), (['merge side'], REFS + 'echo HEAD >.git/fail'), (['cherry-pick side~1'], REFS + 'echo "HEAD$" >.git/fail'),
    (['merge side~1', 'merge side'], HOOKS), (['merge --no-ff side'], HOOKS + 'touch .git/add-line'), (['merge --no-ff side', 'merge --continue'], HOOKS + 'touch .git/fail-pre-merge-commit'), (['merge --no-ff side', 'merge --continue'], HOOKS + 'touch .git/fail-commit-msg'),
    (['merge --no-ff side'], HOOKS + 'touch .git/fail-prepare-commit-msg'), (['merge --no-verify side'], HOOKS + 'touch .git/fail-commit-msg'), (['merge --squash side'], HOOKS), (['merge --squash topic'], HOOKS), (['merge --ff-only main'], HOOKS), (['merge topic', FIX, 'merge --continue'], HOOKS),
    (['cherry-pick side'], HOOKS + 'touch .git/add-line'), (['cherry-pick side'], HOOKS + 'touch .git/fail-prepare-commit-msg'), (['cherry-pick topic~2', FIX, 'cherry-pick --continue'], HOOKS), (['cherry-pick topic~2', FIX, 'cherry-pick --continue'], HOOKS + 'touch .git/fail-pre-commit'),
    (['revert --no-edit main'], HOOKS), (['cherry-pick -e side~1'], HOOKS), (['cherry-pick --ff side'], HOOKS + 'git reset -q --hard side~1; rm .git/hooklog'), (['rebase side'], HOOKS), (['rebase side'], HOOKS + 'touch .git/fail-pre-rebase'), (['rebase --no-verify side'], HOOKS + 'touch .git/fail-pre-rebase'),
    (['rebase side topic'], HOOKS), (['rebase main topic', FIX, 'rebase --continue', FIX, 'rebase --continue'], HOOKS), (['rebase main topic', 'rebase --abort'], HOOKS), (['rebase --root --onto side'], HOOKS), (['rebase main~1'], HOOKS), (['!echo z >>g', 'merge --autostash side', 'stash', 'stash list'], HOOKS),
    ([('rebase -i main~2', TODO('1s/pick/reword/;2s/pick/fixup/'))], HOOKS), ([('rebase -i main~2', TODO('2s/pick/squash/'))], HOOKS), (['merge --no-ff side'], HOOKS + 'chmod -x .git/hooks/*'), (['merge --autostash side'], HOOKS + 'git config core.hooksPath nowhere'),
]
# A history with branches and merges on top of `main~2`.
WEB = r"""git checkout -q -b web main~2; for i in 1 2 3; do echo $i >w$i; git add w$i; git commit -qm "web $i"; done; git checkout -q -b arm web~1; echo a >a1; git add a1; git commit -qm "arm 1"; echo b >a2; git add a2; git commit -qm "arm 2"
git checkout -q web; git merge -q --no-ff -m "Merge branch 'arm'" arm; echo t >t; git add t; git commit -qm tail; git checkout -q -b old main~2; echo o >o; git add o; git commit -qm old; git checkout -q web; git merge -q --no-ff --no-edit old; git branch -D old arm -q; git branch mid web~2; git tag tip web;"""
ALL = 'GIT_SEQUENCE_EDITOR'
# A branch merged right where it began; the message of the merge has a comment and no line end.
TIP = r"""git checkout -q -b tip main~2; git checkout -q -b leg; echo l >l; git add l; git commit -qm leg; git checkout -q tip
git update-ref refs/heads/tip $(printf 'joined\n\n# note\n\n\nend' | git commit-tree -p tip -p leg leg^{tree}); git reset -q --hard;"""
RE = 'sed -i "1s/^/# RE\\n\\n/"'
# A branch with a merge whose conflict was resolved, and a commit on it.
CLASH = """git checkout -q -b w main~1; echo 1 >c; git add c; git commit -qm w1; git checkout -q -b v; echo v >c; git commit -qam v1; git checkout -q w
echo w >c; git commit -qam w2; git merge v; echo vw >c; git add c; git commit -qm "merge v"; echo t >t; git add t; git commit -qm tl;"""
MINE = '!echo vw >c; git add c'
REBASES = [
    # The files of an earlier merge go where steps are made, not where there is nothing to do.
    *(([x], 'git rev-parse main~1 >.git/MERGE_HEAD; for f in MERGE_MODE MERGE_MSG; do echo old >.git/$f; done;') for x in ('rebase main side', 'rebase main main~1', 'rebase -f side side', 'rebase --autostash topic~3 side', 'rebase side topic')),
    (['rebase -r --onto w v'], CLASH), (['rebase -r --onto v~1 main'], CLASH),
    # The merge that is made anew stops at the conflict: author, message and the other files have to be there for --continue.
    *(([x, MINE, 'rebase --continue'], CLASH) for x in ('rebase -r main', 'rebase -r --signoff main', 'rebase -r -X patience main', ('rebase -r -i main', TODO('s/^merge -C [^ ]*/merge/')))),
    (['rebase -r main', MINE, '!git commit -qm mine', 'rebase --continue'], CLASH), (['rebase -r main', 'rebase --skip'], CLASH), (['rebase -r -X ours main'], CLASH),
    (['!git merge topic; git add f', 'rebase --autostash side'],),
    # A merge that is made anew goes through rerere, even without conflicts.
    (['rebase -r main'], WEB + 'git config rerere.enabled true; git checkout -q web;'), (['rebase -r main~1 web'], WEB + 'mkdir .git/rr-cache;'),
    (['rebase -f topic topic~2', 'rebase --signoff topic topic~1', 'rebase main~1 main'],), (['rebase --update-refs main topic'], 'git branch mid topic~1;'), (['rebase --update-refs main topic'], 'git checkout -q -b mid topic~1;'),
    (['rebase --signoff main odd'], "t=$(git rev-parse topic~2^{tree}); git branch odd $(printf 'odd  one\\n\\n\\n# x\\nno end' | git commit-tree $t -p topic~3); git config commit.cleanup strip;"), (['rebase -x false --reschedule-failed-exec topic~2 topic', 'rebase --continue', 'rebase --skip', 'rebase --abort'],), (['!git merge topic', 'rebase --autostash side'],),
    (['rebase -r main'], TIP), (['rebase -r --signoff main'], TIP), (['rebase -r main', '!echo r >l; git add l', 'rebase --continue'], TIP + 'git checkout -q main; echo m >l; git add l; git commit -qm ml; git checkout -q tip; git config commit.cleanup strip;'),
    ([('rebase -r -i main', TODO('s/^merge -C/merge -c/;s/^pick/reword/', GIT_EDITOR=RE))], TIP + 'git config commit.cleanup strip;'), ([('rebase -r -i main~2', TODO('s/^merge -C/merge -c/;s/^pick/reword/', GIT_EDITOR=RE))], TIP),
    ([('rebase -r -i main~2', TODO('s/^merge -C/merge -c/;s/^pick/reword/', GIT_EDITOR='printf "own\\n# kept\\n\\n\\n" >'))], TIP + 'git config commit.cleanup whitespace;'),
    ([('rebase -r -i main~2', TODO('s/^merge -C/merge -c/;s/^pick/reword/', GIT_EDITOR='printf "own\\n# kept\\n\\n\\n" >'))], TIP + 'git config commit.cleanup verbatim;'),
] + [x for how in ('strip', 'whitespace', 'verbatim') for x in ((['rebase -r main'], TIP + 'git config commit.cleanup %s;' % how), (['rebase -r main'], MANY + 'git checkout -q -b three main~2; git merge -q -m octo far low; git config commit.cleanup %s;' % how))] + [
    (['rebase -r main'], WEB), (['rebase --rebase-merges=rebase-cousins main'], WEB), (['rebase main'], WEB), (['rebase -r main~2'], WEB), (['rebase -r --force-rebase main~2'], WEB), (['rebase -r --root'], WEB), (['rebase -r --root --onto main'], WEB), (['rebase -r --onto main web~4'], WEB),
    ([('rebase -r -i main', {ALL: 'cat >.git/seen <'}), 'rebase --abort'], WEB), ([('rebase -r -i main', TODO('/^pick.*arm 1/a break')), 'rebase --continue'], WEB), ([('rebase -r -i main', TODO('s/^merge -C/merge -c/', GIT_EDITOR='sed -i "1s/^/RE /"'))], WEB),
    ([('rebase -r -i main', TODO('s/^merge -C [0-9a-f]*/merge/'))], WEB), ([('rebase -r -i main', TODO('\\$a merge mid # joined'))], WEB), ([('rebase -r -i main', TODO('\\$a label #')), 'rebase --abort'], WEB), ([('rebase -r -i main', TODO('\\$a merge nothing')), 'rebase --abort'], WEB),
    ([('rebase -r -i main', TODO('\\$a reset nothing')), 'rebase --skip', 'rebase --quit'], WEB), (['rebase -r main', FIX, 'rebase --continue'], WEB + 'git checkout -q -b clash web~1; echo c >f; git commit -qam clash; git checkout -q web; git merge -q --no-ff --no-edit clash;'),
    (['rebase -r main', '!echo r >w1; git add w1', 'rebase --continue'], WEB + 'git checkout -q main; echo m >w1; git add w1; git commit -qm mw; git checkout -q web;'), (['rebase -r main', 'rebase --abort'], WEB + 'git checkout -q main; echo m >a1; git add a1; git commit -qm ma; git checkout -q web;'),
    (['rebase -r main'], WEB + 'git config rebase.maxLabelLength 3;'), (['rebase main'], WEB + 'git config rebase.rebaseMerges true;'), (['rebase --no-rebase-merges main'], WEB + 'git config rebase.rebaseMerges rebase-cousins;'), (['rebase -r --exec true main'], WEB), (['rebase --rebase-merges=nonsense main'], WEB),
    (['rebase -r main', 'rebase -r main'], WEB + MANY + 'git checkout -q web; git merge -q -m octo far low;'), ([('rebase -r -i --autosquash main', {})], WEB + 'echo x >>t; git commit -qam "fixup! tail"; echo y >>a1; git commit -qam "squash! arm 1";'),
    (['rebase --update-refs main'], WEB), (['rebase -r --update-refs main'], WEB), (['rebase --update-refs main web'], WEB + 'git branch b1 web~4; git branch b2 web~4; git checkout -q main;'), (['rebase main'], WEB + 'git config rebase.updateRefs true;'), (['rebase --no-update-refs main'], WEB + 'git config rebase.updateRefs true;'),
    ([('rebase -i --update-refs main', TODO('/^update-ref/d'))], WEB), ([('rebase -i --update-refs main', TODO('1i break')), ('rebase --edit-todo', TODO('\\$a update-ref refs/heads/made')), 'rebase --continue'], WEB), ([('rebase -i --update-refs main', TODO('\\$a update-ref bad')), 'rebase --abort'], WEB),
    ([('rebase -i --update-refs main', TODO('1i break')), '!git update-ref refs/heads/mid main', 'rebase --continue'], WEB), (['rebase --update-refs main', 'rebase --abort'], WEB + 'git checkout -q main; echo m >w1; git add w1; git commit -qm mw; git checkout -q web;'), (['rebase --update-refs topic~3 topic'], 'git branch t2 topic~1'),
]
SUB = r"""git init -q -b main sub; cd sub; for i in 1 2; do echo $i >x; git add x; git commit -qm "s$i"; done; git checkout -q -b left; echo l >l; git add l; git commit -qm l; git checkout -q -b right main; echo r >r; git add r; git commit -qm r; %s git checkout -q -f main; cd ..;
git add sub; git commit -qm sub; git checkout -q -b s1; git -C sub checkout -q %s; git add sub; git commit -qm s1; git checkout -q -b s2 main; git -C sub checkout -q %s; git add sub; git commit -qm s2; %s"""
JOIN = 'git merge -q -m both left; git branch both;'
SUBS = [
    (['merge s1'], SUB % ('', 'left', 'right', '')), (['merge s1', 'merge --abort'], SUB % (JOIN, 'left', 'right', '')), (['merge s1'], SUB % ('', 'left', 'main~1', '')), (['merge s1'], SUB % (JOIN, 'left', 'both', '')), (['merge s1'], SUB % (JOIN, 'both', 'left', '')),
    (['merge s1'], SUB % (JOIN + 'git checkout -q left; git merge -q -m again right; git branch b2;', 'left', 'right', '')), (['merge s1'], SUB % ('', 'left', 'right', 'rm -rf sub')), (['cherry-pick s1'], SUB % ('', 'left', 'right', '')), (['rebase s1'], SUB % (JOIN, 'left', 'both', '')),
    (['merge-tree --write-tree s1 s2'], SUB % (JOIN, 'left', 'right', '')), (['merge s1'], SUB % ('', 'left', 'right', 'git -C sub checkout -q right; git -C sub branch -D left -q; git -C sub reflog expire --expire=now --all; git -C sub gc -q --prune=now')),
]
SPARSE = 'mkdir in out; echo i >in/i; seq 1 9 >out/o; git add .; git commit -qm dirs; git checkout -q -b there; seq 2 9 >out/o; echo n >out/n; echo i2 >in/i; git add .; git commit -qm there; git checkout -q main; %s git sparse-checkout set in;'
SPARSES = [(['merge there'], SPARSE % 'echo m >m; git add m; git commit -qm m;'), (['merge there', 'merge --abort'], SPARSE % 'seq 3 9 >out/o; git commit -qam m;'), (['merge there'], SPARSE % ''), (['cherry-pick there'], SPARSE % 'echo m >m; git add m; git commit -qm m;'),
    (['rebase main there'], SPARSE % 'echo m >out/m; git add out/m; git commit -qm m;'), (['rebase main there', '!echo r >out/o; git add --sparse out/o', 'rebase --continue'], SPARSE % 'seq 3 9 >out/o; git commit -qam m;'), (['revert --no-edit HEAD'], SPARSE % 'seq 3 9 >out/o; git commit -qam m;')]


NOLINK = 'git update-index --add --cacheinfo 120000,$(git hash-object -w /dev/null),alink; git commit -qm link;'  # it cannot be made
STASH = [
    (['!echo z >>g', 'stash push -S', 'stash push -q -S', '!git add g; echo y >>f', 'stash push -S -- f', 'stash list'],), (['!echo z >>g; echo y >>f; git add f', 'stash push -S -- g', 'stash pop'],),
    (['!git merge topic', 'stash create', 'stash'],),
    (['!echo z >>g', 'stash'], NOLINK), (['!echo z >>g', 'stash -k', 'stash list'], NOLINK), (['revert --no-edit HEAD~1 HEAD~2', 'revert --skip'], NOLINK), (['cherry-pick topic~2', '!git rm -q --cached alink', 'cherry-pick --abort'], NOLINK),
    (['!echo z >>g', 'stash', 'stash list', 'stash show', 'stash show -p', 'stash pop'],), (['stash', 'stash list', 'stash pop', 'stash drop', 'stash show', 'stash clear'],),
    (['!echo z >>g; echo q >u; echo s >s; git add s', 'stash push -u -m text', 'stash show -u', 'stash show --only-untracked', 'stash show', 'stash apply', 'stash clear'],),
    (['!echo z >>g; git add g; echo y >>g', 'stash -k', 'stash apply', '!git reset -q --hard', 'stash pop --index'],), (['!echo z >>g; git add g; echo y >>f', 'stash push -S', 'stash pop'],),
    (['!sed -i 1d f; git add f; echo z >>f', 'stash push --staged', 'stash pop --index'],), (['!sed -i 1d f; git add f; sed -i 1,3d f', 'stash push --staged'],),
    (['!echo z >>g; echo z >>f', 'stash push g', 'stash push -m x -- f', 'stash list', 'stash drop 1', 'stash drop stash@{0}'],), (['!echo z >>g; echo n >n; git add n', 'stash push -q n', 'stash list', 'stash pop'],),
    (['!echo z >>g', 'stash save some words', '!echo x >g; git commit -qam c', 'stash pop', 'stash pop'],), (['!echo z >>g; echo z >>f', 'stash', '!echo x >g', 'stash pop'],),
    (['!sed -i 1d f; git add f; echo z >>f', 'stash', '!sed -i 7d f; git commit -qam c', 'stash apply --index'],), (['!sed -i 1d f; git add f; echo z >>f', 'stash', '!sed -i 1s/a/Q/ f; git commit -qam c', 'stash apply --index'],),
    (['!echo z >>g; echo n >n; git add n; echo k >u', 'stash -u', '!echo other >u', 'stash pop', 'stash list'],), (['!echo z >>g', 'stash', 'stash branch new', 'stash list'],), (['!git rm -q g; echo b >b; git add b', 'stash', 'stash apply --index'],),
    (['!rm g; mkdir g; echo i >g/i', 'stash -u', 'stash pop'],), (['!git rm -q --cached g', 'stash', 'stash pop'],), (['!echo u >u; echo ign >.gitignore; echo x >ign', 'stash -u', 'stash pop', 'stash -a', 'stash pop'],),
    (['!echo 1 >>g', 'stash', '!echo 2 >>g', 'stash', '!echo 3 >>g', 'stash', 'stash drop 1', 'stash pop 1', 'stash apply 7', 'stash drop nothing', 'stash apply main', 'stash drop main~1'],),
    (['stash create', '!echo z >>g', 'stash create a message', 'stash list'],), (['stash nonsense', 'stash branch', 'stash push nothing', 'stash store', 'stash store main'],), (['!chmod +x g; ln -s g l; git add l', 'stash', 'stash pop'],),
    (['!git rm -q g; mkdir g; echo i >g/i; git add g', 'stash push -S'],),
    (['!git checkout -q --detach; echo z >>g', 'stash', 'stash pop --index'],), (['!echo z >>g; git add g', 'stash', '!echo w >>f; git add f', 'stash pop', 'stash pop'],),
]


RR = 'git config rerere.enabled true;'
DONE = "!sed -i '/^[<=>]/d' f; git add f"
RERERE = [
    (['merge topic', 'rerere', 'rerere status', 'rerere remaining', 'rerere diff', DONE, 'rerere diff', 'rerere remaining', 'rerere status', 'merge --continue', 'rerere status', '!git reset -q --hard HEAD~1', 'merge topic', 'rerere remaining', 'rerere diff'], RR),
    (['merge topic', DONE, 'rerere', '!git reset -q --hard', 'merge --rerere-autoupdate topic', 'rerere forget f', 'rerere status', 'rerere'], RR),
    (['merge topic', DONE, 'commit -qm x', '!git reset -q --hard HEAD~1; git config rerere.autoupdate true', 'merge topic', 'rerere forget .', '!git checkout -q -m f', 'rerere'], RR),
    (['merge topic', DONE, 'commit -m x', '!git reset -q --hard HEAD~1', 'merge --no-rerere-autoupdate topic', 'rerere clear', 'rerere status'], RR), (['merge topic', 'rerere clear', 'rerere clear', 'rerere remaining'], RR),
    (['merge topic', '!echo x >f', 'rerere', '!git reset -q --hard; git merge topic; echo y >f', 'rerere', 'merge --abort', 'merge topic', 'rerere forget f', 'rerere'], RR),
    (['cherry-pick topic~2', DONE, 'cherry-pick --continue', '!git reset -q --hard HEAD~1', 'cherry-pick --rerere-autoupdate topic~2', 'cherry-pick --continue'], RR), (['cherry-pick topic~2', 'cherry-pick --abort', 'cherry-pick topic~3..topic', 'cherry-pick --skip'], RR),
    (['rebase main topic', DONE, 'rebase --continue', '!git checkout -q -f -B topic ORIG_HEAD', 'rebase main topic', 'rebase --skip'], RR), (['rebase main topic', 'rebase --abort', 'rebase --rerere-autoupdate main topic', DONE, 'rebase --continue'], RR),
    (['!sed -i s/b/QQ/ f', 'stash', '!sed -i s/bb/ZZ/ f; git commit -qam z', 'stash pop', DONE, 'rerere', '!git reset -q --hard', 'stash pop'], RR), (['!git rm -q f; git commit -qm rm', 'merge topic', 'rerere', 'rerere remaining', 'rerere status'], RR),
    (['rerere', 'rerere status', 'rerere diff', 'rerere forget f', 'rerere clear', 'merge topic', 'rerere'], 'mkdir .git/rr-cache;'), (['rerere', 'rerere clear', 'merge topic', 'rerere remaining'],), (['merge topic', 'rerere forget'], RR),
    (['merge topic', DONE, 'commit -qm x', '!git reset -q --hard HEAD~1; git config merge.conflictstyle diff3', 'merge topic', '!git reset -q --hard; sed -i 1d f; git commit -qam c', 'merge topic', DONE, 'rerere'], RR),
    (['merge topic', '!sed -i /====/d f', 'rerere', 'rerere remaining', '!rm f', 'rerere'], RR), (['merge topic', 'rerere', DONE, 'rerere'], RR + 'echo "f conflict-marker-size=9" >.gitattributes;'),
]


# Twenty commits with a merge, the change comes with number 13.
LINE = r"""for i in $(seq 1 20); do echo $i >count; test $i -ge 13 && echo bug >bug; mkdir -p d$((i % 3)); echo $i >d$((i % 3))/x; git add -A; git commit -qm "number $i"; git tag n$i; done
git checkout -q -b arm n8; echo a >arm; git add arm; git commit -qm arm1; echo b >>arm; git commit -qam arm2; git tag a2; git checkout -q main; git merge -q --no-ff -m joined arm; git tag top; echo t >t; git add t; git commit -qm tail; git tag tail;"""
TEST = "printf '#!/bin/sh\n%s\n' >t.sh; chmod +x t.sh;"
BISECT = [
    (['bisect start', 'bisect bad', 'bisect good n1', 'bisect bad', 'bisect good', 'bisect good', 'bisect log', 'bisect terms', 'bisect bad', 'bisect good', 'bisect good', 'bisect reset', 'bisect reset'], LINE),
    (['bisect start tail n1', 'bisect skip', 'bisect skip', 'bisect good', 'bisect skip n9..n12', 'bisect bad', 'bisect skip', 'bisect skip', 'bisect skip', 'bisect skip', 'bisect skip', 'bisect skip', 'bisect log', 'bisect reset'], LINE),
    (['bisect start --term-new=broken --term-old fine tail n1', 'bisect terms --term-good', 'bisect terms --term-new', 'bisect terms --what', 'bisect broken', 'bisect fine', 'bisect fine n12', 'bisect reset n3'], LINE),
    (['bisect start tail n1 -- d1 d2/x', 'bisect good', 'bisect bad', 'bisect good', 'bisect good', 'bisect bad'], LINE), (['bisect start tail n1 -- nothing here'], LINE), (['bisect start tail n1 bug', 'bisect good', 'bisect good', 'bisect good'], LINE),
    (['bisect start --first-parent top n5', 'bisect good', 'bisect good', 'bisect bad', 'bisect bad', 'bisect bad'], LINE), (['bisect start --no-checkout top n5', 'bisect good', 'bisect bad HEAD~3', 'bisect good', 'bisect reset'], LINE),
    (['bisect start n12 a2', 'bisect good', 'bisect bad', 'bisect good', 'bisect good'], LINE), (['bisect start n12 a2', 'bisect bad', 'bisect reset'], LINE), (['bisect start n12 a2', 'bisect skip', 'bisect good', 'bisect good', 'bisect good'], LINE),
    (['bisect start n3 n9', 'bisect start n3', 'bisect log', 'bisect good n5', 'bisect next', 'bisect reset'], LINE), (['bisect new', 'bisect start', 'bisect new', 'bisect old n4', 'bisect new', 'bisect old', 'bisect reset'], LINE),
    (['bisect start', 'bisect good n3', 'bisect good n4', 'bisect next', 'bisect bad n4 n5', 'bisect bad nothing', 'bisect bad n9', 'bisect visualize --oneline', 'bisect start n12 n2', 'bisect reset nothing', 'bisect reset'], LINE),
    (['bisect start --term-good=good --term-bad=good', 'bisect reset', 'bisect start --term-good=bad', 'bisect start --term-good=a..b', 'bisect start --term-new=skip', 'bisect start --nonsense', 'bisect start nothing --', 'bisect start --term-new', 'bisect log', 'bisect reset', 'bisect terms', 'bisect next'], LINE),
    (['bisect start n12 n2', '!git bisect good; git bisect bad; cp .git/BISECT_LOG log; git bisect reset', 'bisect replay log', 'bisect replay', 'bisect replay nowhere', 'bisect good', 'bisect good', 'bisect reset'], LINE),
    (['bisect start tail n1', '!echo x >>count', 'bisect good', 'bisect bad', 'bisect reset', '!git checkout -q -f .', 'bisect reset'], LINE), (['bisect start tail n1', '!git checkout -q n4', 'bisect good', 'bisect good n10'], LINE),
    (['bisect run ./t.sh', 'bisect start tail n1', 'bisect run ./t.sh', 'bisect log', 'bisect run', 'bisect reset'], LINE + TEST % 'test ! -f bug'), (['bisect start tail n1', 'bisect run ./t.sh a b', 'bisect log'], LINE + TEST % 'grep -q 1[0-5] count && exit 125; test ! -f bug'),
    (['bisect start tail n1', 'bisect run ./nowhere', 'bisect run ./t.sh'], LINE + TEST % 'exit 130'), (['bisect start tail n1', 'bisect run ./t.sh'], LINE + TEST % 'exit 126'), (['bisect start tail n1', 'bisect run ./t.sh'], LINE + TEST % 'test -f bug || exit 0; exit 127'),
    (['bisect start tail n1', 'bisect run false'], LINE), (['bisect start tail n1', 'bisect run true'], LINE), (['bisect start n12 a2', 'bisect run true'], LINE), (['bisect start HEAD', 'bisect good n1', 'bisect reset'], LINE + 'git checkout -q --detach;'),
    (['bisect start', 'bisect good n2', 'bisect bad', 'checkout -q n5', 'bisect good', 'bisect bad v', 'bisect good v'], LINE + 'git tag -a -m v v n9;'),
]


def links():
    """HEAD has a link to nowhere at all, and something is staged: git refuses the merge, then fails to bring everything back and loses files; bgit must leave all as it is."""
    a, b = fresh('steps/git'), fresh('steps/bgit')
    for d in (a, b):
        subprocess.run(SETUP + 'git update-index --add --cacheinfo 120000,$(git hash-object -w /dev/null),alink; git commit -qm link; echo m >more; git add more; echo z >>g', shell=True, cwd=d, env=ENV, capture_output=True)
    before = snap(b)
    g, u = run(['git', 'merge', 'side'], a), run([BGIT, 'merge', 'side'], b)
    check('links', g[0] == 128 and b'unable to create symlink' in g[2], 'git no longer fails here', *g)
    after = snap(b)
    after.pop('.git/ORIG_HEAD', 0), before.pop('.git/ORIG_HEAD', 0)
    check('links', u[0] == 2 and after == before, 'bgit', *u, *differences(before, after))


def bisections(count):
    """Random histories, random answers: the same commits must come up."""
    global quirks
    for seed in range(SEED, SEED + count):
        r = random.Random(seed)
        top = fresh('bisect')
        ds = [f'{top}/{n}' for n in ('git', 'bgit')]
        n = history(r, ds[0], modules=False)
        run(['git', 'checkout', '-q', '-f', 'c%d' % (n - 1)], ds[0])
        shutil.copytree(ds[0], ds[1], symlinks=True)
        run(['git', 'update-index', '-q', '--refresh'], ds[1])
        c = lambda: 'c%d' % r.randrange(n)
        files = [x.decode('latin1') for x in run(['git', 'ls-files', '-z'], ds[0])[1].split(b'\0') if x and x.isascii() and b' ' not in x]
        a = ['start'] + r.choice([[], [], [], ['--first-parent'], ['--no-checkout']]) + ['c%d' % r.randrange(n // 2, n)] + [c() for _ in range(r.randrange(1, 4))]
        if files and r.random() < .3:
            a += ['--'] + [r.choice([x, x.split('/')[0]]) for x in r.sample(files, min(len(files), 2))]
        did = []
        for i in range(12):
            did.append(' '.join(a))
            g, u = run(['git', 'bisect'] + a, ds[0]), run([BGIT, 'bisect'] + a, ds[1])
            x, y = snap(ds[0]), snap(ds[1])
            if ' -- ' in did[0]:
                # git lists what is left with the parents that the search in the paths has cut.
                for z in (x, y):
                    if '.git/BISECT_LOG' in z:
                        z['.git/BISECT_LOG'] = re.sub(rb'(?m)^# possible first .*\n', b'', z['.git/BISECT_LOG'])
            e = same_output(g, u, *ds) + differences(x, y)
            if e and nonsense(a, g, u, y):
                y.pop('.git/BISECT_ANCESTORS_OK', 0)
                e = differences(x, y)
            if e and '..' in a[-1]:
                # Left from the walk through the range, git takes commits for excluded in the search that follows. What was noted must be the same.
                f = lambda d: [run(['git', 'for-each-ref', 'refs/bisect'], d)[1], [l[-900:] for l in open(d + '/.git/BISECT_LOG', 'rb') if b'git bisect' in l]] if os.path.exists(d + '/.git/BISECT_LOG') else None
                check('bisections', f(ds[0]) == f(ds[1]), f'seed {seed} step {i}: {did}', *e)
                quirks += 1
                break
            if e and g[1] != u[1] and not another_step(g, u, *ds, x, y):
                e = []
            if not check("bisections", not e, f'seed {seed} step {i}: {did}', *e) or g[0] or b'is the first' in g[1]:
                break
            a = r.choice([['good'], ['good'], ['bad'], ['bad'], ['skip'], ['skip'], ['good', c()], ['skip', c()], ['skip', c() + '..' + c()]])


def cherries(count):
    """`git cherry` in random histories in which some commits were picked."""
    for seed in range(SEED, SEED + count):
        r = random.Random(seed)
        d = fresh('cherry')
        n = history(r, d, modules=False)
        c = lambda: 'c%d' % r.randrange(n)
        for i in range(4):
            run(['git', 'checkout', '-q', '-f', c()], d)
            for _ in range(3):
                if run(['git', 'cherry-pick', '--allow-empty', c()], d)[0]:
                    run(['git', 'cherry-pick', '--abort'], d)
            run(['git', 'tag', 'p%d' % i], d)
        run(['git', 'checkout', '-q', '-B', 'main'], d)
        run(['git', 'branch', 'up', 'p1'], d)
        if r.random() < .8:
            run(['git', 'branch', '-q', '-u', 'up'], d)
        for _ in range(12):
            a = ['cherry'] + r.choice([[], ['-v'], ['--abbrev'], ['--abbrev=6', '-v']]) + r.choice([[], [c(), c()], ['p%d' % r.randrange(4) for _ in range(2)], ['p0', 'p2', c()], ['p3'], ['nothing']])
            g, u = run(['git'] + a, d), run([BGIT] + a, d)
            if g[0] == 129:
                g = (129, b'', g[2][:g[2].index(b'usage: ')])  # the list of options
            check('cherry', g == u, f'seed {seed}: {a}', show(g[1], u[1]), g[2], u[2])


def range_cost(d, a, out):
    """What the pairs in the output of range-diff cost, in the measure by which git chooses them: the lines of the difference between two patches, or a share of the lines of a patch without partner."""
    factor = 60
    a = list(a)
    if a[0].startswith('--creation-factor='):
        factor = int(a.pop(0).split('=')[1])
    paths = a[a.index('--'):] if '--' in a else []
    a = [x for x in a[:len(a) - len(paths)] if x[0] != '-']
    if len(a) == 3:
        a = [f'{a[0]}..{a[1]}', f'{a[0]}..{a[2]}']
    elif len(a) == 1:
        x, y = (z or 'HEAD' for z in a[0].split('...'))
        a = [f'{y}..{x}', f'{x}..{y}']
    sides = []
    for r in a:
        side = []
        for c in re.split(rb'(?m)^commit [0-9a-f]{40}$', run(['git', 'log', '--no-color', '-p', '--no-merges', '--reverse', '--date-order', '--no-decorate', '--no-prefix', '--no-abbrev-commit', '--pretty=medium', r] + paths, d)[1])[1:]:
            text, size = [], 0
            for f in re.split(rb'(?m)^diff --git ', c)[1:]:
                lines = f.rstrip(b'\n').split(b'\n') if not f.endswith(b'\n\n') else f[:-2].split(b'\n')
                name = next((l[10:] for l in lines if l.startswith(b'rename to ')), next((l[4:].split(b'\t')[0] for l in lines if l[:4] in (b'+++ ', b'--- ') and l[4:] != b'/dev/null'), lines[0][:len(lines[0]) // 2]))
                name = next((l[4:].split(b'\t')[0] for l in lines if l[:4] == b'+++ ' and l[4:] != b'/dev/null'), name)
                name = name.replace(b'\\"', b'"').strip(b'"') if name[:1] == b'"' else name
                head = b' ## ' + name + b''.join(b' ' + l for l in lines if re.match(rb'(new|deleted) file mode|(old|new) mode|rename from', l))
                out_ = [re.sub(rb' (new|deleted) file mode \d+', rb' (\1)', head)]
                inside = False
                for l in lines[1:]:
                    if l.startswith(b'@@ '):
                        h = l.split(b'@@', 2)[2]
                        out_.append(b'@@' + (b' ' + name + b':' + h if h else b''))
                        inside = True
                    elif l.startswith(b'Binary') or (inside and l[:1] == b'\\'):
                        out_.append(b' ' + l)
                    elif inside:
                        out_.append(l)
                text += ([b''] if text else []) + out_
                size += len(out_)
            side.append((b''.join(l + b'\n' for l in text), size))
        sides.append(side)
    cost = 0
    for l in re.findall(rb'(?m)^ *(\d+|-): +\S+ [<>=!] +(\d+|-):', out):
        x, y = (None if v == b'-' else s[int(v) - 1] for v, s in zip(l, sides))
        if x and y:
            if x[0] != y[0]:
                for n, v in (('r1', x[0]), ('r2', y[0])):
                    open(f'{T}/{n}', 'wb').write(v)
                cost += len(run(['git', 'diff', '--no-index', '--no-indent-heuristic', '--no-ext-diff', '--text', f'{T}/r1', f'{T}/r2'], T)[1].split(b'\n')) - 5
        else:
            cost += (x or y)[1] * factor // 100
    return cost


def ranges(count):
    """`git range-diff` between a series and what became of it."""
    ties = 0
    for seed in range(SEED, SEED + count):
        r = random.Random(seed)
        d = fresh('ranges')
        subprocess.run(['git', 'init', '-q', '-b', 'main', d], env=ENV, check=True)
        w = [b'int f(void)', b'{', b'}', b'\treturn 0;', b'', b'x = 1', b'def g():', b'    pass', b'text here', b' trailing  ', b'last'] + [b'line %d' % i for i in range(12)]
        names = ['a.c', 'b.py', 'dir/c', 'sp ace', 'q"uote', 'bin']
        files = {}
        def change(k):
            for p in [p for p in files if not os.path.isfile(f'{d}/{p}')]:
                del files[p]
            for _ in range(k):
                p = r.choice(names)
                x = r.random()
                if p in files and x < .1:
                    del files[p]; os.unlink(f'{d}/{p}'); continue
                if p in files and x < .2:
                    q = r.choice(names)
                    if q not in files:
                        files[q] = files.pop(p); os.makedirs(os.path.dirname(f'{d}/{q}'), exist_ok=True); os.rename(f'{d}/{p}', f'{d}/{q}'); continue
                l = files.setdefault(p, [r.choice(w) for _ in range(r.randrange(25))])
                i = r.randrange(len(l) + 1)
                l[i:i + r.randrange(3)] = [r.choice(w) for _ in range(r.randrange(1, 4))]
                os.makedirs(os.path.dirname(f'{d}/{p}'), exist_ok=True)
                open(f'{d}/{p}', 'wb').write(b'\n'.join(l) + (b'\n' if r.random() < .9 else b'') + (b'\0' if p == 'bin' else b''))
                if r.random() < .08:
                    os.chmod(f'{d}/{p}', r.choice([0o644, 0o755]))
        if r.random() < .5:
            open(d + '/.gitattributes', 'w').write('*.py diff=python\n*.c diff=cpp\n')
        def commit(text):
            run(['git', 'add', '-A'], d)
            run(['git', 'commit', '-q', '--allow-empty', '-m', text], d)
        change(4); commit('base'); run(['git', 'tag', 'base'], d)
        for i in range(r.randrange(1, 9)):
            change(r.choice([0, 1, 1, 2, 3])); commit(f'patch {i}\n\n' + r.choice(['', 'body\n\n  indented\ttext\n', 'Notes:\nmore']))
        run(['git', 'tag', 'one'], d)
        run(['git', 'checkout', '-q', '-b', 'other', 'base'], d)
        files = {p: open(f'{d}/{p}', 'rb').read().rstrip(b'\0').split(b'\n') for p in names if os.path.exists(f'{d}/{p}')}
        if r.random() < .5:
            change(1); commit('before')
        picks = run(['git', 'rev-list', '--reverse', 'base..one'], d)[1].decode().split()
        if r.random() < .3:
            r.shuffle(picks)
        for c in picks:
            if r.random() < .15:
                continue
            if run(['git', 'cherry-pick', '--allow-empty', '-X', 'theirs', c], d)[0]:
                run(['git', 'cherry-pick', '--abort'], d); continue
            if r.random() < .4:
                files = {p: open(f'{d}/{p}', 'rb').read().rstrip(b'\0').split(b'\n') for p in names if os.path.exists(f'{d}/{p}')}
                change(1); run(['git', 'add', '-A'], d); run(['git', 'commit', '-q', '--allow-empty', '--amend', '-m', r.choice(['reworded', 'patch 1', 'patch 2\n\nbody'])], d)
            if r.random() < .15:
                change(1); commit('new one')
        for a in (['base..one', 'base..other'], ['base', 'one', 'other'], ['one...other'], ['--creation-factor=%d' % r.choice([0, 20, 100, 300]), 'base..one', 'base..other'], [r.choice(['-s', '--left-only', '--right-only', '-U1', '-W', '-w', '--abbrev=10']), 'one...'], ['base..other', 'base..one', '--', 'a.c', 'dir']):
            g, u = run(['git', 'range-diff'] + a, d), run([BGIT, 'range-diff'] + a, d)
            if g[0] == 129:
                g, u = g[:1], u[:1]  # the lists of options differ
            if g != u and g[0] == u[0] == 0:
                # Of several choices that cost the same any will do, and git does not always find the cheapest one. --left-only and --right-only do not show the whole choice.
                whole = [x for x in a if x not in ('--left-only', '--right-only')]
                if range_cost(d, whole, run([BGIT, 'range-diff'] + whole, d)[1]) <= range_cost(d, whole, run(['git', 'range-diff'] + whole, d)[1]):
                    ties += 1
                    continue
            check('ranges', g == u, f'seed {seed}: {a}', *([show(g[1], u[1]), g[2], u[2]] if len(g) > 1 else [g, u]))
    if ties:
        print(f'ranges: {ties} times git paired other commits, at the same cost or a higher one')


def in_progress(d):
    g = d + '/.git/'
    for f, c in (('rebase-merge', 'rebase'), ('MERGE_HEAD', 'merge'), ('CHERRY_PICK_HEAD', 'cherry-pick'), ('REVERT_HEAD', 'revert')):
        if os.path.exists(g + f):
            return c
    if os.path.exists(g + 'sequencer/todo'):
        return 'revert' if open(g + 'sequencer/todo').read().startswith('revert') else 'cherry-pick'


def without_way(out, d):
    """The output of a command without messages that a folder was in the way, except for files that are in conflict in the index."""
    left = b'\0' + run(['git', 'ls-files', '-u', '-z'], d)[1]
    return WAY.sub(lambda x: x[0] if b'\t' + x[2] + b'\0' in left else b'', out)


def sequences(count, length=9):
    global quirks, told
    for seed in range(SEED, SEED + count):
        r = random.Random(seed)
        top = fresh('random')
        ds = [f'{top}/{n}' for n in ('git', 'bgit', 'both')]
        n = history(r, ds[0], modules=False)
        run(['git', 'checkout', '-q', '-f', 'c%d' % (n - 1)], ds[0])
        for k in ('merge.directoryRenames=true', 'merge.conflictStyle=diff3', 'commit.cleanup=strip'):
            if r.random() < .15:
                run(['git', 'config', *k.split('=')], ds[0])
        if r.random() < .4:
            run(['git', 'config', 'rerere.enabled', 'true'], ds[0])
            if r.random() < .3:
                run(['git', 'config', 'rerere.autoupdate', 'true'], ds[0])
        for d in ds[1:]:
            shutil.copytree(ds[0], d, symlinks=True)
            run(['git', 'update-index', '-q', '--refresh'], d)
        did = []
        for i in range(length):
            env = dict(GIT_COMMITTER_DATE='%d +0000' % (1700000100 + i * 60))
            busy = in_progress(ds[0])
            entries = run(['git', 'stash', 'list'], ds[0])[1].count(b'\n')
            c = lambda: 'c%d' % r.randrange(n)
            if r.random() < .12 or (busy and r.random() < .7):
                how = r.choice(['git add -A', 'git add -A', 'git add -A', 'echo q >new%d; git add new%d' % (i, i), 'echo q >unk', 'for f in *; do test -f $f && echo more >>$f && break; done', 'git checkout -q -f -- .'])
                did.append(how)
                for d in ds:
                    subprocess.run(how, shell=True, cwd=d, env=ENV, capture_output=True)
            if r.random() < .16:
                many = r.choice(['', '', ' stash@{%d}' % r.randrange(entries + 1)])
                a = r.choice([['stash'], ['stash', '-u'], ['stash', '-k'], ['stash', 'push', '-m', 'some text'], ['stash', 'push', '-S'], ['stash', 'show', '-p'] + many.split(), ['stash', 'list'], ['rerere'], ['rerere', 'remaining'], ['rerere', 'status']] if not entries or r.random() < .4 else
                             [x.split() for x in ('stash pop' + many, 'stash pop' + many, 'stash apply' + many, 'stash pop --index' + many, 'stash apply --index' + many, 'stash drop' + many, 'stash show' + many)])
            elif busy and r.random() < .9:
                a = [busy, r.choice(['--continue', '--continue', '--continue', '--abort', '--quit'] + (['--skip'] * 2 if busy != 'merge' else []))]
            else:
                k = r.random()
                if k < .35:
                    a = ['merge'] + r.choice([[], [], ['--no-ff'], ['--squash'], ['--no-commit'], ['-m', 'text'], ['-X', 'theirs'], ['--ff-only'], ['--allow-unrelated-histories'], ['--autostash'], ['--autostash', '--no-ff'], ['--log=3']]) + r.choice([[c()]] * 5 + [[c(), c()], [c(), c(), c()]])
                elif k < .65:
                    a = ['cherry-pick'] + r.choice([[], [], ['-x'], ['-n'], ['-s'], ['--ff'], ['--allow-empty'], ['-m', '1'], ['-X', 'ours']]) + r.choice([[c()], [c(), c()], [c() + '..' + c()], [c(), c(), c()]])
                elif k < .8:
                    a = ['revert', '--no-edit'] + r.choice([[], [], ['-n'], ['-m', '1']]) + r.choice([[c()], [c(), c()], [c() + '..' + c()]])
                else:
                    a = ['rebase'] + r.choice([[], [], ['--onto', c()], ['-f'], ['--empty=keep'], ['--no-keep-empty'], ['--signoff'], ['-X', 'theirs'], ['--root', '--onto'], ['-r'], ['-r'], ['-r', '--onto', c()], ['--update-refs'], ['--autostash'], ['--autostash', '-r', '--update-refs']]) + [c()] + r.choice([[], [c()]])
            did.append(' '.join(a))
            who = r.random() < .5
            split = run(['git', 'ls-files', '-u', '-z'], ds[0])[1]
            files_of_head = set(run(['git', 'ls-tree', '-r', '-z', '--name-only', 'HEAD'], ds[0])[1].split(b'\0'))
            staged = [p for p in run(['git', 'ls-files', '-z'], ds[0])[1].split(b'\0') if any(p[:k] in files_of_head for k in range(len(p)) if p[k:k + 1] == b'/')]
            g, u, b = run(['git'] + a, ds[0], env=env), run([BGIT] + a, ds[1], env=env), run(['git' if who else BGIT] + a, ds[2], env=env)
            did[-1] += ' (both: %s)' % ('git' if who else 'bgit')
            # git drops staged files that a new file has to replace as a folder; bgit refuses.
            if g[0] < 0 or b'unsupported:' in u[2] or b'would be both a file and a folder' in u[2]:
                break
            if b'could not reset --hard' in g[2] or (b'Trying simple merge' in g[1] and b"' not uptodate. Cannot merge." in g[2]) or b'cannot add to the index' in g[2]:
                # A link that cannot be made stops git with everything put aside; and it takes files that an octopus has just written for changed, or stops at a folder in place of a file.
                quirks += 1
                break
            if a[0] == 'merge' and b'unable to create symlink' in g[2] and b'fatal: read-tree failed' in g[2]:
                # On the way back after a refusal git stops at a link to nowhere and leaves files missing; bgit has not touched any (see `links`).
                check('random', u[0] == 2 and u[2].endswith((b'Merge with strategy ort failed.\n', b'Merge with strategy octopus failed.\n')), f'seed {seed} step {i}: {did}', g, u)
                quirks += 1
                break
            if a[0] == 'merge' and b"with strategy octopus failed" in g[2]:
                check('random', u[0] == 2, f'seed {seed} step {i}: {did}', g, u)
                break
            if a[0] == 'merge' and b'Merge conflict' not in g[1] and b'fatal: merge program failed' in g[2]:
                # The labels of the conflicts are the names of git's temporary files.
                x1, x2 = ({k: re.sub(rb'(?m)^([<>]{7}) .*', rb'\1', v) if isinstance(v, bytes) and not k.startswith('.git') else v for k, v in snap(x).items()} for x in ds[:2])
                check('random', not (e := same_output(g, u, ds[0], ds[1]) + differences(x1, x2)), f'seed {seed} step {i}: {did}', *e)
                break
            if a[0] == 'merge' and g[0] == 2:
                # git puts local changes away and brings them back, which leaves traces; bgit does not touch anything.
                check('random', u[0] == 2 and g[2].split(b'\n')[:2] == u[2].split(b'\n')[:2], f'seed {seed} step {i}: {did}', g, u)
                break
            if b"' not uptodate. Cannot merge." in g[2] and b'\t' + g[2].split(b"error: Entry '")[1].split(b"' not")[0] + b'\0' in split:
                # Where a file of HEAD has to come back in place of a folder with conflicts, `git reset --merge` takes the conflicts for changes of the user.
                quirks += 1
                break
            if (m := re.search(rb"Entry '(.*)' not uptodate. Cannot merge.", g[2])) and b'not uptodate' not in u[2] and not run(['git', 'diff', '--quiet', '--', m[1].decode('latin1')], ds[0])[0]:
                # git takes a file for changed whose time stamp alone is new.
                quirks += 1
                break
            if a[0] == 'stash' and '--index' in a and b'would be overwritten by merge' in g[2] and g[0] and u[0]:
                # git has thrown what was staged besides out of the index by now; bgit leaves it.
                quirks += 1
                break
            if b'cache entry has null sha1' in g[2] and u[0] == 128:
                # git finds out after it has changed the files; bgit before.
                quirks += 1
                break
            s = snap(ds[0])
            lost = [p for p in staged if not os.path.lexists(os.path.join(ds[0].encode(), p)) and os.path.lexists(os.path.join(ds[1].encode(), p))]
            if lost and g[0] == u[0]:
                # git deletes staged files below a name that is a file in HEAD; bgit keeps them.
                quirks += 1
                break
            if g[1] != u[1]:
                # As in `alike`: one of the two tells of a folder in the way of a file that goes anyway.
                x1, x2 = without_way(g[1], ds[0]), without_way(u[1], ds[1])
                if x1 == x2:
                    told += 1
                    g, u = (g[0], x1, g[2]), (u[0], x2, u[2])
            e = same_output(g, u, ds[0], ds[1]) + differences(s, snap(ds[1]))
            f = differences(s, snap(ds[2]))
            if not check('random', not e and not f, f'seed {seed} step {i}: {did}', *e, *(['-- both in turn'] + f if f and not e else [])):
                break


# ---- damage ----
def damage(count):
    for seed in range(SEED, SEED + count):
        r = random.Random(seed)
        d = fresh('damage')
        n = history(r, d)
        run(['git', 'checkout', '-q', '-f', 'c0'], d)
        # A broken loose object under the right name, or a missing one.
        ids = run(['git', 'rev-list', '--objects', '--all'], d)[1].split(b'\n')
        x = r.choice([l.split(b' ')[0].decode() for l in ids if l])
        kind = run(['git', 'cat-file', '-t', x], d)[1].strip().decode()
        body = bytearray(run(['git', 'cat-file', kind, x], d)[1])
        packs = d + '/.git/objects/pack'
        old = [open(f'{packs}/{f}', 'rb').read() for f in os.listdir(packs) if f.endswith('.pack')]
        shutil.rmtree(packs)
        os.makedirs(packs)
        for p in old:
            run(['git', 'unpack-objects', '-q'], d, p)
        f = f'{d}/.git/objects/{x[:2]}/{x[2:]}'
        if os.path.exists(f):
            os.unlink(f)
        if r.random() < .8 and body:
            import zlib
            for _ in range(r.randint(1, 4)):
                k = r.randrange(len(body))
                if r.random() < .5:
                    body[k] = r.randrange(256)
                else:
                    del body[k:k + r.randint(1, 30)]
                    body = body or bytearray(b'x')
            os.makedirs(os.path.dirname(f), exist_ok=True)
            with open(f, 'wb') as o:
                o.write(zlib.compress(b'%s %d\0' % (kind.encode(), len(body)) + bytes(body)))
        for _ in range(6):
            a = r.choice([['merge-tree', '--write-tree', '--allow-unrelated-histories'], ['merge', '-m', 'x'], ['cherry-pick'], ['rebase']]) + ['c%d' % r.randrange(n)] * 1
            if a[0] == 'merge-tree':
                a.append('c%d' % r.randrange(n))
            try:
                m = run([BGIT] + a, d, limit=20)
                check('damage', 0 <= m[0] < 134, f'seed {seed} {a}', m)
            except subprocess.TimeoutExpired:
                check('damage', False, f'seed {seed} {a}: no end')
    # State files with rubbish in them.
    d = fresh('damage')
    for seed in range(SEED, SEED + count):
        r = random.Random(seed)
        shutil.rmtree(d)
        os.makedirs(d)
        subprocess.run(SETUP + r.choice(['git merge topic', 'git cherry-pick side~1 topic~2 side', 'git rebase main topic', 'git revert --no-edit topic~2 main']), shell=True, cwd=d, env=ENV, capture_output=True)
        busy = in_progress(d)
        fs = [os.path.join(d, '.git', p) for p in ('MERGE_HEAD', 'MERGE_MSG', 'MERGE_MODE', 'CHERRY_PICK_HEAD', 'REVERT_HEAD', 'ORIG_HEAD')]
        fs += [os.path.join(p, f) for q in ('sequencer', 'rebase-merge') for p, _, x in os.walk(d + '/.git/' + q) for f in x]
        f = r.choice([x for x in fs if os.path.exists(x)])
        v = bytearray(open(f, 'rb').read())
        for _ in range(r.randint(1, 3)):
            k = r.randint(0, len(v))
            v[k:k + r.randint(0, 45)] = bytes(r.randrange(256) for _ in range(r.randint(0, 5)))
        with open(f, 'wb') as o:
            o.write(bytes(v))
        if r.random() < .6:
            run(['git', 'add', '-A'], d)
        a = [busy, r.choice(['--continue', '--abort'] + (['--skip'] if busy != 'merge' else []))]
        try:
            m = run([BGIT] + a, d, limit=20)
            check('damage', 0 <= m[0] < 134, f'seed {seed} {a} {f}', m)
        except subprocess.TimeoutExpired:
            check('damage', False, f'seed {seed} {a} {f}: no end')


def build():
    # The packages are shared with others at work: wait for a moment in which everything fits together.
    for target, out in (('bgit.merge.main', BIN), ('bgit.cli.main', BGIT)):
        for k in range(20):
            r = subprocess.run(['blood', '--db', W + '/db', 'build', target, '-o', out], cwd=ROOT, capture_output=True, stdin=subprocess.DEVNULL)
            if r.returncode == 0:
                break
            subprocess.run(['sleep', '15'])
        else:
            print(r.stdout.decode()[-3000:], r.stderr.decode()[-3000:])
            sys.exit('the build fails')


def main():
    os.makedirs(T, exist_ok=True)
    if '--no-build' not in sys.argv:
        build()
    only = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else None
    q = QUICK
    for name, f in (('files', lambda: files(300 if q else 4000)), ('trees', lambda: trees(60 if q else 2000)), ('shapes', shapes), ('options', lambda: options(10 if q else 150)), ('steps', steps), ('autostash', lambda: steps('autostash', AUTOSTASH)), ('octopus', lambda: steps('octopus', OCTOPUS)), ('titles', lambda: steps('titles', TITLES)), ('drivers', lambda: steps('drivers', DRIVERS)), ('hooks', lambda: steps('hooks', HOOKED)),
                    ('rebases', lambda: steps('rebases', REBASES)), ('links', links), ('order', order), ('submodules', lambda: steps('submodules', SUBS)), ('sparse', lambda: steps('sparse', SPARSES)), ('stash', lambda: steps('stash', STASH)), ('rerere', lambda: steps('rerere', RERERE)), ('bisect', lambda: steps('bisect', BISECT)), ('bisections', lambda: bisections(30 if q else 500)), ('cherry', lambda: cherries(8 if q else 100)), ('ranges', lambda: ranges(40 if q else 600)),
                    ('random', lambda: sequences(25 if q else 600)), ('damage', lambda: damage(20 if q else 250)), ('gitgit', lambda: gitgit(300 if q else 10**9))):
        if only is None or name in only:
            f()
            print(f'{name}: {passed.get(name, 0)} passed, {failed.get(name, 0)} failed', flush=True)
    if quirks:
        print(f'{quirks} times git lost staged files, stopped half way or could not go back from a conflict; bgit does not (see NOTES.md)')
    if told:
        print(f'{told} merges or commands that tell of a "directory in the way" where git does not, or the other way round (see NOTES.md)')
    if crashed:
        print(f'{crashed} merges on which git 2.43 itself fails an assertion; bgit refuses them' + (f', but for {answered}' if answered else ''))
    print(f'{sum(passed.values())} passed, {sum(failed.values())} failed')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
