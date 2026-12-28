#!/usr/bin/env python3
"""Tests of bgit.write against git. Run: python3 -I write/test.py [--quick] [--no-build] [NAME...]

One worktree has two git directories, `.g` for git and `.b` for bgit, which take turns as `.git`. Both sides so see the very same
files, and the index can be compared byte for byte, stat data included."""
import hashlib, os, random, shutil, signal, struct, subprocess, sys, time, zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = f'{ROOT}/bin/write'
WORK = f'{ROOT}/work/write/t'
BIG = os.environ.get("REPOS", "/home/claude/bench/repos") + "/git.git"
FLAGS = [a for a in sys.argv[1:] if a.startswith('--')]
ONLY = [a for a in sys.argv[1:] if not a.startswith('--')]
QUICK = '--quick' in FLAGS
ENV = {'PATH': os.environ['PATH'], 'HOME': '/nonexistent', 'LC_ALL': 'C', 'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': '/dev/null',
       'GIT_AUTHOR_NAME': 'A U Thor', 'GIT_AUTHOR_EMAIL': 'author@example.com', 'GIT_AUTHOR_DATE': '1112911993 -0700',
       'GIT_COMMITTER_NAME': 'C O Mitter', 'GIT_COMMITTER_EMAIL': 'committer@example.com', 'GIT_COMMITTER_DATE': '1112912053 +0530',
       'GIT_OPTIONAL_LOCKS': '0'}
passed, failed = 0, []


def ok(name, cond, why=''):
    global passed
    if cond:
        passed += 1
    else:
        failed.append(name)
        print(f'FAIL {name}: {str(why)[:1500]}')
    return cond


def sh(cmd, cwd, inp=None, env=None):
    p = subprocess.run(cmd, cwd=cwd, input=inp, env={**ENV, **(env or {})}, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.returncode, p.stdout, p.stderr


def git(cwd, *a, inp=None, env=None, check=True):
    r, o, e = sh(['git', *a], cwd, inp, env)
    if check and r:
        raise RuntimeError(f'git {a}: {e.decode(errors="replace")}')
    return o


class Pair:
    def __init__(self, name, config=(), version=2):
        self.name, self.n = name, 0
        self.dir = f'{WORK}/{name}'
        shutil.rmtree(self.dir, ignore_errors=True)
        os.makedirs(self.dir)
        self.args = []
        self.now = None
        git(self.dir, 'init', '-q', '-b', 'main')
        for kv in [f'index.version={version}', 'gc.auto=0', 'maintenance.auto=false', 'advice.detachedHead=false', *config]:
            k, v = kv.split('=', 1)
            git(self.dir, 'config', k, v)
            if not k.startswith(('gc.', 'maintenance.', 'advice.', 'core.untrackedcache', 'merge.')):
                self.args += ['-c', kv]
        os.rename(f'{self.dir}/.git', f'{self.dir}/.g')
        shutil.copytree(f'{self.dir}/.g', f'{self.dir}/.b', symlinks=True)
        # Neither side's folder is content of the worktree.
        for s in 'gb':
            with open(f'{self.dir}/.{s}/info/exclude', 'w') as f:
                f.write('/.g\n/.b\n')

    def use(self, side):
        if self.now == side:
            return
        if self.now:
            os.rename(f'{self.dir}/.git', f'{self.dir}/.{self.now}')
        if side:
            os.rename(f'{self.dir}/.{side}', f'{self.dir}/.git')
        self.now = side

    def path(self, p):
        return os.path.join(os.fsencode(self.dir), os.fsencode(p))

    def put(self, p, data=b'', mode=None, link=None, old=True):
        q = self.path(p)
        os.makedirs(os.path.dirname(q), exist_ok=True)
        if os.path.lexists(q):
            os.unlink(q)
        if link is not None:
            os.symlink(link, q)
        else:
            with open(q, 'wb') as f:
                f.write(data if isinstance(data, bytes) else data.encode())
            if mode:
                os.chmod(q, mode)
        if old:
            # An old time, so that nothing depends on the second in which the index gets written.
            self.tick = getattr(self, 'tick', 1000000000) + 7
            os.utime(q, (self.tick, self.tick), follow_symlinks=False)

    def rm(self, p):
        q = self.path(p)
        shutil.rmtree(q) if os.path.isdir(q) and not os.path.islink(q) else os.unlink(q)

    def git(self, *a, **k):
        """The same git command on both sides, to prepare something."""
        for s in 'gb':
            self.use(s)
            out = git(self.dir, *a, **k)
        return out

    def state(self, side):
        self.use(side)
        d = f'{self.dir}/.git'
        idx = open(f'{d}/index', 'rb').read() if os.path.exists(f'{d}/index') else None
        objs = git(self.dir, 'cat-file', '--batch-all-objects', '--batch-check')
        head = sh(['git', 'rev-parse', '-q', '--verify', 'HEAD'], self.dir)[1]
        left = [n for n in ('MERGE_HEAD', 'MERGE_MSG', 'MERGE_MODE', 'SQUASH_MSG', 'CHERRY_PICK_HEAD', 'REVERT_HEAD', 'sequencer', 'index.lock') if os.path.exists(f'{d}/{n}')]
        return idx, objs, head, left

    def run(self, g, b=None, inp=None, env=None, out=True, fails=None, setup=None, broken=False):
        """`git g` against `write b`, which defaults to the same words. `fails`: both must (or must not) fail."""
        self.n += 1
        name = f'{self.name}#{self.n} {" ".join(map(str, g))[:70]}'
        self.use('g')
        r1 = sh(['git', *g], self.dir, inp, env)
        if setup:
            setup()
        self.use('b')
        r2 = sh([BIN, *self.args, *(g if b is None else b)], self.dir, inp, env)
        self.last = r1, r2
        good = ok(name + ' status', (r1[0] == 0) == (r2[0] == 0) and (fails is None or fails == (r1[0] != 0)), (r1, r2))
        if good and out and r1[0] == 0:
            ok(name + ' output', r1[1] == r2[1], (r1[1], r2[1]))
        self.same(name, broken=broken)
        return r2

    def same(self, name, index=True, broken=False):
        x, y = self.state('g'), self.state('b')
        if index:
            if x[0] != y[0]:
                self.use('g'); a = git(self.dir, 'ls-files', '--stage', '--debug')
                self.use('b'); b = git(self.dir, 'ls-files', '--stage', '--debug', check=False)
                ok(name + ' index', False, (r if (r := getattr(self, 'last', None)) else '', 'same entries, other bytes' if a == b else (a, b), x[0][-300:] if x[0] else x[0], y[0][-300:] if y[0] else y[0]))
            else:
                ok(name + ' index', True)
        ok(name + ' objects', x[1] == y[1], (set(x[1].split(b'\n')) ^ set(y[1].split(b'\n'))))
        ok(name + ' HEAD and state files', x[2:] == y[2:], (x[2:], y[2:]))
        self.use('b')
        r = sh(['git', 'fsck', '--strict', '--no-dangling'], self.dir)
        if r[0] and not broken:
            # git itself leaves such a state: an index that names the empty tree, which exists only in git's mind.
            self.use('g')
            broken = r == sh(['git', 'fsck', '--strict', '--no-dangling'], self.dir) and b'4b825dc642cb6eb9a060e54bf8d69288fbee4904' in r[1]
        ok(name + ' fsck', broken == (r[0] != 0), r)


CASES = []


def case(f):
    CASES.append(f)
    return f


def each_version(f):
    for v in (2, 4):
        def g(v=v):
            f(v)
        g.__name__ = f'{f.__name__}_v{v}'
        CASES.append(g)
    return f


COMMIT = ['commit', '-q']


def commit(p, *more, inp=None, env=None, msg='msg', fails=False):
    p.run([*COMMIT, *(['-m', msg] if msg is not None else []), *more], ['commit', *(['-m', msg] if msg is not None else []), *more], inp=inp, env=env, out=False, fails=fails)


@each_version
def basic(v):
    p = Pair(f'basic{v}', version=v)
    p.put('a.txt', 'one\n')
    p.run(['add', 'a.txt'])
    commit(p, msg='first')
    p.put('dir/sub/deep/file', 'x' * 5000)
    p.put('dir/run.sh', '#!/bin/sh\n', mode=0o755)
    p.put('dir/link', link='../a.txt')
    p.put('dir/dangling', link='no where')
    p.put('empty', '')
    p.put(b'dir/b\xe9 \xff', 'latin')
    p.put('sp ace\ttab"q', 'odd')
    p.run(['add', 'dir', 'empty', 'sp ace\ttab"q'])
    p.run(['write-tree'])
    commit(p, msg='second')
    p.put('a.txt', 'two\n')
    p.rm('empty')
    p.run(['add', 'a.txt', 'empty'])
    p.run(['add', 'a.txt'])
    os.chmod(p.path('a.txt'), 0o755)
    p.run(['add', 'a.txt'])
    commit(p, msg='mode and removal')
    p.rm('dir/link'); p.put('dir/link', 'now a file')
    p.rm('a.txt'); p.put('a.txt/inner', 'now a folder')
    p.run(['add', '.'])
    commit(p, msg='types')
    p.rm('a.txt'); p.put('a.txt', 'file again')
    p.run(['add', 'a.txt'])
    commit(p, msg='and back')
    p.run(['add', 'nothing'], fails=True)
    commit(p, msg='same', fails=True)
    commit(p, '--allow-empty', msg='same')
    p.rm('dir')
    p.run(['add', 'dir'])
    p.run(['add', '-A'], ['add', '.'])
    commit(p, msg='gone')
    n = 'long/' + 'n' * 200 + '/' + 'm' * 250
    for i in range(20):
        p.put(f'{n}/{"k" * 250}/{"j" * (180 + i)}/{"h" * 240}/{"q" * 200}/{"r" * i}/f', str(i)) if i else p.put(n + '/f', '')
    # Paths of up to 4095 bytes do not fit the length field of 12 bits.
    p.put('/'.join(['z' * 240] * 15), 'max')
    p.run(['add', '.'])
    commit(p, msg='long')


@each_version
def sort_order(v):
    p = Pair(f'sort{v}', version=v)
    for n in ('a', 'a.b', 'a-b', 'a0', 'b/c', 'b.c', 'b-', 'b0', 'c/d/e', 'c/d.e', 'c/d-e', 'c.d/e', 'Z/z', '~', '\u00fc/\u00fc', 'aa/b', 'zzz/b', 'bb/x', 'ccc/y', 'd/x'):
        p.put(n, n)
        p.run(['add', n])
    p.run(['write-tree'])
    commit(p)
    for n in ('c/d/e', 'b/c', 'zzz/b'):
        p.put(n, 'new ' + n)
        p.run(['add', n])
    p.run(['write-tree'])
    p.run(['rm', '-q', '--cached', 'c/d/e'], ['rm', '--cached', 'c/d/e'], out=False)
    p.run(['write-tree'])


@each_version
def plumbing(v):
    p = Pair(f'plumbing{v}', version=v)
    p.put('f', 'hello\n'); p.put('g', '')
    p.run(['hash-object', '-w', 'f', 'g'])
    blob = p.run(['hash-object', '-w', '--stdin'], inp=b'data\0\xff' * 3000)[1].decode().strip()
    p.run(['hash-object', 'f'])
    empty = git(p.dir, 'hash-object', 'g').decode().strip()
    p.run(['update-index', '--cacheinfo', f'100644,{blob},x/y'], fails=True)
    p.run(['update-index', '--add', '--cacheinfo', f'100644,{blob},x/y'])
    p.run(['update-index', '--add', '--cacheinfo', f'100755,{blob},x/z', '--cacheinfo', f'120000,{blob},l', '--cacheinfo', f'160000,{"12" * 20},sub'])
    p.run(['write-tree'])
    p.run(['update-index', '--cacheinfo', f'100664,{empty},x/y'])
    p.run(['update-index', '--add', '--cacheinfo', f'100644,{blob},x'], fails=True)
    p.run(['update-index', '--add', '--cacheinfo', f'100644,{blob},x/y/q'], fails=True)
    p.run(['update-index', '--add', '--replace', '--cacheinfo', f'100644,{blob},x/y/q'])
    p.run(['update-index', '--add', '--replace', '--cacheinfo', f'100644,{blob},x'])
    p.run(['update-index', '--add', '--cacheinfo', f'100644,{blob},a/.git/b'], fails=True)
    p.run(['update-index', '--add', '--cacheinfo', f'100644,{blob},a/../b'], fails=True)
    p.run(['update-index', '--add', '--cacheinfo', f'120000,{blob},.gitmodules'], fails=True)
    p.run(['update-index', 'f'], fails=True)
    p.run(['update-index', '--add', 'f', 'g'])
    p.run(['update-index', 'f'])
    p.rm('g')
    p.run(['update-index', 'g'], fails=True)
    p.run(['update-index', '--remove', 'g'])
    p.run(['update-index', '--force-remove', 'f'])
    p.run(['update-index', '--add', '--cacheinfo', f'100644,{"ab" * 20},missing'], broken=True)
    p.run(['write-tree'], fails=True, broken=True)
    p.run(['update-index', '--force-remove', 'missing'])
    tree = p.run(['write-tree'])[1].decode().strip()
    lines = f'100644 blob {blob}\tzz\n040000 tree {tree}\ta\n100755 blob {blob}\ta.b\n120000 blob {blob}\tq\u00e9\t\n160000 commit {"34" * 20}\tmod\n'.encode()
    t2 = p.run(['mktree', '-z'], inp=lines.replace(b'\n', b'\0'))[1].decode().strip()
    p.run(['mktree'], inp=b'')
    p.run(['mktree'], inp=f'100644 blob {"99" * 20}\tx\n'.encode(), fails=True)
    p.run(['mktree', '--missing'], inp=f'100644 blob {"99" * 20}\tx\n'.encode())
    p.run(['mktree'], inp=f'100644 blob {blob}\tx/y\n'.encode(), fails=True)
    p.run(['mktree'], inp=f'100644 tree {blob}\tx\n'.encode(), fails=True)
    p.git('update-index', '--force-remove', 'zz')
    p.run(['read-tree', t2])
    p.run(['write-tree'])
    p.run(['read-tree', '--empty'])
    p.run(['write-tree'])
    p.run(['read-tree', tree])
    c1 = p.run(['commit-tree', tree], inp=b'raw message, no end of line')[1].decode().strip()
    c2 = p.run(['commit-tree', tree, '-p', c1, '-m', 'one', '-m', 'two\n', '-m', 'three\n\n'])[1].decode().strip()
    p.run(['commit-tree', '-p', c1, '-p', c2, '-p', c1, '-m', 'merge', tree], ['commit-tree', '-p', c1, '-p', c2, '-p', c1, '-m', 'merge', tree])
    p.run(['commit-tree', tree, '-p', blob, '-m', 'x'], fails=True)
    p.run(['commit-tree', tree], inp=b'a\0b', fails=True)
    p.run(['-c', 'i18n.commitEncoding=ISO-8859-1', 'commit-tree', tree, '-m', 'l'], ['commit-tree', tree, '-m', 'l', '--encoding=ISO-8859-1'])
    for obj, kind in ((c1, 'commit'), (tree, 'tree'), (blob, 'blob')):
        p.run(['mktag'], inp=f'object {obj}\ntype {kind}\ntag v1\ntagger T <t@x> 5 +0000\n\nbody\n'.encode())
    good = [f'object {c1}', 'type commit', 'tag v1', 'tagger T <t@x> 5 +0000', '', 'body', '']
    for i, bad in enumerate(({1: 'type tree'}, {0: 'object ' + '77' * 20}, {2: 'tag a b'}, {2: 'tag .x'}, {3: 'tagger T <t@x> 05 +0000'}, {3: 'tagger T <t@x> 5 +000'},
                             {3: 'tagger T<t@x> 5 +0000'}, {3: 'tagger T <t@x>5 +0000'}, {3: ''}, {4: 'extra x\n'}, {3: 'tagger <t@x> 5 +0000'}, {3: 'tagger  <t@x> 5 +0000'},
                             {3: 'tagger T> <t@x> 5 +0000'}, {3: 'tagger T <t@x 5 +0000'}, {3: 'tagger T <t@x> 5 +0000 '}, {2: 'tag -x'}, {2: 'tag x..y'}, {2: 'tag x/'}, {0: f'object {c1} '})):
        l = list(good)
        for k, x in bad.items():
            l[k] = x
        p.run(['mktag'], inp='\n'.join(l).encode())
    p.run(['mktag'], inp='\n'.join(good[:4]).encode())
    p.run(['mktag'], inp='\n'.join(good[:4]).encode() + b'\n')
    # `git tag` writes the object and a ref: compare the objects only.
    p.git('update-ref', 'refs/heads/main', c1)
    for name, msg in (('t1', 'note'), ('t2', '\n\n#c\nx \n\n\ny'), ('t/3', '')):
        def ref():
            pass
        p.run(['tag', '-a', name, '-m', msg, c1], ['tag', name, c1, msg], out=False)


@case
def signatures():
    p = Pair('signatures')
    tree = p.run(['write-tree'])[1].decode().strip()
    for name, mail, date in (('A', 'a', '0 +0000'), (' A. B., ', ' <x> ', '1 -0000'), ('a<b>c', 'm\n', '99999999999 +1400'), ('\u00e9 "q"', '', '5 -0130'), ('...', 'x', '5 +0000'), ('', 'x', '5 +0000'), ('x\\y', 'x"', '1234567890 +0545')):
        e = {'GIT_AUTHOR_NAME': name, 'GIT_AUTHOR_EMAIL': mail, 'GIT_AUTHOR_DATE': '@' + date}
        p.run(['commit-tree', tree, '-m', 'x'], env=e)


@case
def messages():
    p = Pair('messages')
    p.put('f', '1'); p.run(['add', 'f'])
    texts = ['x', '\n\nlead\n\n\n\ntail  \n\n', '# only\ntext\n#c\n', 'no end', ' indented\n\t\n x', 'a\r\nb\r\n', '\u00fc\n', 'Signed-off-by: me <a>\n', '   ', '']
    for how in ('strip', 'whitespace', 'verbatim'):
        for t in texts:
            p.run([*COMMIT, '--allow-empty', f'--cleanup={how}', '-F', '-'], ['commit', '--allow-empty', f'--cleanup={how}', '-F', '-'], inp=t.encode(), out=False)
    p.run([*COMMIT, '--allow-empty', '--allow-empty-message', '-m', ''], ['commit', '--allow-empty', '--allow-empty-message', '-m', ''], out=False, fails=False)
    p.run([*COMMIT, '--allow-empty', '-m', 'a', '-m', 'b\n', '-m', 'c'], ['commit', '--allow-empty', '-m', 'a', '-m', 'b\n', '-m', 'c'], out=False, fails=False)


def tangled(p):
    """A base with two branches that conflict in several ways."""
    for n, d in (('both', 'base\n'), ('ours', 'b\n'), ('theirs', 'b\n'), ('del', 'b\n'), ('d/keep', 'k\n')):
        p.put(n, d)
    p.git('add', '.'); p.git('commit', '-qm', 'base')
    p.git('checkout', '-qb', 'side')
    p.put('both', 'side\n'); p.put('del', 'side\n'); p.put('new', 'side\n')
    p.git('add', '.'); p.git('commit', '-qm', 'side')


@each_version
def merges(v):
    for mode in ('--no-ff', '--ff', '--squash'):
        p = Pair(f'merge{v}{mode}', version=v)
        # Each side gets its own checkout, so prepare one and copy it.
        p.use('g')
        d = p.dir
        g = lambda *a, **k: git(d, *a, **k)
        for n, t in (('both', 'base\n'), ('del', 'b\n'), ('d/keep', 'k\n')):
            p.put(n, t)
        g('add', '.'); g('commit', '-qm', 'base'); g('checkout', '-qb', 'side')
        p.put('both', 'side\n'); p.put('del', 'side\n'); p.put('d/new', 'n\n')
        g('add', '.'); g('commit', '-qm', 'side'); g('checkout', '-q', 'main')
        p.put('both', 'main\n'); p.rm('del'); p.put('d/main', 'n\n')
        g('add', '.'); g('commit', '-qm', 'main')
        sh(['git', 'merge', mode, 'side'], d)
        p.use('b'); p.use(None)
        shutil.rmtree(f'{d}/.b'); shutil.copytree(f'{d}/.g', f'{d}/.b', symlinks=True)
        p.run(['write-tree'], fails=True)
        commit(p, fails=True)
        p.put('both', 'resolved\n')
        p.run(['add', 'both'])
        p.rm('del')
        p.run(['add', 'del'])
        p.run(['write-tree'])
        commit(p, '--no-edit', msg=None) if mode != '--squash' else commit(p, msg='squashed')
        p.run(['update-index', '--force-remove', 'both'])


@case
def merge_parents():
    # The heads in MERGE_HEAD may contain each other; git drops those unless the merge was made with no-ff.
    p = Pair('parents')
    p.put('f', '1'); p.git('add', 'f'); p.git('commit', '-qm', '1')
    ids = [p.git('rev-parse', 'HEAD').decode().strip()]
    tree = p.git('write-tree').decode().strip()
    def c(*ps, when=1112912053):
        ids.append(p.git('commit-tree', tree, *[x for q in ps for x in ('-p', ids[q])], '-m', f'c{len(ids)}', env={'GIT_COMMITTER_DATE': f'@{when} +0000'}).decode().strip())
        return len(ids) - 1
    a = c(0, when=2000000000); b = c(a, when=1500000000); d = c(0, when=5); e = c(d, b, when=1600000000); root = c(when=7)
    for head, heads in ((0, [a]), (a, [0]), (b, [d]), (b, [d, a]), (0, [d, b, e]), (e, [root]), (root, [e, d]), (d, [d, d]), (b, [e])):
        for mode in ('', 'no-ff'):
            p.git('update-ref', 'refs/heads/main', ids[head])
            for s in 'gb':
                p.use(s)
                open(f'{p.dir}/.git/MERGE_HEAD', 'w').write(''.join(ids[h] + '\n' for h in heads))
                open(f'{p.dir}/.git/MERGE_MODE', 'w').write(mode)
                open(f'{p.dir}/.git/MERGE_MSG', 'w').write('merge\n\n# Conflicts:\n#\tx\n')
            commit(p, '--no-edit', msg=None)
    for s in 'gb':
        p.use(s); open(f'{p.dir}/.git/MERGE_HEAD', 'w').write('nonsense\n')
    commit(p, msg='x', fails=True)


@each_version
def ignoring(v):
    p = Pair(f'ignore{v}', version=v)
    p.put('.gitignore', '*.o\n!keep.o\n/build/\nlogs/**/x\n#c\ntrail  \n\\#hash\n')
    p.put('sub/.gitignore', 'local\n!deep/*.o\n/anch*\n')
    for n in ('a.o', 'keep.o', 'build/x', 'src/build/x', 'logs/x', 'logs/a/b/x', 'logs/y', 'trail', '#hash', 'sub/local', 'sub/deep/z.o', 'sub/z.o', 'sub/anchor', 'sub/in/anchor', 'sub/in/local/q', 'tracked.o'):
        p.put(n, n)
    p.git('add', '-f', 'tracked.o', 'build/x')
    p.put('tracked.o', 'changed')
    p.put('build/x', 'changed')
    p.run(['add', 'sub'])
    p.run(['add', '-f', 'a.o'], ['add', 'a.o'])
    p.run(['add', '.'])
    p.run(['add', 'build'], fails=True)
    commit(p)
    p.rm('sub'); p.rm('keep.o')
    p.run(['add', '.'])
    commit(p)


@each_version
def repositories_inside(v):
    p = Pair(f'inside{v}', version=v)
    for n in ('mod', 'deep/er/mod'):
        q = p.path(n).decode()
        os.makedirs(q)
        git(q, 'init', '-q', '-b', 'main'); open(q + '/f', 'w').write('x'); git(q, 'add', 'f'); git(q, 'commit', '-qm', 'in')
    p.put('mod/untracked', 'x'); p.put('top', 't')
    p.run(['add', 'mod'])
    p.run(['add', '.'])
    commit(p)
    git(p.path('mod').decode(), 'commit', '-qm', 'again', '--allow-empty')
    p.run(['add', '.'])
    p.run(['add', 'mod/f'], fails=True)
    commit(p)
    os.makedirs(p.path('hollow'))
    git(p.path('hollow').decode(), 'init', '-q')
    p.run(['add', 'hollow'], fails=True)
    p.rm('hollow')
    p.rm('mod'); os.makedirs(p.path('mod'))
    p.run(['add', '.'])
    p.rm('mod')
    p.run(['add', '.'])
    commit(p)
    p.put('real/f', 'x'); p.put('via', link='real')
    p.run(['add', 'real', 'via'])
    p.run(['add', 'via/f'], fails=True)
    p.rm('real'); p.put('other/f', 'x'); p.put('real', link='other')
    p.run(['add', '.'])


@each_version
def removing(v):
    p = Pair(f'rm{v}', version=v)
    for n in ('a', 'b', 'c', 'd/e/f', 'd/e/g', 'd/h', 'm', 's', 'x/y'):
        p.put(n, n * 50)
    p.git('add', '.'); p.git('commit', '-qm', 'all')
    keep = p.dir + '.keep'
    def back():
        # The same files again for the other side; the times are the same, and inode numbers do not matter to `rm`.
        for n in os.listdir(p.dir):
            if n not in ('.git', '.g', '.b'): p.rm(n)
        subprocess.run(['cp', '-a', keep + '/.', p.dir], check=True)
    def rm(*a, fails=False):
        shutil.rmtree(keep, ignore_errors=True)
        os.makedirs(keep)
        for n in os.listdir(p.dir):
            if n not in ('.git', '.g', '.b'): subprocess.run(['cp', '-a', f'{p.dir}/{n}', keep], check=True)
        back()
        seen = []
        def between():
            seen.append(listing(p.dir)); back()
        p.run(['rm', *a], setup=between, fails=fails)
        ok(f'{p.name}#{p.n} files', listing(p.dir) == seen[0], (listing(p.dir), seen[0]))
    rm('a')
    rm('d', fails=True)
    rm('-r', 'd/e')
    rm('--cached', 'b')
    p.put('m', 'modified'); rm('m', fails=True); rm('--cached', 'm')
    p.put('s', 'staged'); p.git('add', 's'); rm('s', fails=True); rm('--cached', 's')
    p.put('c', 'staged'); p.git('add', 'c'); p.put('c', 'and modified'); rm('--cached', 'c', fails=True); rm('-f', 'c')
    p.put('n', 'new'); p.git('add', 'n'); rm('n', fails=True); rm('-f', 'n')
    rm('none', fails=True)
    p.rm('x'); rm('x/y')
    p.git('update-index', '--force-remove', 'd/h')
    rm('d/h', fails=True)
    commit(p)


def listing(d):
    out = []
    for a, ds, fs in os.walk(d):
        ds[:] = [x for x in ds if x not in ('.git', '.g', '.b')]
        out += [os.path.relpath(os.path.join(a, x), d) for x in ds + fs]
    return sorted(out)


@each_version
def flags(v):
    p = Pair(f'flags{v}', version=v)
    for n in ('a', 'b', 'c', 'd/e'):
        p.put(n, n)
    p.git('add', '.'); p.git('commit', '-qm', 'x')
    p.git('update-index', '--assume-unchanged', 'a'); p.git('update-index', '--skip-worktree', 'b')
    p.put('n', 'n'); p.git('add', '-N', 'n'); p.put('m/n/o', 'n'); p.git('add', '-N', 'm/n/o')
    p.run(['write-tree'])
    p.put('a', 'aa'); p.put('c', 'cc')
    p.run(['add', 'a'])
    p.run(['add', 'c'])
    p.run(['add', '.'])
    p.run(['write-tree'])
    commit(p)
    p.git('update-index', '--no-skip-worktree', 'b')
    p.run(['add', 'c'])
    p.put('c', 'ccc')
    p.run(['add', 'c'])


@each_version
def modes_off(v):
    p = Pair(f'modes{v}', config=['core.filemode=false', 'core.symlinks=false'], version=v)
    p.put('x', '1', mode=0o755); p.put('y', '1')
    p.run(['add', '.'])
    blob = p.git('hash-object', '-w', 'x').decode().strip()
    p.git('update-index', '--cacheinfo', f'100755,{blob},y')
    p.put('y', '2')
    p.run(['add', 'y'])
    p.git('update-index', '--add', '--cacheinfo', f'120000,{blob},l')
    p.put('l', 'target')
    p.run(['add', 'l'])
    p.put('x', '3', mode=0o755)
    p.run(['update-index', 'x'])
    commit(p)


@each_version
def times(v):
    """Refresh, and entries whose file is as young as the index."""
    p = Pair(f'times{v}', version=v)
    for n in ('a', 'b', 'c', 'd'):
        p.put(n, n)
    p.git('add', '.'); p.git('commit', '-qm', 'x')
    for n in ('a', 'b', 'c'):
        os.utime(p.path(n), (1100000000, 1100000000))
    p.put('c', 'C')
    p.put('d', 'dd')
    p.run(['update-index', '-q', '--refresh'], ['refresh'], out=False)
    p.put('new', '1'); p.git('add', 'new')
    os.utime(p.path('a'), (1100000001, 1100000001))
    commit(p)
    # Same size, same time as the index: the change shows only in the content. Both sides must smudge the entry.
    t = 1200000000
    for n in ('b', 'new'):
        os.utime(p.path(n), (t, t))
    p.git('add', '.')
    def age():
        for s in 'gb':
            q = f'{p.dir}/.git' if p.now == s else f'{p.dir}/.{s}'
            os.utime(q + '/index', (t, t))
    for n, d in (('b', b'B'),):
        with open(p.path(n), 'r+b') as f:
            f.write(d)
        os.utime(p.path(n), (t, t))
    # The change time would give it away to git: only time stamps of seconds count, so refresh the entry with the new one by hand.
    for s in 'gb':
        p.use(s)
        st = os.lstat(p.path('b'))
        f = f'{p.dir}/.git/index'
        d = bytearray(open(f, 'rb').read())
        at = entry_at(d, b'b')
        d[at:at + 8] = struct.pack('>II', int(st.st_ctime), st.st_ctime_ns % 10**9)
        d[-20:] = hashlib.sha1(d[:-20]).digest()
        open(f, 'wb').write(d)
    age()
    p.put('zz', 'z')
    p.run(['add', 'zz'])
    age()
    p.use('b')
    ok(p.name + ' smudged', b'size: 0' in git(p.dir, 'ls-files', '--debug', 'b'), 'no')
    p.run(['add', 'b'])
    age()
    p.run(['add', '.'])
    p.run(['update-index', 'new'])


def entry_at(d, name):
    """Offset of an entry in an index of version 2 or 4 whose names are short and share no prefix."""
    at = 12
    v = struct.unpack('>I', d[4:8])[0]
    while True:
        p = at + 62 + (1 if v == 4 else 0)
        z = d.index(0, p)
        if bytes(d[p:z]) == name:
            return at
        at = z + 1 if v == 4 else at + ((62 + (z - p) + 8) & ~7)


@each_version
def untracked_cache(v):
    p = Pair(f'untr{v}', config=['core.untrackedcache=true'], version=v)
    for n in ('a', 'd/b', 'd/e/c', 'd/e/u', 'f/g/h', 'u1', 'q/r/s'):
        p.put(n, n)
    p.put('.gitignore', '*.o\n'); p.put('d/.gitignore', 'zz\n')
    for i in range(140):
        p.put(f'many/{i:03}/f', str(i))
    p.git('add', 'a', 'd/b', '.gitignore', 'many'); p.git('commit', '-qm', 'x')
    # One `status` fills the cache; copy it, since times inside differ from run to run.
    p.use('g')
    time.sleep(1.1)
    for _ in range(2):
        git(p.dir, 'status', env={'GIT_OPTIONAL_LOCKS': '1'})
    d = open(f'{p.dir}/.git/index', 'rb').read()
    ok(p.name + ' has a cache', b'UNTR' in d, 'no UNTR')
    p.use('b')
    open(f'{p.dir}/.git/index', 'wb').write(d)
    p.run(['add', 'u1'])
    p.run(['add', 'd/e/c'])
    p.run(['update-index', '--force-remove', 'many/007/f'])
    p.run(['add', 'q/r/s'])
    p.run(['write-tree'])
    commit(p)


@case
def other_versions():
    """Changing the version, version 3, an index without checksum, one with unknown extensions."""
    p = Pair('versions', version=4)
    for n in ('a', 'dir/b', 'dir/c'):
        p.put(n, n)
    p.run(['add', '.'])
    p.git('update-index', '--index-version', '3')
    p.put('d', 'd'); p.run(['add', 'd'])
    p.git('add', '-N', 'dir'); p.put('e', 'e'); p.git('add', '-N', 'e')
    p.run(['add', 'dir/b'])
    p.run(['add', 'e'])
    p.run(['write-tree'])
    for s in 'gb':
        p.use(s)
        f = f'{p.dir}/.git/index'
        d = open(f, 'rb').read()[:-20] + b'XYZW\0\0\0\3abc' + b'EOIE' + struct.pack('>I', 24) + bytes(24)
        open(f, 'wb').write(d + bytes(20))
    p.put('f', 'f'); p.run(['add', 'f'])
    p2 = Pair('skiphash', config=['index.skiphash=true'])
    p2.put('a', 'a'); p2.run(['add', 'a']); commit(p2)
    p2.put('b', 'a'); p2.run(['add', 'b'])


@case
def levels():
    for kv, pre in (('core.compression=0', b'\x78\x01'), ('core.looseCompression=9', b'\x78\xda'), ('core.compression=-1', b'\x78\x9c')):
        p = Pair('level' + kv[-2:], config=[kv])
        p.put('big', os.urandom(3000) + b'abc' * 100000)
        p.put('a', 'a')
        p.run(['add', '.'])
        commit(p)
        for s in 'gb':
            p.use(s)
            i = git(p.dir, 'hash-object', 'big').decode().strip()
            f = f'{p.dir}/.git/objects/{i[:2]}/{i[2:]}'
            ok(f'{p.name} header {s}', open(f, 'rb').read(2) == pre, open(f, 'rb').read(2))
            ok(f'{p.name} mode {s}', os.stat(f).st_mode & 0o777 == 0o444, oct(os.stat(f).st_mode))


@case
def existing_objects():
    """Nothing is written twice, neither what is loose, nor in a pack, nor in an alternate."""
    p = Pair('existing')
    p.put('a', 'packed'); p.put('d/b', 'packed too')
    p.git('add', '.'); p.git('commit', '-qm', 'x'); p.git('repack', '-adq')
    p.run(['add', 'a'])
    p.run(['hash-object', '-w', 'a', 'd/b'])
    ok('existing: no loose copy', git(p.dir, 'count-objects').startswith(b'0 objects'), git(p.dir, 'count-objects'))
    p.put('l', 'loose'); p.run(['hash-object', '-w', 'l'])
    i = git(p.dir, 'hash-object', 'l').decode().strip()
    f = f'{p.dir}/.git/objects/{i[:2]}/{i[2:]}'
    os.utime(f, (1, 1)); ino = os.stat(f).st_ino
    sh([BIN, 'hash-object', '-w', 'l'], p.dir)
    ok('existing: freshened, not replaced', os.stat(f).st_ino == ino and os.stat(f).st_mtime > 1000000000, os.stat(f))
    old = f'{p.dir}/.git'
    q = WORK + '/borrower'
    shutil.rmtree(q, ignore_errors=True); os.makedirs(q); git(q, 'init', '-q')
    open(q + '/.git/objects/info/alternates', 'w').write(old + '/objects\n')
    open(q + '/x', 'w').write('packed')
    r = sh([BIN, 'add', 'x'], q)
    ok('existing: alternate', r[0] == 0 and git(q, 'count-objects').startswith(b'0 objects'), r)
    git(q, 'fsck')


@case
def conversions():
    p = Pair('conversions', config=['filter.f.clean=tr a-z A-Z'])
    crlf, lf = b'a\r\nb\r\n', b'a\nb\n'
    def add(n, d, *cfg):
        """Adds with a setting of the moment; warnings have to be the same too."""
        p.put(n, d)
        out = []
        for side, cmd in (('g', ['git']), ('b', [BIN, *p.args])):
            p.use(side)
            for c in cfg: cmd += ['-c', c]
            r = sh([*cmd, 'add', n], p.dir)
            out.append((bool(r[0]), r[2] if not r[0] else b''))
        ok(f'conversions: {n} {cfg}', out[0] == out[1], out)
        a, b = p.state('g'), p.state('b')
        ok(f'conversions: {n} {cfg} state', a == b, (a[0] == b[0], set(a[1].split(b'\n')) ^ set(b[1].split(b'\n')), a[2:], b[2:], out))
    p.put('.gitattributes', '*.txt text\n*.auto text=auto\n*.id ident\n*.u16 working-tree-encoding=UTF-16\n*.f filter=f\n*.nof filter=other\n*.eol eol=crlf\n*.bin binary\n[attr]mine text\n*.m mine\nsub/*.txt -text\n')
    p.put('sub/.gitattributes', '*.q text\n')
    p.run(['add', '.gitattributes']); p.run(['add', 'sub/.gitattributes'])
    for n, d in {'a.txt': lf, 'a.auto': lf, 'b.auto': crlf + b'\0', 'a.id': b'$Id$ no', 'a.nof': lf, 'a.eol': lf, 'a.bin': crlf, 'a.none': crlf, 'sub/a.txt': crlf, 'e.u16': b'', 'a.m': lf, 'q.q': crlf,
                 'x.txt': crlf, 'x.auto': crlf, 'x.id': b'$Id: abc $', 'x.u16': 'x'.encode('utf-16'), 'y.u16': b'ab', 'x.eol': crlf, 'x.m': crlf, 'sub/x.q': crlf, 'x.f': b'abc', 'mixed.txt': b'a\r\nb\n', 'mixed.auto': b'a\r\nb\n\r'}.items():
        add(n, d)
    for c in (['core.autocrlf=true'], ['core.autocrlf=input'], ['core.safecrlf=true'], ['core.safecrlf=false'], ['core.eol=crlf'], ['core.autocrlf=true', 'core.safecrlf=true']):
        k = c[-1].replace('=', '_') + str(len(c))
        for n, d in {f'{k}': crlf, f'{k}.lf': lf, f'{k}.mix': crlf + lf, f'{k}.txt': crlf, f'{k}l.txt': lf, f'{k}.auto': crlf, f'{k}l.auto': lf, f'{k}.zero': crlf + b'\0'}.items():
            add(n, d, *c)
    # A blob that has CRLF already keeps it under text=auto.
    add('keep', crlf); add('keep', crlf + crlf, 'core.autocrlf=true'); add('keep', lf, 'core.autocrlf=true')
    for r, name in (('true', 'required'), ('false', 'loose')):
        for cmd in ('exit 3', 'no-such-program-here', 'tr a-z A-Z', 'cat; exit 1', 'echo %f; cat'):
            add(f'{name}.f', name, f'filter.f.clean={cmd}', f'filter.f.required={r}')
    p.rm('y.u16')
    p.put('x.f', 'xyz'); p.run(['update-index', '-q', '--refresh'], ['refresh'])
    p.run(['add', '.'])
    p.run(['commit', '-m', 'all'], out=False)


@case
def split_and_sparse():
    p = Pair('split')
    p.put('d/a', 'a'); p.put('e/b', 'b'); p.git('add', '.'); p.git('commit', '-qm', 'x')
    p.use('b')
    f = f'{p.dir}/.git/index'
    keep = open(f, 'rb').read()
    git(p.dir, 'update-index', '--split-index')
    d = open(f, 'rb').read()
    r = sh([BIN, 'write-tree'], p.dir)
    ok('split index', r[0] == 1 and b'unsupported:' in r[2] and open(f, 'rb').read() == d, r)
    open(f, 'wb').write(keep)
    git(p.dir, 'sparse-checkout', 'set', '--sparse-index', 'd')
    r = sh([BIN, 'write-tree'], p.dir)
    ok('sparse index', r[0] == 1 and b'unsupported:' in r[2], r)


@case
def linked_worktree():
    p = Pair('linked')
    p.put('a', 'a'); p.git('add', '.'); p.git('commit', '-qm', 'x')
    p.use('b')
    q = WORK + '/linked.wt'
    shutil.rmtree(q, ignore_errors=True)
    git(p.dir, 'worktree', 'add', '-q', '-b', 'other', q)
    open(q + '/n', 'w').write('n')
    r1 = sh([BIN, 'add', 'n'], q); r2 = sh([BIN, 'commit', '-m', 'in worktree'], q)
    ok('linked worktree', r1[0] == 0 and r2[0] == 0 and git(q, 'log', '--format=%s', 'other') == b'in worktree\nx\n' and git(q, 'status', '--porcelain') == b'', (r1, r2))
    git(q, 'checkout', '-q', '--detach')
    open(q + '/n', 'w').write('nn')
    sh([BIN, 'add', 'n'], q); r = sh([BIN, 'commit', '-m', 'detached'], q)
    ok('detached HEAD', git(q, 'log', '--format=%s', 'HEAD') == b'detached\nin worktree\nx\n' and git(q, 'log', '--format=%s', 'other') == b'in worktree\nx\n', r)


@case
def young_entries():
    """Files changed in the second in which the index was written, before and after, with every setting that decides what of the stat data counts. The files change
    in place and the index gets their inode and change time, so that only the time of the index can give a change away."""
    T, S = 1500000000, 10 ** 9
    fields = ('ctime', 'ctime_ns', 'mtime', 'mtime_ns', 'dev', 'ino', 'mode', 'uid', 'gid', 'size')
    def poke(p, when, path=None, **new):
        for s in 'gb':
            p.use(s); q = f'{p.dir}/.git/index'; x = bytearray(open(q, 'rb').read()); at = 12
            for _ in range(struct.unpack('>I', x[8:12])[0]):
                n = at + (64 if x[at + 60] & 0x40 else 62); e = x.index(0, n)
                if bytes(x[n:e]).decode() == path:
                    for k, v in new.items(): x[at + 4 * fields.index(k):at + 4 * fields.index(k) + 4] = struct.pack('>I', v & 0xffffffff)
                at += (e - at + 8) & ~7
            x[-20:] = hashlib.sha1(x[:-20]).digest(); open(q, 'wb').write(x); os.utime(q, ns=(when, when))
    def now(p, f):
        m = os.lstat(p.path(f)); return dict(ctime=m.st_ctime_ns // S, ctime_ns=m.st_ctime_ns % S, ino=m.st_ino)
    def known(p, name):
        """Both indexes tell the same changes, now and when the index is no longer as young as the file."""
        # A refresh that finds nothing new does not write the index here, so that it stays as young as it is; git writes it.
        for late in (False, True)[:1 if '--refresh' in name else 2]:
            if late: poke(p, (T + 1000) * S)
            v = []
            for s in 'gb': p.use(s); v.append((git(p.dir, 'ls-files', '-m'), git(p.dir, 'status', '--porcelain', '-uno')))
            ok(f'{name} seen {"later" if late else "now"}', v[0] == v[1], v)
    times = {'second before': (T - 1) * S, 'ns before': T * S + 499, 'same ns': T * S + 500, 'ns after': T * S + 501, 'next second': (T + 1) * S}
    changes = {'nothing': None, 'same size': 'abd\n', 'other size': 'abcde\n', 'emptied': '', 'mode': 0o755, 'link': 'g'}
    commands = (['update-index', '--add', 'new'], ['update-index', 'f'], ['add', 'f'], ['update-index', '-q', '--refresh'], ['rm', 'f'])
    flags = (None, '--assume-unchanged', '--skip-worktree', '-N')
    for cfg in ([], ['core.trustctime=false'], ['core.checkstat=minimal'], ['core.filemode=false']):
        for (wn, when), (cn, change), cmd, flag in [(a, b, c, d) for a in times.items() for b in changes.items() for c in commands for d in flags]:
            if (cfg or QUICK) and random.Random(f'{cfg}{wn}{cn}{cmd}{flag}').random() > (0.12 if QUICK else 0.3): continue
            if flag and cmd[0] == 'rm': continue
            p = Pair('young', config=cfg); f = 'l' if cn == 'link' else 'f'
            for n, d in (('f', 'abc\n'), ('g', 'g\n'), ('e', '')): p.put(n, d)
            p.put('l', link='f'); p.git('add', '.'); p.git('commit', '-qm', 'x')
            if flag == '-N': p.git('rm', '-q', '--cached', 'f'); p.git('add', '-N', 'f')
            elif flag: p.git('update-index', flag, f)
            if cn == 'link': p.rm('l'); p.put('l', link=change)
            elif isinstance(change, str): open(p.path('f'), 'r+').write(change); os.truncate(p.path('f'), len(change))
            elif change: os.chmod(p.path('f'), change)
            os.utime(p.path(f), ns=(T * S + 500,) * 2, follow_symlinks=False)
            p.put('new', 'n\n'); poke(p, when, f, **({} if flag == '-N' else dict(now(p, f), mtime=T, mtime_ns=500)))
            c = [f if x == 'f' else x for x in cmd]; name = f'{cfg} {wn}, {cn}, {flag}: {" ".join(c)}'
            p.use('g'); a = sh(['git', *c], p.dir)
            if cmd[0] == 'rm' and a[0] == 0: ok(name + ' (nothing is lost)', cn == 'nothing' or wn == 'next second' or (cn == 'mode' and cfg == ['core.filemode=false']), a); continue
            p.use('b'); b = sh([BIN, *p.args, *(['refresh'] if '--refresh' in c else c)], p.dir)
            # With skip-worktree `git add` tells about sparse checkouts, which this small command line does not.
            if not (flag == '--skip-worktree' and cmd[0] == 'add'): ok(name + ' exit', (a[0] == 0) == (b[0] == 0), (a, b))
            if cmd[0] != 'rm' and '--refresh' not in cmd: x, y = p.state('g'), p.state('b'); ok(name + ' index', x[0] == y[0], (x[0], y[0]))
            known(p, name)
    # What the stat data have to be to count as untouched: `refresh` leaves equal ones as they are.
    for cfg in ([], ['core.trustctime=false'], ['core.checkstat=minimal'], ['core.checkstat=minimal', 'core.trustctime=false']):
        for k in fields:
            if k == 'mode': continue
            p = Pair('stat', config=cfg); p.put('f', 'abc\n'); p.git('add', '.'); p.git('commit', '-qm', 'x')
            e = now(p, 'f'); e.update(size=4, mtime=int(os.lstat(p.path('f')).st_mtime), mtime_ns=0, dev=0, uid=0, gid=0)
            poke(p, (T + 9) * S, 'f', **{k: 0 if k == 'size' else e[k] + 1})
            p.run(['update-index', '-q', '--refresh'], ['refresh'])


@case
def locked():
    p = Pair('locked')
    p.put('a', 'a')
    p.use('b')
    l = f'{p.dir}/.git/index.lock'
    open(l, 'w').close()
    r = sh([BIN, 'add', 'a'], p.dir)
    ok('locked', r[0] == 1 and b'locked' in r[2] and os.path.exists(l) and not os.path.exists(l[:-5]), r)


@case
def random_walk():
    for seed in range(2 if QUICK else 12):
        rnd = random.Random(seed)
        p = Pair(f'random{seed}', version=rnd.choice((2, 4)))
        names = [f'{a}{b}' for a in ('', 'd/', 'd/e/', 'd.x/', 'f/') for b in ('a', 'b', 'e', 'a.b', 'f')] + ['d', 'f/a/b', 'd/e']
        def change():
            n = rnd.choice(names)
            q = p.path(n)
            for i in range(1, len(n)):
                if n[i] == '/' and os.path.lexists(p.path(n[:i])) and not os.path.isdir(p.path(n[:i])):
                    p.rm(n[:i])
            if os.path.isdir(q): p.rm(n)
            k = rnd.random()
            if k < .2:
                if os.path.lexists(q): p.rm(n)
            elif k < .3: p.put(n, link=rnd.choice(('x', 'yy')))
            else: p.put(n, str(rnd.randrange(6)), mode=rnd.choice((0o644, 0o755)))
        for step in range(12 if QUICK else 45):
            for _ in range(rnd.randrange(1, 5)): change()
            k = rnd.random()
            n = rnd.choice(names)
            if k < .35: p.run(['add', n], out=False)
            elif k < .5: p.run(['add', '-A'], ['add', '.'], out=False)
            elif k < .6: p.run(['write-tree'])
            elif k < .7: p.run(['rm', '-q', '-r', '--cached', n], ['rm', '-r', '--cached', n], out=False)
            elif k < .8: p.run(['update-index', '--add', '--remove', *(['--replace'] if rnd.random() < .5 else []), n], out=False)
            elif k < .85: p.run(['read-tree', rnd.choice(('HEAD', '--empty'))])
            else: p.run([*COMMIT, '-m', f's{step}'], ['commit', '-m', f's{step}'], out=False)


@case
def damaged_index():
    p = Pair('damaged')
    for n in ('a', 'd/b', 'd/e/c', 'x/y/z'):
        p.put(n, n)
    p.git('add', '.'); p.git('write-tree'); p.git('update-index', '--index-version', '4')
    p.use('b')
    f = f'{p.dir}/.git/index'
    d4 = open(f, 'rb').read()
    git(p.dir, 'update-index', '--index-version', '2')
    d2 = open(f, 'rb').read()
    rnd = random.Random(5)
    n = 40 if QUICK else 400
    codes = []
    for i in range(n):
        d = bytearray(rnd.choice((d2, d4)))
        k = rnd.randrange(3)
        if k == 0: d = d[:rnd.randrange(1, len(d))]
        else:
            for _ in range(rnd.randrange(1, 4)): d[rnd.randrange(4, len(d) - 20)] = rnd.choice((0, 255, rnd.randrange(256)))
        # Half get a right checksum, so that the parser has to notice.
        if k == 2 and len(d) > 40: d[-20:] = hashlib.sha1(d[:-20]).digest()
        open(f, 'wb').write(d)
        r = sh([BIN, *p.args, rnd.choice(('write-tree', 'refresh')) ], p.dir)
        codes.append(r[0])
        if k < 2 and r[0] == 0 and bytes(d) not in (d2, d4): ok(f'damaged {i} accepted', False, r)
        if r[0] not in (0, 1) or (r[0] == 1 and b'error:' not in r[2]) or os.path.exists(f + '.lock') or (r[0] == 1 and open(f, 'rb').read() != d):
            ok(f'damaged {i}', False, (r, bytes(d)))
    ok('damaged index files', codes.count(1) > n / 2, codes)


@case
def killed():
    """Kills the process at random moments: the repository must stay valid and usable."""
    p = Pair('killed')
    for i in range(300): p.put(f'd{i % 17}/f{i}', f'{i}\n' * 40)
    p.git('add', 'd0'); p.git('commit', '-qm', 'x')
    p.use('b')
    rnd = random.Random(9)
    t0 = time.time(); shutil.copytree(f'{p.dir}/.git', p.dir + '.copy', dirs_exist_ok=True)
    t0 = time.time(); r = sh([BIN, 'add', '.'], p.dir); full = time.time() - t0
    ok('killed: whole run', r[0] == 0, r)
    dead = 0
    for i in range(25 if QUICK else 120):
        if i % 6 == 0:
            for a, ds, fs in os.walk(p.dir + '/.git'):
                for x in ds + fs: os.chmod(os.path.join(a, x), 0o755) if not os.path.islink(os.path.join(a, x)) else None
            shutil.rmtree(p.dir + '/.git'); shutil.copytree(p.dir + '.copy', p.dir + '/.git')
        cmd = ['add', '.'] if i % 3 < 2 else ['commit', '-m', f'c{i}', '--allow-empty']
        q = subprocess.Popen([BIN, *cmd], cwd=p.dir, env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(rnd.random() * full * 1.1)
        q.send_signal(signal.SIGKILL)
        dead += q.wait() != 0
        for l in ('index.lock', 'refs/heads/main.lock', 'HEAD.lock'):
            if os.path.exists(f'{p.dir}/.git/{l}'): os.unlink(f'{p.dir}/.git/{l}')
        r = sh(['git', 'fsck', '--strict'], p.dir)
        good = r[0] == 0 and sh(['git', 'ls-files', '--stage'], p.dir)[0] == 0 and sh(['git', 'write-tree'], p.dir)[0] == 0
        if not good: ok(f'killed {i}', False, r)
    r = sh([BIN, 'add', '.'], p.dir); r2 = sh([BIN, 'commit', '-m', 'end', '--allow-empty'], p.dir)
    ok(f'killed: usable at the end ({dead} deaths)', r[0] == 0 and r2[0] == 0 and dead > (1 if QUICK else 5) and git(p.dir, 'status', '--porcelain') == b'', (r, r2, dead))
    shutil.rmtree(p.dir + '.copy')


@case
def failed_write():
    """A full disk (here: a file size limit) leaves everything as it was."""
    import resource
    p = Pair('full')
    p.put('a', 'a'); p.git('add', 'a'); p.git('commit', '-qm', 'x')
    p.put('big', os.urandom(200000))
    p.use('b')
    before = p.state('b')
    def limit():
        signal.signal(signal.SIGXFSZ, signal.SIG_IGN); resource.setrlimit(resource.RLIMIT_FSIZE, (4096, 4096))
    q = subprocess.run([BIN, 'add', '.'], cwd=p.dir, env=ENV, preexec_fn=limit, capture_output=True)
    left = [x for a, _, fs in os.walk(f'{p.dir}/.git/objects') for x in fs if x.startswith('tmp_')]
    ok('failed write', q.returncode == 1 and b'cannot write' in q.stderr and p.state('b') == before and not left, (q, left))


@case
def round_trips():
    """Every commit, tag and tree of git.git parses and writes back to the same id; signatures as `git log` shows them."""
    names = git(BIG, 'cat-file', '--batch-all-objects', '--batch-check=%(objecttype) %(objectname)', '--unordered').split(b'\n')
    kinds = {}
    for l in names[:-1]:
        k, i = l.split(b' ')
        kinds.setdefault(k.decode(), []).append(i)
    for k in ('commit', 'tag', 'tree'):
        ids = kinds.get(k, [])
        if QUICK: ids = ids[::25]
        inp = b'\n'.join(ids) + b'\n'
        r = sh([BIN, '-C', BIG, 'rewrite'], '/', inp)
        ok(f'round trip of {len(ids)} {k}s', r[0] == 0 and r[1] == inp and ids, (r[0], r[2]))
    ids = kinds['commit'][::25 if QUICK else 1]
    inp = b'\n'.join(ids) + b'\n'
    want = sh(['git', '--no-replace-objects', '-c', 'i18n.logOutputEncoding=', 'log', '--no-walk=unsorted', '--stdin', '--encoding=', '--format=%an%n%ae%n%at%n%cn%n%ce%n%ct'], BIG, inp)
    got = sh([BIN, '-C', BIG, 'idents'], '/', inp)
    ok(f'signatures of {len(ids)} commits', got[1] == want[1], next(((a, b) for a, b in zip(got[1].split(b'\n'), want[1].split(b'\n')) if a != b), (len(got[1]), len(want[1]), got[2], want[2])))


@case
def real_tree():
    """All files of git.git: same commit, same index bytes. Its .bat files have line ends that need a conversion, so change them."""
    if QUICK: return
    p = Pair('real')
    t = subprocess.Popen(['git', '-C', BIG, 'archive', 'HEAD'], stdout=subprocess.PIPE)
    subprocess.run(['tar', 'x', '-C', p.dir], stdin=t.stdout, check=True); t.wait()
    subprocess.run("find . -name '*.bat' -exec sed -i 's/\\r$//' {} +; find . -path './.?' -prune -o -type f -exec touch -d @1000000000 {} +", shell=True, cwd=p.dir, check=True)
    p.run(['add', '.'])
    commit(p)


@case
def odd_objects():
    """Objects no current git would write."""
    q = WORK + '/odd'
    shutil.rmtree(q, ignore_errors=True); os.makedirs(q); git(q, 'init', '-q')
    t = git(q, 'write-tree').strip()
    for sig in (b'A <a> 5 +0000', b'A<a>5+0000', b'A <a>', b'<> 0 +0000', b'A <a b> c> 7 -0100', b'A <a> 5 0100', b'A <a> x +0100', b'A <a> 5', b' A  <a> 5 +0x', b'A <a>\t5\t+0100', b'A <a> 99999999999999999999999 +0100', b'A <a> 5 +99999999999'):
        d = b'tree ' + t + b'\nauthor ' + sig + b'\ncommitter ' + sig + b'\nx-odd\ngpgsig a\n  b\n \n c\nencoding x\n\nm'
        i = git(q, 'hash-object', '-t', 'commit', '-w', '--stdin', '--literally', inp=d).strip()
        r = sh([BIN, 'rewrite'], q, i + b'\n')
        ok(f'odd commit {sig}', r[1] == i + b'\n', r)
        want = git(q, 'log', '-1', '--encoding=', '--format=%an%n%ae%n%cn%n%ce', i.decode()).split(b'\n')
        got = sh([BIN, 'idents'], q, i + b'\n')[1].split(b'\n')
        ok(f'odd signature {sig}', [got[k] for k in (0, 1, 3, 4)] == want[:4], (got, want))
    for d in (b'tree ' + t, b'tree ' + t + b'\n', b'tree ' + t + b'\n\n', b'tree ' + t + b'\nauthor x\ncommitter y'):
        i = git(q, 'hash-object', '-t', 'commit', '-w', '--stdin', '--literally', inp=d).strip()
        ok(f'odd commit {d[45:]}', sh([BIN, 'rewrite'], q, i + b'\n')[1] == i + b'\n')
    for d in (b'0100644 a\0' + b'1' * 20 + b'0040000 b\0' + b'2' * 20, b'100664 z\0' + b'1' * 20 + b'0 a\0' + b'1' * 20):
        i = git(q, 'hash-object', '-t', 'tree', '-w', '--stdin', '--literally', inp=d).strip()
        ok(f'odd tree {d[:9]}', sh([BIN, 'rewrite'], q, i + b'\n')[1] == i + b'\n')
    for d in (b'', b'100644 a', b'100644 a\0' + b'1' * 19, b'100644 \0' + b'1' * 20, b'1006x4 a\0' + b'1' * 20):
        r = sh([BIN, 'hash-object', '-t', 'tree', '--stdin'], q, d)
        ok(f'bad tree {d[:9]}', r[0] == (1 if d else 0), r)


def main():
    if '--no-build' not in FLAGS:
        r = subprocess.run(['blood', 'build', 'bgit.write.main', '-o', BIN], cwd=ROOT, capture_output=True)
        if r.returncode:
            sys.exit(r.stdout.decode() + r.stderr.decode())
    os.umask(0o022)
    os.makedirs(WORK, exist_ok=True)
    n = 0
    for c in CASES:
        if ONLY and not any(c.__name__.startswith(o) for o in ONLY): continue
        n += 1
        try:
            c()
        except Exception as e:
            ok(c.__name__, False, repr(e))
    print(f'{n} groups, {passed + len(failed)} checks, {passed} passed, {len(failed)} failed')
    sys.exit(bool(failed))


if __name__ == '__main__':
    main()
