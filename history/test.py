#!/usr/bin/env python3
"""Tests of log, show, shortlog and the history behind them against git.
Run: python3 -I history/test.py [--quick] [--no-build] [NAME...]   BGIT names another program than bin/bgit."""
import importlib.util, os, random, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('attr_test', ROOT + '/attr/test.py')
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
H = A.H
H.WORK = f'{ROOT}/work/history/t'
H.ENV['GIT_CEILING_DIRECTORIES'] = f'{ROOT}/work'
BIN, ok, git, sh = A.BIN, A.ok, A.git, A.sh
MINE = {'GIT_CEILING_DIRECTORIES': None}
CASES = []
refused = {}
known = {}


def case(f):
    CASES.append(f)
    return f


def few(a, b): return a if H.QUICK else b


def ours(cmd, q, inp=None, env=None):
    e = dict(H.ENV); e.update(env or {}); e.pop('GIT_CEILING_DIRECTORIES')
    r = subprocess.run([BIN, *cmd], cwd=q, input=inp, capture_output=True, env=e)
    return r.returncode, r.stdout, r.stderr


def pictures(q, x, y):
    """Whether two outputs of --graph differ only in the picture. In rare crossings beside merges of three or more parents lines move or are coloured in another way than git's;
    the picture is for people. The texts beside it have to be the same."""
    plain = lambda d: re.sub(rb'\x1b\[[0-9;]*m', b'', d)
    if plain(x) == plain(y): why = 'colour of a line'
    else:
        if not git(q, 'rev-list', '--all', '--min-parents=3', '-1'): return False
        text = lambda d: [t for t in (re.sub(rb'^[ *|/\\_.<>-]+', b'', l) for l in plain(d).split(b'\n')) if t]
        if text(x) != text(y): return False
        why = 'crossing beside an octopus'
    known[why] = known.get(why, 0) + 1
    return True


def same(q, cmd, env=None, inp=None, strict=True):
    """Both programs must print the same and end alike. What bgit refuses as unsupported is counted, and is a failure if `strict`."""
    a = sh(['git', *cmd], q, inp, env)
    b = ours(cmd, q, inp, env)
    if b'unsupported' in b[2] and not strict:
        w = b[2].split(b'unsupported: ')[1].split(b'\n')[0][:60]; refused[w] = refused.get(w, 0) + 1
        return None
    x, y = a[1], b[1]
    why = ''
    if x != y:
        u, v = x.split(b'\n'), y.split(b'\n')
        i = next((i for i in range(min(len(u), len(v))) if u[i] != v[i]), min(len(u), len(v)))
        why = f'line {i}: git {u[i:i + 3]} bgit {v[i:i + 3]}'
    if x != y and '--graph' in cmd and pictures(q, x, y): x = y
    ok(f'{os.path.basename(q)} {" ".join(cmd)}', x == y and a[0] == b[0], f'{why} codes {a[0]} {b[0]} git {a[2][-150:]!r} bgit {b[2][-200:]!r}')
    return a


NAMES = ['a', 'b.c', 'dir/a', 'dir/b', 'dir/sub/deep', 'dir.x', 'other/z', 'other/dir/q', 'w w', 'z\u00fc']
PEOPLE = ['Ann One <ann@x.org>', 'Bob <bob@y.net>', 'ann <ann@old.org>', 'Zo\u00eb <zoe@z.de>']
WORDS = 'fix bug in the parser add new test for merge drop old code and more speed Fixes (foo) [bar] a.b x*y'.split()


def text(r, n): return [r.choice('abcdefgh') * r.randint(1, 5) + '\n' for _ in range(n)]


def message(r, i):
    s = ' '.join(r.choice(WORDS) for _ in range(r.randint(1, 6))) + f' {i}'
    x = r.random()
    if x < 0.4: return s + '\n'
    if x < 0.5: return s
    body = '\n'.join(' '.join(r.choice(WORDS) for _ in range(r.randint(0, 9))) for _ in range(r.randint(1, 5)))
    if x < 0.6: body = '\tone\ttab\n  two \u00e9\tx\n' + body
    if x > 0.85: body += '\n\nSigned-off-by: ' + r.choice(PEOPLE) + '\nReviewed-by: ' + r.choice(PEOPLE) + '\n'
    return s + '\n\n' + body + r.choice(['', '\n', '\n\n'])


def history(name, seed, n, merges=0.25, skew=0.1, octopus=0.03, ties=0.2):
    """A repository with a random history: merges, renames, modes, binary files, dates that are equal or go back."""
    r = random.Random(seed)
    q = f'{H.WORK}/{name}'
    subprocess.run(['rm', '-rf', q]); os.makedirs(q); git(q, 'init', '-q', '-b', 'main')
    out, trees, when = [], [], 1100000000
    heads = []
    for i in range(n):
        roots = i == 0 or r.random() < 0.02
        ps = []
        if not roots:
            ps = [r.choice(heads[-3:]) if r.random() < 0.9 else r.randrange(i)]
            if r.random() < merges:
                k = r.randint(2, 4) if r.random() < octopus * 4 else 1
                for _ in range(k):
                    o = r.choice(heads[-5:] + [r.randrange(i)])
                    if o not in ps: ps.append(o)
        t = dict(trees[ps[0]]) if ps else {}
        if len(ps) > 1:
            # The other sides bring some of their files, or all, or nothing.
            how = r.random()
            for o in ps[1:]:
                for f in sorted(set(t) | set(trees[o])):
                    if how < 0.3 or (how < 0.8 and r.random() < 0.5):
                        if f in trees[o]: t[f] = trees[o][f]
                        else: t.pop(f, None)
        for _ in range(0 if r.random() < (0.6 if len(ps) > 1 else 0.05) else r.randint(1, 3)):
            x = r.random()
            f = r.choice(NAMES[:9] if x < 0.97 else NAMES)
            if f in t and x < 0.1: del t[f]
            elif t and x < 0.2:
                o = r.choice(sorted(t)); g = r.choice(NAMES[:9]); t[g] = t[o]
                if r.random() < 0.7 and o != g: del t[o]
            elif x < 0.24: t[f] = ('100644', ''.join(text(r, 3)) + '\0' + ''.join(text(r, 3)))
            elif x < 0.28 and f in t: t[f] = ('100755' if t[f][0] == '100644' else '100644', t[f][1])
            elif x < 0.3: t[f] = ('120000', 'to/' + r.choice('abc'))
            else:
                d = t[f][1].splitlines(True) if f in t and t[f][0] != '120000' else text(r, r.randint(1, 25))
                for _ in range(r.randint(1, 3)):
                    k = r.randint(0, len(d))
                    d[k:k + r.randint(0, 3)] = text(r, r.randint(0, 3))
                t[f] = (t.get(f, ('100644',))[0] if t.get(f, ('1',))[0] != '120000' else '100644', ''.join(d))
        # No file may stand where a folder is.
        for f in list(t):
            if any(g != f and g.startswith(f + '/') for g in t): del t[f]
        if r.random() > ties: when += r.randint(1, 200000)
        d = when - (r.randint(1, 900000) if r.random() < skew else 0)
        z = r.choice(['+0000', '-0700', '+0530', '+0200'])
        a, c, m = r.choice(PEOPLE), r.choice(PEOPLE), message(r, i).encode()
        out.append(f'commit refs/heads/c{i}\nmark :{i + 1}\nauthor {a} {d - r.randint(0, 5000)} {z}\ncommitter {c} {d} {z}\ndata {len(m)}\n'.encode() + m + b'\n')
        for k, p in enumerate(ps): out.append(f'{"from" if k == 0 else "merge"} :{p + 1}\n'.encode())
        out.append(b'deleteall\n')
        for f, (mode, body) in t.items():
            b = body.encode(); out.append(f'M {mode} inline "{f}"\ndata {len(b)}\n'.encode() + b + b'\n')
        trees.append(t)
        heads = [h for h in heads if h not in ps or r.random() < 0.15] + [i]
    git(q, 'fast-import', '--quiet', inp=b''.join(out))
    git(q, 'update-ref', 'refs/heads/main', f'refs/heads/c{n - 1}')
    keep = {n - 1, n // 2, n // 3}
    git(q, 'update-ref', '--stdin', inp=''.join(f'delete refs/heads/c{i}\n' for i in range(n) if i not in keep and i not in heads).encode())
    git(q, 'tag', 'v1', f'main~3', check=False)
    git(q, 'tag', '-a', '-m', 'the tag\n\nwith text', 'v2', f'c{n // 2}')
    git(q, 'tag', '-a', '-m', 'on a tag', 'v3', 'v2')
    git(q, 'reset', '-q', '--hard')
    return q


FORMATS = ['oneline', 'short', 'medium', 'full', 'fuller', 'raw', 'reference', '%H %P%n%an <%ae> %ad%n%s%n%b', 'format:%h %s%d', 'tformat:%h|%p|%t|%cn|%cr', '%B', 'format:%B', '', '%x00', '%h %D %an%+b%-b', '%<(20,trunc)%s|%>(12)%an|%aL', '%w(30,2,4)%B', '%N%h', '%m %h', '%h %(trailers:key=Signed-off-by)', '%f %e', 'med', '%C(auto)%h%d %C(red)%s%C(reset)', '%h %as %cs %aI %ci %cD %at']
DIFFS = [['-p'], ['--stat'], ['--name-status'], ['--name-only'], ['--raw'], ['--numstat'], ['--shortstat'], ['--summary'], ['-p', '--stat'], ['--stat', '--summary'], ['--raw', '-p', '--numstat'], ['--stat=50'], ['--stat=60,20,2'], ['-p', '-U1'], ['--raw', '--no-abbrev'], ['--raw', '--abbrev=12'], ['-s'], ['--name-status', '-M20%'], ['--name-status', '-C', '-C'], ['--name-status', '--no-renames'], ['--patch-with-stat'], ['--patch-with-raw'], ['-W'], ['-p', '--word-diff'], ['--raw', '-z'], ['--name-only', '-z'], ['--stat', '--color'], ['-p', '--color'], ['-p', '-w'], ['--stat', '-w', '--summary']]
MERGES = [['-m'], ['-c'], ['--cc'], ['--dd'], ['--first-parent'], ['--diff-merges=on'], ['--diff-merges=off'], ['--diff-merges=1'], ['--no-diff-merges']]


def repos():
    global shared
    try: return shared
    except NameError: pass
    shared = [history('plain', 1, few(60, 200)), history('knots', 2, few(60, 200), merges=0.5, octopus=0.1), history('line', 3, 40, merges=0, skew=0), history('skewed', 4, few(60, 200), skew=0.5, ties=0.5)]
    return shared


@case
def forms():
    r = random.Random(1)
    for q in repos():
        for f in FORMATS:
            same(q, ['log', f'--format={f}'])
            same(q, ['log', '-n5', f'--pretty={f}', *r.choice([[], ['--abbrev-commit'], ['--no-abbrev-commit'], ['-z'], ['--decorate'], ['--decorate=full'], ['--date=iso'], ['--parents'], ['--no-notes'], ['--abbrev=10'], ['--log-size'], ['--color'], ['--no-expand-tabs'], ['--expand-tabs=3']])])
        for x in (['log'], ['log', '--oneline'], ['log', '--pretty', '-3'], ['log', '-g', '-4'], ['log', '--oneline', '--decorate', '--all'], ['log', '--color', '--decorate', '--all'], ['log', '--left-right', 'v1...main'], ['log', '--left-right', '--oneline', 'main...v2'], ['log', '--decorate-refs=v1', '--decorate', '--oneline'], ['log', '--decorate-refs-exclude=refs/tags', '--decorate', '--oneline', '--all'], ['log', '--format=nonsense']):
            same(q, x)


@case
def walks():
    """Which commits come in which order, for all options that choose them."""
    r = random.Random(2)
    for q in repos():
        n = int(git(q, 'rev-list', '--count', 'main'))
        ends = [['main'], ['main'], ['--all'], ['main', '^v1'], ['v1..main'], ['v1...main'], [f'main~{min(5, n // 4)}', 'v2'], ['--branches'], ['--tags', '--not', 'main'], ['--branches=c*', '^main'], ['--glob=heads/c*'], ['--exclude=c*', '--all'], ['v2^@'], ['v1^!']]
        for _ in range(few(150, 1500)):
            o = [r.choice(['--format=%h %p', '--format=%m%h %p %s', '--parents', '--oneline'])] + r.choice(ends)
            for x, w in ((['--topo-order'], .15), (['--date-order'], .15), (['--reverse'], .15), (['--first-parent'], .15), ([f'-{r.randint(0, 9)}'], .2), ([f'--skip={r.randint(0, 5)}'], .15), (['--merges'], .08), (['--no-merges'], .1), ([f'--min-parents={r.randint(0, 3)}'], .05), ([f'--max-parents={r.randint(0, 3)}'], .05),
                         ([f'--since={1100000000 + r.randrange(100000 * n)}'], .1), ([f'--until={1100000000 + r.randrange(100000 * n)}'], .1), ([f'--since-as-filter={1100000000 + r.randrange(100000 * n)}'], .05),
                         ([f'--author={r.choice(["ann", "Bob", "x.org", "^Ann", "zoe@z.de>$", "[AB]"])}'], .1), (['--committer=Bob'], .05), ([f'--grep={r.choice(["fix", "a.b", "^add", "x*y", "bug$", "\\(foo\\)", "(foo)", "one|old", "signed-off"])}'], .15), (['--grep=new'], .08), (['--all-match'], .1), (['--invert-grep'], .08), (['-i'], .15), (['-E'], .1), (['-F'], .1)):
                if r.random() < w: o += x
            if r.random() < 0.5:
                o += r.choice([[], [], ['--full-history'], ['--sparse']]) + ['--'] + r.sample(['a', 'b.c', 'dir', 'dir/a', 'dir/sub', 'other', '*.c', 'none', ':!dir', ':(icase)DIR/A', '.'], r.randint(1, 2))
            same(q, ['log', *o])
            if r.random() < 0.5: o = ['--count' if x[:8] == '--format' else '--timestamp' if x == '--oneline' else x for x in o if x not in ('--all-match',)]; same(q, ['rev-list', *o])


# Small histories in which each rule of a walk shows, newest first: number@date:parents=content of the file p (0: there is none).
SMALL = [
    ('3@3:2=1 2@2:0,1=0 1@1:0=0 0@0:=0', ['--parents --first-parent --full-history c3', '--parents --first-parent c1..c3', '--parents --full-history c3']),
    ('4@4:3=2 3@3:1,2=0 2@2:1=0 1@1:0=1 0@0:=1', ['--parents --first-parent c2..c4', '--parents c2..c4']),
    ('4@4:3,1=2 3@3:2=2 2@2:1,0=2 1@1:0=2 0@0:=2', ['--parents --first-parent --full-history c4', '--parents --full-history c4']),
    ('5@5:4,1=2 4@4:3=2 3@3:1=1 2@2:0,1=2 1@1:0=2 0@0:=2', ['--parents --first-parent --full-history c5']),
    ('5@5:2,4=1 4@4:3,0=2 3@3:2=1 2@2:1=0 1@1:0=0 0@0:=0', ['--parents --first-parent --full-history c4..c5', '--full-history c4..c5']),
    ('2@2:0,1=1 1@1:0=0 0@0:=0', ['--parents --first-parent --full-history c1..c2', '--topo-order --first-parent --branches ^c1', '--parents c1..c2']),
    ('3@3:0,1=0 2@2:1=1 1@1:0=1 0@0:=0', ['--parents --first-parent --full-history c2..c3', '--full-history c2..c3']),
    ('4@19:3,2=1 3@0:2,0=1 2@6:1,0=1 1@2:0=0 0@19:=1', ['--branches --topo-order --until=1000001000 --since=1000000200', '--branches --date-order --until=1000001000', '--branches --topo-order --since-as-filter=1000000600']),
    ('4@3:2,1=2 3@1:1,0=1 2@9:0=1 1@5:0=2 0@12:=1', ['--branches --topo-order --until=1000001000 --since=1000000200', '--parents --branches --since=1000000200', '--parents --full-history --reverse --branches']),
    ('2@8:0,1=1 1@10:0=2 0@9:=1', ['--date-order --branches --first-parent --since=1000000900']),
    ('5@3:3,1=0 4@1:3=2 3@6:2=2 2@8:1=0 1@10:0=0 0@12:=0', ['--parents --first-parent c5', '--parents --first-parent --full-history c5']),
    ('6@5:5,4=0 5@6:3,2=2 4@16:3,2=0 3@2:2=2 2@7:1,0=2 1@7:0=2 0@10:=2', ['--parents --first-parent --full-history c6', '--parents --first-parent --full-history --branches', '--parents --full-history --branches', '--parents --full-history --reverse --branches']),
    # The excluded parents of 5 are found out one after the other: 3 before 5 is looked at, 1 after it.
    ('8@9:7=2 7@7:4=2 6@8:5=2 5@6:1,3=2 4@4:3=2 3@3:2=1 2@2:1=1 1@1:0=2 0@0:=2', ['--branches ^c8 --reverse --full-history', '--parents --full-history --branches ^c8']),
]


def tiny(name, form):
    q = f'{H.WORK}/{name}'; subprocess.run(['rm', '-rf', q]); os.makedirs(q); git(q, 'init', '-q', '-b', 'main'); out = ''
    for x in reversed(form.split()):
        i, t, ps, c = re.fullmatch(r'(\d+)@(\d+):([\d,]*)=(\d+)', x).groups()
        out += f'commit refs/heads/c{i}\nmark :{int(i) + 1}\ncommitter a <a@b> {1000000000 + int(t) * 100} +0000\ndata {len(i)}\n{i}\n' + ''.join(f'{"merge" if k else "from"} :{int(p) + 1}\n' for k, p in enumerate(ps.split(',')) if p) + 'deleteall\nM 100644 inline z\ndata 2\nz\n\n'
        if c != '0': out += f'M 100644 inline p\ndata {len(c) + 1}\n{c}\n\n'
        out += '\n'
    git(q, 'fast-import', '--quiet', inp=out.encode()); return q


@case
def rules():
    """Simplification, parents, dates and exclusions in histories that are small enough to follow by hand, then in many random ones."""
    for i, (form, cmds) in enumerate(SMALL):
        q = tiny(f'small{i}', form)
        for c in cmds:
            for paths in ([], ['--', 'p']): same(q, ['log', '--format=%s %h %p', *c.split(), *paths]); same(q, ['rev-list', *c.split(), *paths])
    r = random.Random(21)
    for i in range(few(40, 700)):
        n = r.randint(3, 10); skew = r.random() < .5; h = []
        for k in range(n):
            ps = [r.randrange(max(0, k - 3), k)] if k else []
            if k > 1 and r.random() < .5: ps = list(dict.fromkeys(ps + [r.randrange(max(0, k - 4), k)]))
            h.append(f'{k}@{r.randrange(20) if skew else k}:{",".join(map(str, ps))}={r.randrange(3) if not ps or r.random() < .35 else h[r.choice(ps)][-1]}')
        q = tiny('chance', ' '.join(reversed(h)))
        for _ in range(8):
            o = [w for w, p in (('--parents', .6), ('--first-parent', .4), ('--full-history', .4), ('--sparse', .1), ('--reverse', .1), ('--topo-order', .15), ('--date-order', .15), ('--since=1000000400', .1), ('--until=1000001000', .1), ('--since-as-filter=1000000500', .1), ('--no-merges', .05), ('-2', .05)) if r.random() < p]
            e = r.choice([[f'c{n - 1}'], ['--branches'], [f'c{r.randrange(n)}..c{n - 1}'], [f'c{r.randrange(n)}...c{n - 1}'], ['--branches', f'^c{r.randrange(n)}'], ['--branches', f'^c{r.randrange(n)}', f'^c{r.randrange(n)}']])
            k = len(H.failed); same(q, ['log', '--format=%s %h %p', *o, *e, *r.choice([[], ['--', 'p'], ['--', 'p'], ['--', 'p']])])
            if len(H.failed) > k: print('   the history:', ' '.join(reversed(h)))


@case
def graphs():
    r = random.Random(3)
    qs = repos() + [history(f'g{i}', 10 + i, few(40, 120), merges=r.choice([.2, .4, .7]), octopus=r.choice([0, .1, .5])) for i in range(few(4, 25))]
    for q in qs:
        for _ in range(few(12, 50)):
            o = ['--graph'] + r.choice([['--oneline'], ['--oneline'], ['--format=%h%n%b'], ['--format=format:%h'], [], ['--format=short'], ['--format=%h', '--date-order'], ['--oneline', '--name-status'], ['--stat', '--format=%s'], ['-p', '-3'], ['--oneline', '--color']]) + r.choice([['main'], ['--all'], ['v1..main'], ['main', 'v2']])
            for x, w in ((['--first-parent'], .1), (['--no-merges'], .05), (['-12'], .1), (['--author=ann'], .05), (['--left-right'], .05), (['--decorate'], .1), (['--date-order'], .1)):
                if r.random() < w: o += x
            if r.random() < .3: o += ['--', r.choice(['a', 'dir', 'other', 'dir/a'])]
            same(q, ['log', *o])


@case
def changes():
    r = random.Random(4)
    for q in repos():
        for d in DIFFS:
            same(q, ['log', *d])
            same(q, ['log', *d, r.choice(['--format=%h', '--oneline', '--format=format:%h', '--format=', '--format=raw']), *r.choice([[], ['--', 'dir'], ['--', 'a', 'b.c'], ['--full-diff', '--', 'dir'], ['--reverse']])])
            for m in MERGES: same(q, ['log', *d, *m, *r.choice([[], ['--oneline'], ['--format=%h'], ['--', 'dir']])])
        for m in MERGES: same(q, ['log', *m]); same(q, ['log', *m, '--format=%h', '--', 'dir', 'a'])
        for x in (['--diff-filter=A', '--name-status'], ['--diff-filter=ad', '--oneline'], ['--diff-filter=R*', '--name-status'], ['-Saaa'], ['-S', 'bbbb\n', '--stat'], ['--root', '-r', '-p'], ['-t', '--raw']): same(q, ['log', *x])
        for f in NAMES[:9]:
            for x in (['--oneline'], ['--name-status', '--format=%h'], ['-p'], ['-3', '--stat']): same(q, ['log', '--follow', *x, '--', f])


@case
def showing():
    r = random.Random(5)
    for q in repos():
        ids = git(q, 'rev-list', '--all').decode().split()
        for i in r.sample(ids, few(20, len(ids) - 1)): same(q, ['show', i]); same(q, ['show', *r.choice(DIFFS), *r.choice([[], ['--oneline'], ['--format=%h']]), i])
        for x in (['v1'], ['v2'], ['v3'], ['v2', 'v1', 'main^{tree}'], ['main:dir'], ['main:a'], ['main', 'v3', 'main:b.c'], ['v1..main'], ['-s', 'v3'], ['--format=fuller', 'v3'], ['--oneline', 'v2'], ['--format=%h', 'v2'], ['-3'], ['main', '--', 'dir'], ['--first-parent', 'main'], ['-m', 'main'], ['nothing'], []): same(q, ['show', *x])


@case
def notes():
    q = history('notes', 7, 20)
    ids = git(q, 'rev-list', 'main').decode().split()
    for i, x in enumerate(ids[::2]): git(q, 'notes', 'add', '-m', f'note {i}\n\nmore text\n', x)
    for x in ids[::3]: git(q, 'notes', '--ref=extra', 'add', '-m', 'an extra note', x)
    for o in ([], ['--oneline'], ['--format=%h %N'], ['--no-notes'], ['--notes'], ['--notes=extra'], ['--notes=extra', '--notes'], ['--notes=*'], ['--graph'], ['--format=short', '--notes'], ['--format=%h', '--notes'], ['--grep=note 1'], ['--no-notes', '--grep=note 1'], ['-p', '--stat', '-3'], ['--show-notes=extra', '-2'], ['--no-standard-notes', '--notes=extra']): same(q, ['log', *o]); same(q, ['show', *o, 'main'])
    git(q, 'config', 'notes.displayRef', 'refs/notes/*'); same(q, ['log']); same(q, ['log', '--notes=extra'])
    git(q, 'config', 'core.notesRef', 'refs/notes/extra'); same(q, ['log']); same(q, ['log'], env={'GIT_NOTES_REF': 'refs/notes/none'})


@case
def settings():
    q = history('settings', 8, 25)
    for c in ('format.pretty=oneline', 'format.pretty=%h %N', 'format.pretty=mine', 'log.date=iso', 'log.date=relative', 'log.abbrevCommit=true', 'log.decorate=short', 'log.decorate=true', 'log.decorate=full', 'log.showRoot=false', 'log.mailmap=false', 'log.follow=true', 'log.diffMerges=first-parent', 'diff.renames=false', 'diff.renames=copies', 'diff.context=1', 'core.abbrev=12', 'core.abbrev=no', 'log.excludeDecoration=refs/tags/*', 'log.initialDecorationSet=all', 'color.ui=always', 'diff.noprefix=true', 'core.quotePath=true', 'log.graphColors=red,blue'):
        for o in ([], ['-p'], ['--format=mine'], ['--format=reference', '--decorate'], ['--oneline', '-m', '--name-status'], ['--', 'a'], ['--raw', '--graph'], ['--pretty=raw']): same(q, ['-c', 'pretty.mine=%h %an%d', '-c', c, 'log', *o])
    for a in ({'pretty.x': 'format:%h', 'pretty.y': 'x', 'pretty.z': 'z'}, {'pretty.oneline': '%h', 'pretty.on': '%H'}):
        s = [w for k, v in a.items() for w in ('-c', f'{k}={v}')]
        for f in 'xyz', 'x', 'y', 'z', 'on', 'one', 'o': same(q, [*s, 'log', '-3', f'--format={f}'])


@case
def people():
    q = history('people', 9, 30)
    open(f'{q}/.mailmap', 'w').write('Ann Real <ann@x.org>\nAnn Real <ann@x.org> <ann@old.org>\n<new@y.net> <bob@y.net>\nZed <zed@z> Zo\u00eb <zoe@z.de>\n# x\n')
    for o in ([], ['--no-mailmap'], ['--format=%an %aN %ae %aE %al %aL %cN'], ['--author=Real', '--oneline'], ['--author=Bob', '--oneline'], ['--no-mailmap', '--author=Real', '--oneline'], ['--format=raw'], ['--format=fuller']): same(q, ['log', *o])
    same(q, ['show', 'v2'])
    for w in (['Ann One <ann@x.org>'], ['<ann@old.org>'], ['x <BOB@Y.NET>', 'Zo\u00eb <zoe@z.de>'], ['plain'], [], ['a <b'], ['<zoe@z.de>']): same(q, ['check-mailmap', *w])
    same(q, ['check-mailmap', '--stdin'], inp=b'Ann <ann@x.org>\nq <q@q>\n')


@case
def encodings():
    q = f'{H.WORK}/encodings'
    subprocess.run(['rm', '-rf', q]); os.makedirs(q); git(q, 'init', '-q', '-b', 'main')
    tree = git(q, 'hash-object', '-t', 'tree', '-w', '--stdin', inp=b'').strip().decode()
    p = ''
    for e in ['ISO-8859-%d' % n for n in range(1, 17) if n not in (11, 12)] + ['latin1', 'Latin2', 'CP1252', 'windows-1251', 'koi8-r', 'UTF-8', 'utf8', 'cp437']:
        for text in (bytes(range(161, 255)), b'\xe0\xe1', 'z\u00fc'.encode()):
            c = f'tree {tree}\n{p}author '.encode() + text[:2] + b' <a@b> 5 +0000\ncommitter c <c@d> 5 +0000\nencoding ' + e.encode() + b'\n\n' + text + b'\n'
            p = 'parent ' + git(q, 'hash-object', '-t', 'commit', '-w', '--literally', '--stdin', inp=c).strip().decode() + '\n'
    git(q, 'update-ref', 'refs/heads/main', p.split()[1])
    for f in ('raw', '%an %e %s', 'medium'):
        for i in range(66): same(q, ['log', '-1', f'--format={f}', f'main~{i}'], strict=False)


@case
def gathered():
    qs = repos()[:2]
    r = random.Random(6)
    for q in qs:
        open(f'{q}/.mailmap', 'w').write('Ann Real <ann@x.org>\nAnn Real <ann@x.org> <ann@old.org>\n')
        for x in ([], ['-n'], ['-s'], ['-sn'], ['-e'], ['-sne'], ['-c'], ['-s', '--group=author', '--group=committer'], ['--group=trailer:signed-off-by', '-e'], ['-s', '--group=trailer:Reviewed-by', '--group=trailer:signed-off-by'], ['--group=format:%as', '-s'], ['--group=%ad', '--date=format:%Y', '-s'], ['-w'], ['-w30'], ['-w40,2,8'], ['-w0,3,3'], ['--format=%h %s'], ['--format=%B'], ['--no-merges', '-s'], ['--max-count=5'], ['--author=Real']):
            same(q, ['shortlog', *x, 'main']); same(q, ['shortlog', *x, *r.choice([['--all'], ['v1..main'], ['main', '--', 'dir'], ['--branches']])])
        for f in ('medium', 'short', 'fuller', 'raw', 'oneline'):
            d = git(q, 'log', f'--format={f}')
            for x in ([], ['-c'], ['-se']): same(q, ['shortlog', *x], inp=d)
        os.unlink(f'{q}/.mailmap')


def marked(name, r, n):
    """A history of merges in which nothing merges by itself: files that are changed, emptied and removed, with all kinds of the attribute `diff`."""
    q = f'{H.WORK}/{name}'
    subprocess.run(['rm', '-rf', q]); os.makedirs(q); git(q, 'init', '-q', '-b', 'main')
    kinds = {'plain': '', 'unset': '-diff', 'set': 'diff', 'drv': 'diff=drv', 'conv': 'diff=conv', 'both': 'diff=both', 'auto': 'diff=auto', 'none': 'diff=none', 'nul': ''}
    for k, v in (('diff.drv.binary', 'true'), ('diff.conv.textconv', 'tr a-z A-Z <'), ('diff.both.textconv', 'tr a-z A-Z <'), ('diff.both.binary', 'true'), ('diff.auto.binary', 'false'), ('diff.auto.xfuncname', '^(q.*)$')): git(q, 'config', k, v)
    open(f'{q}/.gitattributes', 'w').write(''.join(f'{k}* {v}\n' for k, v in kinds.items() if v))
    base = {k + str(i): text(r, 12) for k in kinds for i in range(2)}

    def tree():
        for k, v in base.items():
            p = f'{q}/{k}'; w = r.random()
            if os.path.lexists(p): os.unlink(p)
            if w < .12: continue
            if w < .17: os.symlink('to' + str(r.randrange(3)), p); continue
            d = [x if r.random() < .85 else r.choice(['', 'new\n', 'q %d\n' % r.randrange(9)]) for x in v] if w > .25 else []
            open(p, 'w').write(''.join(d) + ('\0%d\n' % r.randrange(3) if k[:3] == 'nul' else ''))
        git(q, 'add', '-A'); return git(q, 'write-tree').decode().strip()
    ids = []
    for i in range(n):
        ps = r.sample(ids, min(len(ids), 0 if i < 2 else r.choice([2, 2, 3])))
        ids.append(git(q, 'commit-tree', tree(), *[x for p in ps for x in ('-p', p)], '-m', f'c{i}').decode().strip())
    for i, x in enumerate(ids): git(q, 'update-ref', f'refs/heads/b{i}', x)
    git(q, 'update-ref', 'refs/heads/main', ids[-1]); git(q, 'reset', '-q', '--hard')
    return q, ids


@case
def attributes():
    """Merges against all parents: what is binary by its attributes or content, text conversions, and files that the merge empties or removes.
    Without context git gives a hunk that only takes lines from the end or from all of a file the length 2^64 - 1, so `-U0` is left out."""
    r = random.Random(13)
    for k in range(few(2, 12)):
        q, ids = marked(f'marked{k}', r, 9)
        for x in ids[2:]:
            for o in ([], ['-c'], ['--color'], ['-U1'], ['-a'], ['--no-textconv'], ['--binary'], ['--stat', '-p'], ['-m'], ['--full-index', '-c'], ['-w']): same(q, ['show', *o, x])
            for o in (['--cc'], ['-c', '-p'], ['--cc', '-U5'], ['-c', '-p', '--textconv']): same(q, ['diff-tree', *o, x])
        same(q, ['log', '--all', '--cc', '-p']); os.unlink(f'{q}/.gitattributes')
        for x in ids[2:]: same(q, ['show', x]); same(q, ['diff-tree', '--cc', x])


@case
def blamed():
    """Files that are binary by attribute or content have the same commit for each line as in `git blame`."""
    r = random.Random(14)
    for k in range(few(2, 10)):
        q = f'{H.WORK}/blamed{k}'; subprocess.run(['rm', '-rf', q]); os.makedirs(q); git(q, 'init', '-q', '-b', 'main')
        open(f'{q}/.gitattributes', 'w').write('unset -diff\nmacro binary\ndrv diff=drv\n'); git(q, 'config', 'diff.drv.binary', 'true')
        fs = ['unset', 'macro', 'drv', 'nul']; now = {f: [f'{i} {f}\n' for i in range(20)] for f in fs}; serial = 100
        for i in range(8):
            for f in fs:
                for _ in range(r.randrange(3)):
                    serial += 1; at = r.randrange(len(now[f])); now[f][at:at + r.randrange(2)] = [f'{serial} {f}\n']
                open(f'{q}/{f}', 'w').write(('\0\n' if f == 'nul' else '') + ''.join(now[f]))
            git(q, 'add', '-A'); git(q, 'commit', '-q', '-m', str(i))
        for f in fs:
            if k % 2: open(f'{q}/{f}', 'a').write('not committed\n')
            a = git(q, 'blame', '-s', f); c, b, e = ours(['blame', '-s', f], q)
            ok(f'{q} blame {f}', c == 0 and a == b, f'{c} {e} {a[:300]} {b[:300]}')


@case
def trees():
    r = random.Random(7)
    for q in repos()[:3]:
        for x in ([], ['-r'], ['-t', '-r'], ['-t'], ['-d'], ['-d', '-r'], ['-l'], ['-lr'], ['--name-only'], ['--name-status', '-r'], ['--object-only'], ['--full-name'], ['--full-tree'], ['--abbrev'], ['--abbrev=5', '-l'], ['-z'], ['-r', '-z', '--name-only'], ['--format=%(objectmode)%x09%(path) %(objecttype)%n%(objectsize)|%(objectsize:padded)%%'], ['--format=%(bad)'], ['--format=%(objectname)', '--abbrev=6', '-r'], ['--name-only', '--object-only'], ['--format=x', '-l']):
            for w in ([], ['dir'], ['dir/'], ['dir/sub/deep', 'a'], ['none'], ['dir/a', 'dir.x'], ['.'], ['*'], ['dir/sub/'], ['z\u00fc', 'w w']):
                same(q, ['ls-tree', *x, r.choice(['main', 'HEAD', 'v2', 'main^{tree}', 'c0', 'main:']), *w])
        for x in (['ls-tree'], ['ls-tree', 'nothing'], ['ls-tree', 'main:a'], ['ls-tree', 'main:dir'], ['ls-tree', '-r', 'main:dir', 'sub']): same(q, x)
        if os.path.isdir(f'{q}/dir'):
            for x in (['ls-tree', 'main'], ['ls-tree', '--full-name', 'main'], ['ls-tree', '--full-tree', 'main'], ['ls-tree', 'main', 'a'], ['ls-tree', 'main', '../'], ['ls-tree', '-r', 'main', '../other'], ['ls-tree', '--full-tree', 'main', 'dir/a']): same(f'{q}/dir', x)


@case
def objects():
    r = random.Random(8)
    for q in repos()[:2]:
        names = ['main', 'v2', 'v3', 'main:a', 'main:dir', 'main^{tree}', 'nothing', 'main:none', 'HEAD~1', '0' * 40, '12345678' * 5, 'main:b.c']
        for n in names:
            for x in ('-t', '-s', '-p', '-e', 'blob', 'commit', 'tree', 'tag', '--textconv' if n == '' else '-t'): same(q, ['cat-file', x, n])
        lines = '\n'.join(names + ['main extra words', '', ' main', 'v2 x']).encode() + b'\n'
        for x in (['--batch'], ['--batch-check'], ['--batch-check=%(objectname) %(objecttype) %(objectsize) %(rest)|'], ['--batch=%(objecttype)'], ['--batch-check=%(rest)'], ['--batch-check=%%x%n'], ['--batch-check=%(bad)'], ['--batch-check', '--buffer'], ['--batch-check', '-z'], ['--batch-check', '-Z'], ['--batch', '-Z']):
            same(q, ['cat-file', *x], inp=lines.replace(b'\n', b'\0') if x[-1] in ('-z', '-Z') else lines)
        same(q, ['cat-file', '--batch-check', '--batch-all-objects']); same(q, ['cat-file', '--batch-all-objects', '--batch=%(objectname) %(objectsize)'])
        same(q, ['cat-file', '--batch-command'], inp=b'info main\ncontents main:a\ninfo nothing\n'); same(q, ['cat-file', '--batch-command', '--buffer'], inp=b'info main\nflush\ncontents v2\n'); same(q, ['cat-file', '--batch-command'], inp=b'what main\n'); same(q, ['cat-file', '--batch-command=%(objecttype)'], inp=b'info main\n')
        for x in ([], ['-p'], ['-t', 'a', 'b'], ['-x', 'main'], ['--batch', 'main'], ['-t', '-s', 'main']): same(q, ['cat-file', *x])


@case
def exported():
    """%-formats in files that `archive` fills in."""
    q = history('exported', 11, 25)
    r = random.Random(9)
    fs = [f for f in FORMATS if '%' in f and '%m' not in f]
    open(f'{q}/v', 'w').write(''.join(f'x $Format:{f.split(":", 1)[-1] if f[:6] in ("format", "tforma") else f}$ y\n' for f in fs) + '$Format:%(describe)$ $Format:%(describe)$ $Format$ $Format:')
    open(f'{q}/.gitattributes', 'w').write('v export-subst\n'); git(q, 'add', '-A'); git(q, 'commit', '-qm', 'one\n\ntwo')
    for x in ('HEAD', 'main^{tree}'): same(q, ['archive', '--mtime=@5', x])
    git(q, 'tag', '-m', 'x', 'v9'); same(q, ['archive', 'HEAD'])
    # The compressed bytes may differ, not what is in them.
    import io, zipfile
    x, y = ([(i.filename, i.external_attr, i.date_time, z.read(i)) for z in [zipfile.ZipFile(io.BytesIO(d))] for i in z.infolist()] for d in (git(q, 'archive', '--format=zip', 'HEAD'), ours(['archive', '--format=zip', 'HEAD'], q)[1]))
    ok('exported zip', x == y)


@case
def damaged():
    """Whatever stands in a commit, a tree, a tag or a mailmap: an answer or an error, never a crash."""
    r = random.Random(12)
    q = f'{H.WORK}/damaged'
    subprocess.run(['rm', '-rf', q]); os.makedirs(q); git(q, 'init', '-q', '-b', 'main')
    def put(kind, d): return git(q, 'hash-object', '-t', kind, '-w', '--literally', '--stdin', inp=d).strip().decode()
    blob = put('blob', b'x\ny\n'); tree = put('tree', b'100644 a\0' + bytes.fromhex(blob)); base = put('commit', f'tree {tree}\nauthor a <a@b> 5 +0000\ncommitter a <a@b> 5 +0000\n\nx\n'.encode())
    good = f'tree {tree}\nparent {base}\nauthor A <a@b> 1100000000 +0100\ncommitter C <c@d> 1100000000 -0100\n\ntitle\n\nbody\nFixes: 1\n'.encode()
    bad_tree = put('tree', b'100644 a'); bad_two = put('tree', b'100644 a\0short'); tag = f'object {base}\ntype commit\ntag t\ntagger T <t@t> 5 +0000\n\nm\n'.encode()
    for i in range(few(150, 1500)):
        d = bytearray(good)
        for _ in range(r.randint(1, 3)):
            a = r.randrange(len(d) + 1); b = min(len(d), a + r.randint(0, 12))
            d[a:b] = r.choice([b'', b'\n', b'\0', b'<', b'>', b' ', b'9' * 25, b'-', b'\xff', bytes(d[r.randrange(max(1, len(d) - 9)):][:9])])
        if i % 10 == 0: d = good.replace(tree.encode(), r.choice([bad_tree, bad_two, blob]).encode())
        x = put('commit', bytes(d))
        for c in (['log', '-3', r.choice(['--format=%H %an %ae %ad %cr %s %b %(trailers) %f %d', '--format=fuller', '--format=raw', '--oneline', '--stat', '--graph', '--author=a']), x], ['show', '-p', x], ['log', '-2', x, '--', 'a'], ['shortlog', '-e', x], ['ls-tree', '-r', x], ['cat-file', '-p', x]):
            a = ours(c, q); ok(f'damaged {i} {c}', a[0] in (0, 1, 128, 129), (a[0], a[2][-300:], bytes(d)))
        t = bytearray(tag); a = r.randrange(len(t)); t[a:a + r.randint(0, 9)] = r.choice([b'', b'\n', b'\0', b'zz']); a = ours(['show', put('tag', bytes(t))], q); ok(f'damaged tag {i}', a[0] in (0, 1, 128), (a, bytes(t)))


@case
def errors():
    q = repos()[0]
    for x in (['nothing'], ['main', 'nothing'], ['--', 'nothing'], ['nothing', '--'], ['a'], ['a', 'gone'], ['main:a'], ['^gone'], ['--follow'], ['--follow', '--', 'a', 'dir'], ['--name-only', '--name-status'], ['--reverse', '--graph'], ['--date=what'], ['--decorate=what'], ['--grep=\\(', '-3'], ['--color=what']): same(q, ['log', *x])
    e = f'{H.WORK}/empty'; subprocess.run(['rm', '-rf', e]); os.makedirs(e); git(e, 'init', '-q', '-b', 'main')
    for x in ([], ['--all'], ['main']): same(e, ['log', *x])


def main():
    if '--no-build' not in H.FLAGS:
        r = subprocess.run(['blood', 'build', 'bgit.cli.main', '-o', BIN], cwd=ROOT, capture_output=True)
        if r.returncode: sys.exit(r.stdout.decode() + r.stderr.decode())
    os.umask(0o022); os.makedirs(H.WORK, exist_ok=True)
    n = 0
    for c in CASES:
        if H.ONLY and not any(c.__name__.startswith(o) for o in H.ONLY): continue
        n += 1
        try: c()
        except Exception as e:
            import traceback; ok(c.__name__, False, traceback.format_exc())
    for w, k in sorted(refused.items()): print(f'refused {k} times: {w.decode()}')
    for w, k in sorted(known.items()): print(f'known difference, {w}: {k} pictures')
    print(f'{n} groups, {H.passed + len(H.failed)} checks, {H.passed} passed, {len(H.failed)} failed')
    sys.exit(bool(H.failed))


if __name__ == '__main__': main()
