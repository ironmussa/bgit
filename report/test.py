#!/usr/bin/env python3
"""Tests of status and commit against git. Run: python3 -I report/test.py [--quick] [--no-build] [NAME...]   BGIT names another program than bin/bgit."""
import importlib.util, os, random, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('history_test', ROOT + '/history/test.py')
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
H = T.H
H.WORK = f'{ROOT}/work/report/t'
BIN, ok, git, sh, ours, few = T.BIN, T.ok, T.git, T.sh, T.ours, T.few
CASES = []


def case(f):
    CASES.append(f)
    return f


def same(q, cmd, env=None, inp=None, cwd='', edit=None):
    a, b = sh(['git', *cmd], f'{q}/{cwd}', inp, env), ours(cmd, f'{q}/{cwd}', inp, env)
    x, y = (edit(a[1]), edit(b[1])) if edit else (a[1], b[1])
    why = ''
    if x != y:
        u, v = x.split(b'\n'), y.split(b'\n')
        i = next((i for i in range(min(len(u), len(v))) if u[i] != v[i]), min(len(u), len(v)))
        why = f'line {i}: git {u[i:i + 3]} bgit {v[i:i + 3]}'
    ok(f'{os.path.basename(q)} {cwd} {" ".join(cmd)}', x == y and a[0] == b[0], f'{why} codes {a[0]} {b[0]} git {a[2][-150:]!r} bgit {b[2][-200:]!r}')
    return a


def fresh(name):
    q = f'{H.WORK}/{name}'
    shutil.rmtree(q, ignore_errors=True); os.makedirs(q); git(q, 'init', '-q', '-b', 'main')
    return q


def put(q, path, d):
    p = f'{q}/{path}'
    if os.path.isdir(p) and not os.path.islink(p): return
    try: os.makedirs(os.path.dirname(p), exist_ok=True)
    except OSError: return
    if os.path.lexists(p): os.unlink(p)
    open(p, 'w').write(d)


NAMES = ['a', 'b.c', 'dir/a', 'dir/b', 'dir/sub/deep', 'dir.x', 'other/z', 'w w', 'z\u00fc', 'q"t', 'other/log.o', 'new/one', 'new/two', 'build/x.o', 'tab\tx']


def body(r): return ''.join(r.choice('abcdefgh') * r.randint(1, 9) + '\n' for _ in range(r.randint(3, 25)))


def mess(q, r, n):
    """Changes of all kinds in the index and the files."""
    for _ in range(n):
        f = r.choice(NAMES); p = f'{q}/{f}'; x = r.random()
        there = os.path.isfile(p) and not os.path.islink(p)
        if x < .3: put(q, f, body(r))
        elif x < .42 and there: open(p, 'a').write(body(r))
        elif x < .5 and there: os.unlink(p)
        elif x < .56 and there:
            g = r.choice(NAMES)
            if g != f and not os.path.isdir(f'{q}/{g}'):
                d = open(p).read(); os.unlink(p); put(q, g, d + r.choice(['', 'more\n']))
        elif x < .6 and there: os.chmod(p, 0o755 if not os.access(p, os.X_OK) else 0o644)
        elif x < .63 and there: os.unlink(p); os.symlink('a', p)
        elif x < .8: git(q, 'add', '-A', '--', f, check=False)
        elif x < .84: git(q, 'add', '-N', '--', f, check=False)
        elif x < .88: git(q, 'rm', '-q', '--cached', '--', f, check=False)
        elif x < .92: git(q, 'add', '-A', check=False)
        elif x < .94: os.makedirs(f'{q}/empty/in', exist_ok=True)
        else: git(q, 'reset', '-q', '--', f, check=False)


FORMS = [[], ['-s'], ['--porcelain'], ['--porcelain=v2'], ['-z'], ['--porcelain=v2', '-z'], ['-sb'], ['--porcelain', '-b'], ['--porcelain=v2', '--branch'], ['-v'], ['-vv'], ['--long']]
MORE = [[], [], ['-uno'], ['-uall'], ['-unormal'], ['--ignored'], ['--ignored=matching'], ['--ignored', '-uall'], ['--ignored=matching', '-uall'], ['--no-renames'], ['--renames'], ['--find-renames=20'], ['-M90%'], ['--show-stash'], ['--ignored', '-uno'], ['--no-ahead-behind']]
SETTINGS = [[], [], [], ['status.renames=copies'], ['diff.renames=false'], ['status.relativePaths=false'], ['core.quotePath=false'], ['advice.statusHints=false'], ['color.ui=always'], ['color.status=always', 'color.status.header=blue', 'color.status.branch=bold green'], ['status.short=true', 'status.branch=true'], ['status.showUntrackedFiles=all'], ['status.showUntrackedFiles=no'], ['status.displayCommentPrefix=true'], ['status.showStash=true'], ['status.aheadBehind=false'], ['core.commentChar=;', 'status.displayCommentPrefix=true'], ['diff.noprefix=true']]
PATHS = [[], [], [], [], ['dir'], ['a'], ['*.c'], [':!dir'], ['new/one', 'other'], ['nothing'], ['build']]


def looks(q, r, n):
    for _ in range(n):
        k = r.choice(SETTINGS)
        cwd = r.choice(['', '', '', 'dir', 'other'])
        if not os.path.isdir(f'{q}/{cwd}'): cwd = ''
        p = r.choice(PATHS)
        same(q, [w for x in k for w in ('-c', x)] + ['status', *r.choice(FORMS), *r.choice(MORE), *(['--', *p] if p else [])], cwd=cwd)


@case
def random_states():
    r = random.Random(1)
    for i in range(few(14, 150)):
        q = fresh(f's{i % 20}')
        put(q, '.gitignore', '*.o\nbuild/\n')
        if r.random() < .85:
            mess(q, r, 25); git(q, 'add', '-A'); git(q, 'commit', '-qm', 'one', '--allow-empty')
            if r.random() < .5:
                git(q, 'branch', 'up'); git(q, 'branch', '-q', '-u', 'up')
                for _ in range(r.randint(0, 2)): git(q, 'commit', '-qm', 'x', '--allow-empty')
                if r.random() < .5:
                    git(q, 'checkout', '-q', 'up'); git(q, 'commit', '-qm', 'y', '--allow-empty'); git(q, 'checkout', '-q', 'main')
                if r.random() < .15: git(q, 'branch', '-qD', 'up')
            if r.random() < .2: put(q, 'a', 'stash me\n'); git(q, 'add', 'a'); git(q, 'stash', '-q')
        mess(q, r, r.choice([0, 2, 6, 15]))
        looks(q, r, few(16, 30))


@case
def in_the_middle():
    """Merges, rebases, cherry-picks, reverts, bisections, am, detached heads, sparse checkouts."""
    def base(name):
        q = fresh(name)
        for i in range(6): put(q, f'f{i}', body(r)); put(q, 'c', f'{i}\n'); git(q, 'add', '-A'); git(q, 'commit', '-qm', f'commit {i}')
        git(q, 'tag', 'v1', 'HEAD~2'); git(q, 'checkout', '-qb', 'side', 'HEAD~3'); put(q, 'c', 'side\n'); put(q, 'f0', 'x\n'); git(q, 'rm', '-q', 'f1'); put(q, 'both', 's\n'); git(q, 'add', '-A'); git(q, 'commit', '-qm', 'side one')
        put(q, 'g', 'g\n'); git(q, 'add', '-A'); git(q, 'commit', '-qm', 'side two'); git(q, 'checkout', '-q', 'main'); put(q, 'f1', 'changed\n'); put(q, 'both', 'm\n'); git(q, 'add', '-A'); git(q, 'commit', '-qm', 'main last')
        return q
    r = random.Random(2)
    allf = [[], ['-s'], ['-sb'], ['--porcelain=v2', '-b'], ['-v'], ['-vv'], ['-uno'], ['--porcelain']]
    def check(q, extra=()):
        for f in allf: same(q, ['status', *f])
        same(q, ['-c', 'advice.statusHints=false', 'status']); same(q, ['-c', 'color.ui=always', 'status'])
    q = base('merge'); git(q, 'merge', 'side', check=False); check(q); put(q, 'c', 'done\n'); git(q, 'add', 'c'); check(q); git(q, 'rm', '-qf', 'f1', check=False); git(q, 'add', '-A'); check(q)
    q = base('pick'); git(q, 'cherry-pick', 'side~1', 'side', check=False); check(q); git(q, 'add', '-A'); check(q); git(q, 'commit', '-qm', 'x'); check(q)
    q = base('revert'); git(q, 'revert', '--no-edit', 'HEAD~2', 'HEAD~1', check=False); check(q); git(q, 'add', '-A'); check(q)
    q = base('rebase'); git(q, 'checkout', '-q', 'side'); git(q, 'rebase', 'main', check=False); check(q); git(q, 'add', '-A'); check(q)
    q = base('apply'); git(q, 'checkout', '-q', 'side'); git(q, 'rebase', '--apply', 'main', check=False); check(q); git(q, 'add', '-A'); check(q)
    for name, todo in (('edit', 's/^pick/edit/'), ('break', '2s/^/break\\n/'), ('exec', '2s/^/exec false\\n/'), ('label', '1s/^/label x\\n/;2s/^/edit /;s/edit pick/edit/')):
        q = base(name); git(q, 'rebase', '-i', 'HEAD~4', env={'GIT_SEQUENCE_EDITOR': f"sed -i '{todo}'"}, check=False); check(q)
        put(q, 'c', 'more\n'); check(q); git(q, 'reset', '-q', 'HEAD~1'); check(q); git(q, 'commit', '-qam', 'part'); check(q); git(q, 'rebase', '--continue', check=False, env={'GIT_EDITOR': ':'}); check(q)
    q = base('bisect'); git(q, 'bisect', 'start', 'HEAD', 'HEAD~5'); check(q)
    q = base('detached'); git(q, 'checkout', '-q', 'v1'); check(q); git(q, 'commit', '-qm', 'x', '--allow-empty'); check(q); git(q, 'checkout', '-q', 'side~1'); check(q); git(q, 'checkout', '-q', 'HEAD~1'); check(q); git(q, 'checkout', '-q', '--detach', 'main'); check(q); shutil.rmtree(f'{q}/.git/logs'); check(q)
    q = base('am'); git(q, 'format-patch', '-q', '-2', 'side', '-o', '../am-patches'); ps = sorted(os.listdir(f'{H.WORK}/am-patches')); git(q, 'am', *[f'../am-patches/{x}' for x in ps], check=False); check(q); open(f'{q}/.git/rebase-apply/patch', 'w').close(); check(q)
    q = base('sparse'); git(q, 'sparse-checkout', 'set', '--no-cone', '/f*', '!/f3'); check(q)
    q = fresh('unborn'); check(q); put(q, 'n', 'n'); check(q); git(q, 'add', 'n'); check(q); put(q, 'n', 'm'); check(q); git(q, 'config', 'branch.main.remote', '.'); git(q, 'config', 'branch.main.merge', 'refs/heads/gone'); check(q)


@case
def submodules():
    up = fresh('up'); put(up, 'a', 'a\n'); git(up, 'add', 'a'); git(up, 'commit', '-qm', 'one'); inner = fresh('inner'); put(inner, 'i', 'i\n'); git(inner, 'add', 'i'); git(inner, 'commit', '-qm', 'i')
    git(up, '-c', 'protocol.file.allow=always', 'submodule', '--quiet', 'add', inner, 'in'); git(up, 'commit', '-qm', 'two')
    q = fresh('super'); git(q, '-c', 'protocol.file.allow=always', 'submodule', '--quiet', 'add', up, 's'); git(q, '-c', 'protocol.file.allow=always', 'submodule', '--quiet', 'update', '--init', '--recursive'); same(q, ['status']); git(q, 'commit', '-qm', 'sub')
    def check():
        for f in ([], ['-s'], ['--porcelain'], ['--porcelain=v2'], ['-uno'], ['--ignore-submodules'], ['--ignore-submodules=dirty'], ['--ignore-submodules=untracked', '-s'], ['--ignore-submodules=none', '--porcelain=v2']): same(q, ['status', *f])
        for c in ('all', 'dirty', 'untracked', 'none'): same(q, ['-c', f'diff.ignoreSubmodules={c}', 'status', '--porcelain=v2']); same(q, ['-c', f'submodule.s.ignore={c}', 'status', '--porcelain=v2'])
    check(); put(q, 's/new', 'x'); check(); put(q, 's/a', 'changed\n'); check(); os.unlink(f'{q}/s/new'); check(); git(f'{q}/s', 'commit', '-qam', 'three'); check(); put(q, 's/new', 'x'); check(); git(q, 'add', 's'); check(); git(q, 'commit', '-qm', 'moved'); os.unlink(f'{q}/s/new'); put(q, 's/in/n', 'n'); check(); put(q, 's/in/i', 'nn'); check()


EDITOR = """#!/bin/sh
# Keeps what it was given, then changes it as ED says.
d=$(basename "$(git rev-parse --show-toplevel)")
{ echo "== $(basename "$1") GIT_INDEX_FILE=${GIT_INDEX_FILE##*/}"; cat "$1"; } | sed 's/next-index-[0-9]*[.]lock/index.lock/' >> "$SEEN/$d.seen"
case "$ED" in fail) exit 3;; empty) : > "$1";; '') ;; *) sed -i "$ED" "$1";; esac
"""


def state(q):
    """All that a commit leaves behind."""
    def g(*a): return git(q, *a, check=False)
    d = [g('rev-list', '--all', '--parents'), g('cat-file', 'commit', 'HEAD'), g('ls-files', '-s', '--debug') and g('ls-files', '-s'), g('status', '--porcelain'), g('reflog', '--format=%H %gs'), g('for-each-ref'), g('diff')]
    for f in ('COMMIT_EDITMSG', 'MERGE_HEAD', 'MERGE_MSG', 'MERGE_MODE', 'SQUASH_MSG', 'CHERRY_PICK_HEAD', 'REVERT_HEAD', 'TAG_EDITMSG', 'NOTES_EDITMSG'):
        try: d.append(open(f'{q}/.git/{f}', 'rb').read())
        except OSError: d.append(None)
    d.append(sorted(x for x in os.listdir(f'{q}/.git') if 'lock' in x))
    return d


def both(q, cmd, env=None, inp=None, cwd='', err=True):
    """Runs `cmd` in `q` with git and in a copy with bgit. Leaves what git did."""
    env = {'GIT_EDITOR': f'sh {H.WORK}/editor.sh', 'SEEN': H.WORK, 'ED': '', **(env or {})}
    env = {k: v for k, v in env.items() if v is not None}
    a, b = q, f'{H.WORK}/twin/{os.path.basename(q)}'
    shutil.rmtree(b, ignore_errors=True); os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copytree(a, b, symlinks=True)
    git(b, 'update-index', '-q', '--refresh', check=False)
    got = []
    for prog, d in ((['git'], a), (None, b)):
        seen = f'{H.WORK}/{os.path.basename(q)}.seen'
        if os.path.exists(seen): os.unlink(seen)
        x = sh([*prog, *cmd], f'{d}/{cwd}', inp, env) if prog else ours(cmd, f'{d}/{cwd}', inp, env)
        e = x[2].replace(b'/twin/', b'/').replace(b'next-index-', b'')
        if e.startswith(b'usage:'): e = b'usage:'
        got.append((x[0], x[1], e if err else b'', open(seen, 'rb').read() if os.path.exists(seen) else None, state(d)))
    x, y = got
    why = ''
    for name, u, v in [('code', x[0], y[0]), ('out', x[1], y[1]), ('seen', x[3], y[3]), ('err', x[2], y[2]), *[(f'state{i}', u, v) for i, (u, v) in enumerate(zip(x[4], y[4]))]]:
        if u != v:
            if isinstance(u, bytes) and isinstance(v, bytes):
                l, m = u.split(b'\n'), v.split(b'\n'); i = next((i for i in range(min(len(l), len(m))) if l[i] != m[i]), min(len(l), len(m))); u, v = l[max(i - 1, 0):i + 3], m[max(i - 1, 0):i + 3]
            why += f' {name}: git {u!r:.300} bgit {v!r:.300}'
    ok(f'both {os.path.basename(q)} {" ".join(cmd).encode()} ED={env["ED"].encode()}', not why, why + f' stderr {got[1][2][-200:]!r}')
    return x


def ready():
    os.makedirs(H.WORK, exist_ok=True); open(f'{H.WORK}/editor.sh', 'w').write(EDITOR)


def start(name, r):
    q = fresh(name)
    for f in ('a', 'b', 'dir/c', 'dir/d', 'w w'): put(q, f, body(r))
    git(q, 'add', '-A'); git(q, 'commit', '-qm', 'one\n\nbody one'); put(q, 'a', body(r)); put(q, 'e', 'e\n'); git(q, 'add', '-A')
    git(q, 'commit', '-qm', 'two', '--author=Some One <some@one.org>', '--date=2001-02-03 04:05:06 +0700'); return q


MESSAGES = ['m', 'subject\n\nbody\n\n\nmore  \n', '# x\n', '', ' \n', 'x\n\nSigned-off-by: A <a@b.c>', 'x\n\nSigned-off-by: C O Mitter <committer@example.com>\n', 'fix\n\nKey: v\nOther: w', '\n\nlate\n#c\n']
EDITS = ['', '1s/^/new /', '1i edited subject\\n\\nedited body', 'empty', 'fail', '/^#/d', '$a last\\n# comment']


@case
def commits():
    """Random commits: options, messages, what is in the index and the files."""
    ready(); r = random.Random(3)
    for i in range(few(60, 900)):
        if i % 12 == 0: q = start(f'c{i // 12 % 10}', r)
        mess(q, r, r.choice([0, 1, 3, 6]))
        if r.random() < .15: git(q, 'reset', '-q', '--hard')
        cmd = ['commit']
        for k in SETS[r.randrange(len(SETS))]: cmd[:0] = ['-c', k]
        x = r.random()
        if x < .45:
            for _ in range(r.choice([1, 1, 2])): cmd += ['-m', r.choice(MESSAGES)]
        elif x < .52: cmd += ['-F', '-']
        elif x < .6: cmd += [r.choice(['-C', '-c']), r.choice(['HEAD', 'HEAD~1', 'none'])]
        elif x < .68: cmd += [r.choice(['--fixup=', '--fixup=amend:', '--fixup=reword:', '--squash=']) + r.choice(['HEAD', 'HEAD~1'])]
        elif x < .72: t = r.choice(MESSAGES) + '\n'; put(q, '../template', t); put(q, '../twin/template', t); cmd += ['-t', f'{H.WORK}/template']
        for o, p in (('--amend', .25), ('-s', .2), ('-a', .25), ('-e', .12), ('--no-edit', .06), ('-v', .1), ('--allow-empty', .2), ('--allow-empty-message', .1), ('-q', .15), ('--dry-run', .05), ('--short', .04), ('--porcelain', .04), ('--long', .03), ('-z', .02), ('--branch', .03), ('--author=New One <new@one>', .08), ('--author=Some', .05), ('--author=nobody', .02), ('--date=2010-01-01T00:00:00Z', .08), ('--date=yesterday-ish', .01), ('--reset-author', .07), ('--no-status', .03), ('-uno', .05), ('-i', .04), ('-o', .04), ('-n', .03), ('--no-signoff', .02)):
            if r.random() < p: cmd.append(o)
        if r.random() < .2: cmd.append('--cleanup=' + r.choice(['strip', 'whitespace', 'verbatim', 'scissors', 'default', 'bad']))
        if r.random() < .22: cmd += ['--', *r.sample([*NAMES[:6], 'dir', '*.c', 'none'], r.choice([1, 1, 2]))]
        both(q, cmd, {'ED': r.choice(EDITS)}, r.choice(MESSAGES).encode(), cwd=r.choice(['', '', 'dir']) if os.path.isdir(f'{q}/dir') else '')


SETS = [[], [], [], [], ['commit.cleanup=scissors'], ['commit.verbose=true'], ['core.commentChar=;'], ['core.commentChar=auto'], ['commit.status=false'], ['status.renames=false'], ['commit.template=../template'], ['commit.gpgSign=false'], ['advice.statusHints=false'], ['color.ui=always'], ['status.short=true']]


@case
def conclusions():
    """Commits that end a merge, a squash, a cherry-pick, a revert or a step of a rebase."""
    ready(); r = random.Random(4)
    ways = [['merge', 'side'], ['merge', '--no-commit', '--no-ff', 'clean'], ['merge', '--squash', 'clean'], ['merge', '--squash', 'side'], ['cherry-pick', 'side'], ['cherry-pick', '-n', 'clean'], ['cherry-pick', 'clean', 'side'], ['revert', '--no-edit', 'HEAD~1'], ['rebase', 'side']]
    ends = [[], ['--no-edit'], ['-m', 'mine'], ['-a'], ['-a', '--no-edit'], ['-a', '-s', '-e'], ['--amend', '-m', 'x'], ['-m', 'x', 'c'], ['-i', '-m', 'x', 'c'], ['--cleanup=scissors'], ['--cleanup=verbatim'], ['--dry-run'], ['--allow-empty', '-C', 'HEAD'], ['-v', '-a'], ['--author=New One <n@o>', '-am', 'z']]
    for w, way in enumerate(ways):
        for e, end in enumerate(ends):
            if H.QUICK and (w + e) % 3: continue
            for solve in ('none', 'add', 'same'):
                if H.QUICK and r.random() < .5: continue
                q = fresh(f'e{w}')
                put(q, 'c', 'c\n'); put(q, 'd', body(r)); git(q, 'add', '-A'); git(q, 'commit', '-qm', 'base'); git(q, 'branch', 'side'); git(q, 'checkout', '-qb', 'clean'); put(q, 'new', 'n\n'); git(q, 'add', '-A'); git(q, 'commit', '-qm', 'clean one\n\nbody'); git(q, 'checkout', '-q', 'side'); put(q, 'c', 'side\n'); git(q, 'commit', '-qam', 'side one', '--author=S <s@s>'); git(q, 'checkout', '-q', 'main'); put(q, 'c', 'main\n'); git(q, 'commit', '-qam', 'main one'); put(q, 'c', 'main two\n'); git(q, 'commit', '-qam', 'main two')
                git(q, *way, check=False, env={'GIT_EDITOR': ':'})
                if solve == 'add': put(q, 'c', 'solved\n'); git(q, 'add', '-A')
                if solve == 'same': git(q, 'checkout', '-q', 'HEAD', '--', 'c', check=False)
                both(q, ['commit', *end], {'ED': r.choice(EDITS[:3])})


@case
def commit_words():
    """Editors, hooks, templates and the first commit."""
    ready(); r = random.Random(5); q = start('w', r); put(q, 'a', 'x\n')
    for e in ({}, {'GIT_EDITOR': 'false'}, {'GIT_EDITOR': ':'}, {'GIT_EDITOR': 'true'}, {'GIT_EDITOR': f'sh {H.WORK}/editor.sh', 'ED': '1i one "two" $x'}): both(q, ['commit', '-a'], e); both(q, ['commit', '-a', '--amend'], e)
    env = {'GIT_EDITOR': None}
    for e in ({'EDITOR': 'false'}, {'EDITOR': f'sh {H.WORK}/editor.sh', 'ED': '1i by EDITOR'}, {'VISUAL': 'false', 'EDITOR': f'sh {H.WORK}/editor.sh', 'ED': '1i by EDITOR'}, {'TERM': 'xterm', 'VISUAL': f'sh {H.WORK}/editor.sh', 'EDITOR': 'false', 'ED': '1i by VISUAL'}, {}):
        both(q, ['commit', '--allow-empty'], {**env, 'TERM': 'dumb', **e}); both(q, ['-c', f'core.editor=sh {H.WORK}/editor.sh', 'commit', '--allow-empty'], {**env, 'ED': '1i by core.editor', **e})
    for h, text in (('prepare-commit-msg', 'echo "hook $# $1 $2 $3 ${GIT_EDITOR-none}" >> "$1"'), ('commit-msg', 'echo "last $1" >> "$1"'), ('post-commit', 'echo post >&2'), ('post-rewrite', 'echo "$@" >&2; cat >&2'), ('pre-commit', 'echo pre >&2; echo hooked > hooked; git add hooked')):
        os.makedirs(f'{q}/.git/hooks', exist_ok=True); open(f'{q}/.git/hooks/{h}', 'w').write('#!/bin/sh\n' + text + '\n'); os.chmod(f'{q}/.git/hooks/{h}', 0o755)
        for o in (['-m', 'x'], ['-C', 'HEAD~1'], ['--amend'], ['--amend', '--no-edit'], ['--amend', '-m', 'y', '--no-post-rewrite'], ['--squash=HEAD', '--no-edit'], ['--fixup=HEAD'], []): put(q, 'b', body(r)); both(q, ['commit', '-a', *o], {'ED': '1s/^/e /'})
        put(q, 'dir/c', body(r)); both(q, ['commit', '-m', 'part', 'dir'])
    for h in ('pre-commit', 'prepare-commit-msg', 'commit-msg'):
        open(f'{q}/.git/hooks/{h}', 'w').write('#!/bin/sh\necho no >&2; exit 1\n'); put(q, 'b', body(r))
        both(q, ['commit', '-am', 'x']); both(q, ['commit', '-n', '-am', 'x']); both(q, ['commit', '-m', 'x', 'dir/d'])
        os.unlink(f'{q}/.git/hooks/{h}')
    q = fresh('first')
    for o in ([], ['-m', 'x'], ['--amend'], ['--dry-run'], ['-C', 'HEAD'], ['--fixup=HEAD'], ['--allow-empty', '-m', 'none']): both(q, ['commit', *o]); git(q, 'update-ref', '-d', 'HEAD', check=False)
    put(q, 'n', 'n\n'); both(q, ['commit', '-m', 'x']); git(q, 'add', 'n'); both(q, ['commit'], {'ED': '1i first'})


@case
def tags_and_notes():
    ready(); r = random.Random(6); q = start('tn', r)
    for a in (['-a', 't1'], ['-a', 't2', 'HEAD~1', '--cleanup=whitespace'], ['-a', 't3', '--cleanup=verbatim'], ['-am', 'text', '-e', 't4'], ['-af', 't1'], ['-af', 't1', 't2'], ['-a', 'bad', '--cleanup=x'], ['-a', 'blob', 'HEAD:a'], ['-F', '-', 't5'], ['-a', 'nest', 't1'], ['light'], ['-af', 'light']):
        for e in ('', '1i new\\n\\nbody', 'fail', 'empty', '1i x'): both(q, ['tag', *a], {'ED': e}, b'from\n# file\n')
    both(q, ['-c', 'core.commentChar=;', 'tag', '-a', 'c1'], {'ED': '1i x\\n#y\\n;z'}); both(q, ['-c', 'advice.nestedTag=false', 'tag', '-am', 'x', 'c2', 't1'])
    for a in (['add'], ['add'], ['add', '-f'], ['append'], ['append', '-m', 'x'], ['edit'], ['add', '-f', '-m', 'one', '-m', 'two'], ['add', '-f', '-c', 'HEAD:a'], ['add', '-f', '-C', 'HEAD:a', '-m', 'z'], ['append', '--separator=--', '-m', 'q'], ['append', '--no-separator', '-m', 'q'], ['add', '-f', '--stripspace', '-C', 'HEAD:a'], ['add', '-f', '--no-stripspace', '-m', ' a \n\n\n b '], ['add', 'HEAD^{tree}'], ['add', 'HEAD:a'], ['edit', '-m', 'old'], ['append', 'HEAD~1'], ['add', '-f', '--allow-empty'], ['edit', '--allow-empty', 'HEAD~1'], ['remove']):
        for e in ('', '1i note\\n\\n\\nbody', 'fail', 'empty'): both(q, ['notes', *a], {'ED': e})
    both(q, ['-c', 'core.commentChar=;', 'notes', 'add', '-f'], {'ED': '1i x\\n#y\\n;z'})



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
        except Exception:
            import traceback; ok(c.__name__, False, traceback.format_exc())
    print(f'{n} groups, {H.passed + len(H.failed)} checks, {H.passed} passed, {len(H.failed)} failed')
    sys.exit(bool(H.failed))


if __name__ == '__main__': main()
