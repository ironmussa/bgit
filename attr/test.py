#!/usr/bin/env python3
"""Tests of bgit.attr against git, through the commands that use it. Run: python3 -I attr/test.py [--quick] [--no-build] [NAME...]
BGIT names another program than bin/bgit."""
import contextlib, importlib.util, io, os, random, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('cli_test', ROOT + '/cli/test.py')
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
H = C.H
H.WORK = f'{ROOT}/work/attr/t'
BIN, Twin, ok, git, sh = C.BIN, C.Twin, C.ok, C.git, C.sh
CASES = []
FILTER = f'{ROOT}/attr/tests/filter.py'


def case(f):
    CASES.append(f)
    return f


def apart(x, y):
    """The first records that differ."""
    s = b'\0' if b'\0' in x + y else b'\n'
    x, y = x.split(s), y.split(s)
    return [(a, b) for a, b in zip(x + [None] * len(y), y + [None] * len(x)) if a != b][:4]


class Pair(Twin):
    """A twin whose messages on standard error count too, and whose two git directories stay outside while they rest."""
    def side(self, s): return f'{self.dir}.{s}'

    def __init__(self, name, config=()):
        for s in 'gb': subprocess.run(['rm', '-rf', f'{H.WORK}/{name}.{s}'])
        super().__init__(name, config)
        for s in 'gb': os.rename(f'{self.dir}/.{s}', self.side(s)); open(self.side(s) + '/info/exclude', 'w').close()

    def use(self, side):
        if self.now == side: return
        if self.now: os.rename(f'{self.dir}/.git', self.side(self.now))
        if side: os.rename(self.side(side), f'{self.dir}/.git')
        self.now = side

    def __call__(self, *a, err=True, **k):
        out = k.pop('out', True)
        said = io.StringIO()
        with contextlib.redirect_stdout(said): r1, r2 = super().__call__(*a, out=False, **k)
        if b'internal error' in r1[2]: H.failed[:] = [x for x in H.failed if not x.startswith(f'{self.name}#{self.n} ')]; return r1, r2  # git gives up on its own
        print(end=said.getvalue())
        if out: ok(f'{self.name}#{self.n} {" ".join(map(str, a))[:80]} output', r1[1] == r2[1], apart(r1[1], r2[1]))
        if err and r1[0] < 128: ok(f'{self.name}#{self.n} {" ".join(map(str, a))[:80]} messages', r1[2] == r2[2], (r1[2], r2[2]))
        return r1, r2

    def ask(self, *a, **k):
        """For commands that only read."""
        return self(*a, state=False, **k)


NAMES = ['a', 'b', 'A', 'foo', 'Foo', 'foo.c', 'bar.h', 'x y', '[z]', 'a*b', 'q?', 'ba\\r', '.h', 'dir', 'sub', '#c', '!n', 'tab\tx', 'é']


def tree(p, r, n=40):
    """Random files; returns their paths."""
    out = []
    for _ in range(n):
        q = '/'.join(r.choice(NAMES) for _ in range(r.randint(1, 4)))
        full = os.path.join(p.dir, q)
        try:
            os.makedirs(os.path.dirname(full), exist_ok=True)
            if not os.path.exists(full): open(full, 'w').write(q); os.utime(full, (1000000000 - len(out),) * 2); out.append(q)
        except (NotADirectoryError, FileExistsError): pass
    return out


def pattern(r):
    parts = []
    for _ in range(r.randint(1, 3)):
        w = r.choice(NAMES + ['*', '**', '*.c', 'f*', '?', '[a-f]*', '[!a]', '[[:upper:]]*', '*o', '\\#c', '\\!n', 'x\\ y', 'fo[', 'a**b', 'FOO', '*.H', '[^b]?r'])
        parts.append(w)
    s = '/'.join(parts)
    return r.choice(['', '', '', '/']) + s + r.choice(['', '', '', '/'])


def rounds(few, many): return few if H.QUICK else many


@case
def ignoring():
    for seed in range(rounds(12, 80)):
        r = random.Random(seed)
        fold = seed % 3 == 0
        p = Pair(f'ignoring{seed}', config=[f'core.ignorecase={"true" if fold else "false"}', f'core.quotepath={"false" if seed % 5 == 0 else "true"}'])
        files = tree(p, r)
        def rules(n): return ''.join(r.choice(['', '', '!']) + pattern(r) + r.choice(['', '', ' ', '\r']) + '\n' for _ in range(n))
        def put(q, d):
            f = os.path.join(p.dir, q)
            if os.path.isdir(os.path.dirname(f)): open(f, 'w').write(d)
        some = r.sample(files, 6)
        p.git('add', '-f', '--', *[':(top,literal)' + x for x in some])
        put('.gitignore', rules(5))
        for q in r.sample(files, 5):
            if '/' in q: put(q.rsplit('/', 1)[0] + '/.gitignore', rules(2))
        more = rules(2)
        for s in 'gb':
            p.use(s); open(p.dir + '/.git/info/exclude', 'a').write(more)
        dirs = sorted({'/'.join(q.split('/')[:k]) for q in files for k in range(1, q.count('/') + 1)})
        words = files + dirs + [d + '/' for d in dirs] + ['nope', 'nope/x']
        inp = b''.join(os.fsencode(w) + b'\0' for w in words)
        for o in ([], ['-v'], ['-v', '-n'], ['-v', '-n', '--no-index']):
            p.ask('check-ignore', '-z', '--stdin', *o, inp=inp)
        p.ask('check-ignore', '-v', '--', *[w for w in words[:15] if w[0] not in ':'])
        cwd = r.choice(dirs) if dirs else '.'
        for o in (['-o'], ['-o', '--exclude-standard'], ['-o', '-i', '--exclude-standard'], ['-o', '--directory'], ['-o', '--directory', '--exclude-standard'], ['-o', '--directory', '--no-empty-directory', '--exclude-standard'],
                  ['-o', '-i', '--directory', '--exclude-standard'], ['-o', '-i', '--directory', '--no-empty-directory', '--exclude-standard'], ['-c', '-i', '--exclude-standard'], ['-c', '-o', '-t', '-x', pattern(r)],
                  ['-o', '-i', '-X', '.gitignore'], ['-o', '--exclude-per-directory=.gitignore'], ['-k'], ['-o', '-k', '-t']):
            p.ask('ls-files', *o); p.ask('ls-files', '-z', *o, cwd=cwd)
        p.ask('status', '--porcelain', '-uall'); p.ask('status', '--porcelain')
        p('add', '-A', err=False)


@case
def ignoring_words():
    p = Pair('ignoring-words')
    p.put('.gitignore', '*.o\n!keep.o\ndir/\n"q"\n'); p.put('a.o'); p.put('keep.o'); p.put('dir/x'); p.put('"q"'); p.put('t.o'); p.git('add', '-f', 't.o')
    for a in (['a.o'], ['keep.o'], ['-v', 'keep.o'], ['dir'], ['dir/x'], ['-q', 'a.o'], ['-q', 'x'], ['t.o'], ['--no-index', 't.o'], ['"q"'], ['./a.o', '../ignoring-words/a.o'], [':/a.o'], ['.'],
              [], ['-q', 'a', 'b'], ['-q', '-v', 'a'], ['-n', 'a'], ['-z', 'a'], ['--stdin', 'a'], ['../x']):
        p.ask('check-ignore', *a)
    p.ask('check-ignore', '-v', '--stdin', inp=b'a.o\n"a\\056o"\n"\\"q\\""\nx\n')
    p.ask('check-ignore', '--stdin', inp=b'"bad\n')
    p.ask('check-ignore', '-v', 'x', '../a.o', cwd='dir')
    os.symlink('dir', p.path('link')); p.ask('check-ignore', 'link/x'); p.ask('check-ignore', 'link')
    for s in 'gb':
        p.use(s); git(p.dir, 'config', 'core.excludesFile', p.dir + '/mine')
    p.put('mine', 'zz\n!a.o\n'); p.ask('check-ignore', '-v', 'zz', 'a.o')


ATTRS = ['text', '-text', 'text=auto', 'eol=lf', 'eol=crlf', 'binary', 'diff', '-diff', '!diff', 'diff=x', 'mine', '-mine', '!mine', 'mine=3', 'other', 'other=a=b', 'crlf', 'crlf=input', '-crlf', 'filter=f', 'ident', '-', '=x', 'a b', 'builtin_x', 'xx.y-z_1', 'export-subst', 'deep']


@case
def attributes():
    for seed in range(rounds(12, 100)):
        r = random.Random(1000 + seed)
        p = Pair(f'attributes{seed}', config=[f'core.ignorecase={"true" if seed % 3 == 0 else "false"}'])
        files = tree(p, r)
        def quoted(s): return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\t', '\\t') + '"' if ' ' in s or '\t' in s or r.random() < 0.2 else s
        def rules(n, macros):
            out = []
            for _ in range(n):
                w = ' '.join(r.choice(ATTRS) for _ in range(r.randint(0, 4)))
                out.append(f'[attr]{r.choice(["mine", "deep", "binary", "other"])} {w}' if macros and r.random() < 0.3 else r.choice(['', '', '  ', '!']) + quoted(pattern(r)) + r.choice([' ', '\t', '  ']) + w)
            return '\n'.join(out) + r.choice(['\n', ''])
        def put(q, d):
            f = os.path.join(p.dir, q)
            if os.path.isdir(os.path.dirname(f)): open(f, 'w').write(d)
        put('.gitattributes', rules(8, True))
        for q in r.sample(files, 6):
            if '/' in q: put(q.rsplit('/', 1)[0] + '/.gitattributes', rules(3, False))
        p.git('-c', 'core.ignorecase=false', 'add', '-A'); p.git('commit', '-qm', 'x')
        put('.gitattributes', rules(8, True))
        mine = p.path('mine.txt')
        open(mine, 'w').write(rules(3, True))
        more = rules(2, True)
        for s in 'gb':
            p.use(s); open(p.dir + '/.git/info/attributes', 'w').write(more); git(p.dir, 'config', 'core.attributesFile', mine)
        dirs = sorted({'/'.join(q.split('/')[:k]) for q in files for k in range(1, q.count('/') + 1)})
        inp = b''.join(os.fsencode(w) + b'\0' for w in files + dirs + [d + '/' for d in dirs] + ['nope'])
        for o in (['-a'], ['--cached', '-a'], ['--source', 'HEAD', '-a'], ['text', 'eol', 'mine', 'diff', 'nothing', 'deep', 'filter']):
            p.ask('check-attr', '-z', '--stdin', *o, inp=inp, err=False)
        p.ask('check-attr', '-a', '--', *files[:9], err=False); p.ask('check-attr', 'mine', '--', *files[:9], err=False)
        p.ask('ls-files', '--eol', err=False); p.ask('ls-files', '-o', '-c', '--eol', '-z', err=False)
        for w in ('mine', '-mine', '!mine', 'text', 'diff=x', 'mine other', '-diff -text'):
            p.ask('ls-files', f':(attr:{w})', err=False); p.ask('ls-files', ':/', f':(exclude,attr:{w})', err=False)
        p.ask('ls-files', '-o', ':(attr:text)', err=False)


@case
def attribute_words():
    p = Pair('attribute-words')
    p.put('.gitattributes', '*.c text\nd/ folder\nd inner\n'); p.put('a.c'); p.put('d/x.c'); p.put('d/.gitattributes', 'x* deep\n')
    for a in ([], ['text'], ['text', 'a.c'], ['-a'], ['-a', 'a.c'], ['-a', '--', 'a.c'], ['x', '--', 'a.c', 'd/x.c'], ['-a', 'text', '--', 'a.c'], ['--', 'a.c'], ['text', 'deep', '--', 'd/x.c'], ['--stdin', 'text', '--', 'a.c'], ['-bad', 'a.c'], ['b@d', 'a.c'],
              ['-a', 'd', 'd/'], ['-a', '../x'], ['--source', 'nope', '-a', 'a.c'], ['-a', 'd//x.c']):
        p.ask('check-attr', *a, err=False)
    p.ask('check-attr', '-a', 'x.c', '../a.c', cwd='d'); p.ask('check-attr', '--stdin', '-a', inp=b'a.c\n"d/x\\056c"\n')
    bare = p.dir + '.git'
    p.git('add', '.'); p.git('commit', '-qm', 'x')
    subprocess.run(['rm', '-rf', bare]); git(p.dir, 'clone', '-q', '--bare', '.', bare)
    open(bare + '/info/attributes', 'w').write('*.c more\n')
    for a in (['-a', 'a.c'], ['-a', '--source', 'HEAD', 'd/x.c'], ['--cached', '-a', 'a.c']):
        x, y = sh(['git', 'check-attr', *a], bare), sh([BIN, 'check-attr', *a], bare)
        ok(f'bare check-attr {a}', x[:2] == y[:2], (x, y))


def beyond(words, cwd):
    """git reads behind the end of an exclusion that is shorter than the folder that the others share. What it prints then is chance."""
    no, yes = [], []
    for w in words:
        m = w[:w.index(')') + 1] if w.startswith(':(') else w[:2] if w[:2] in (':!', ':^') else ''
        t = os.path.normpath(os.path.join('.' if 'top' in m or w.startswith(':/') else cwd, w[len(m):].lstrip(':/') or '.'))
        (no if 'exclude' in m or m in (':!', ':^') else yes).append(0 if t in ('.', '..') else len(t))
    return bool(no and yes) and min(no) < max(yes)


def dotted(words):
    """Counted from the top, a path is taken as it is, and no file has one with `.` or `..` in it. git lists `./a` for it now and then, or warns, depending
    on what the index has; bgit never does."""
    return any(m and '/' in m[1] and any(x in ('.', '..') for x in m[1].split('/')) for m in (re.match(r'(?::/|:\([^)]*top[^)]*\))(.*)', w, re.S) for w in words))


@case
def pathspecs():
    magic = ['', '', '', ':/', ':!', ':^', ':(top)', ':(literal)', ':(icase)', ':(glob)', ':(exclude)', ':(glob,icase)', ':(top,literal)', ':(icase,exclude)', ':(exclude,glob)', ':(top,glob,exclude)', ':(,top)', '::', ':(literal,icase)']
    for seed in range(rounds(12, 100)):
        r = random.Random(2000 + seed)
        p = Pair(f'pathspecs{seed}')
        files = tree(p, r)
        p.git('add', '--', *[':(top,literal)' + x for x in files[::2]])
        dirs = sorted({'/'.join(q.split('/')[:k]) for q in files for k in range(1, q.count('/') + 1)}) or ['.']
        def word():
            w = r.choice([pattern(r).lstrip('/'), pattern(r).lstrip('/'), r.choice(files), r.choice(dirs), r.choice(dirs) + '/', '.', '*', '*/' + r.choice(NAMES), r.choice(files).upper(), './' + r.choice(files), '..', '../' + r.choice(files)])
            return r.choice(magic) + w
        for _ in range(25):
            ws = [word() for _ in range(r.randint(1, 3))]
            cwd = r.choice(dirs + ['.', '.'])
            if beyond(ws, cwd) or dotted(ws): continue
            p.ask('ls-files', '--', *ws, cwd=cwd, err=False)
            p.ask('ls-files', '-o', '--', *ws, cwd=cwd, err=False)
            p.ask('ls-files', '-o', '--directory', '--', *ws, cwd=cwd, err=False)
            p.ask('ls-files', '-c', '-o', '--error-unmatch', '--', *ws, cwd=cwd)
    p = Pair('pathspec-words')
    p.put('a'); p.put('d/b'); p.git('add', '.')
    for w in ('', ':', ':/', ':(', ':(top', ':(nope)a', ':(literal,glob)a', ':(attr:)a', ':(attr:x,attr:y)a', ':(attr:-)a', ':%a', ':(top)', ':(top)..', '/etc', p.dir, p.dir + '/d', p.dir + '/', '/', ':!a', ':(attr:a b=c -d !e)'):
        p.ask('ls-files', '--', w, err=False); p.ask('ls-files', '--', w, cwd='d', err=False)


@case
def listing():
    p = Pair('listing')
    p.put('a.txt', 'one\ntwo\nthree\n'); p.put('d/b.txt', 'b\n' * 30); p.put('d/e/c c', 'c\n'); p.put('run.sh', '#!/bin/sh\n', mode=0o755)
    p.git('add', '.'); p.git('commit', '-qm', 'first')
    p.put('d/b.txt', 'changed\n'); p.rm('a.txt'); p.put('new'); p.put('d/e/new2'); os.makedirs(p.path('empty/x')); os.chmod(p.path('run.sh'), 0o644)
    p.git('update-index', '--assume-unchanged', 'd/e/c c')
    os.makedirs(p.path('repo')); git(p.path('repo'), 'init', '-q'); p.put('repo/f')
    for cwd in ('.', 'd', 'd/e'):
        for a in ([], ['-s'], ['-d'], ['-m'], ['-o'], ['-t', '-c', '-d', '-m', '-o'], ['-d', '-m'], ['-d', '-m', '--deduplicate'], ['-c', '-m', '--deduplicate'], ['-v', '-c'], ['-v', '-c', '-m', '-o'], ['-z', '-s'], ['--full-name', '-c', '-o'], ['--eol'], ['--eol', '-o', '-c'], ['-s', '--abbrev'], ['-s', '--abbrev=2'], ['-s', '--abbrev=12'],
                  ['-o', '--directory'], ['-o', '--directory', '--no-empty-directory'], ['-t', '-s', '-m'], ['-u'], ['--format=%(objectmode) %(objecttype) %(objectname) %(objectsize) %(objectsize:padded)|%(stage)|%(eolinfo:index)|%(eolinfo:worktree)|%(eolattr)|%(path)%x41%%%n'],
                  ['--format=%(path)', '-m', '-d', '-z'], ['--format=%(nope)'], ['--format=x', '-s'], ['--format=%x'], ['--format=%(path'], ['-i'], ['-i', '-o'], ['-i', '-o', '-X', 'nofile'], ['--error-unmatch', 'nofile'], ['--error-unmatch', '.', 'nofile', 'zz']):
            p.ask('ls-files', *a, cwd=cwd, err='error-unmatch' in a[0] if a else True)
    p.git('add', '-A', '.', ':!repo'); p.git('commit', '-qm', 'two')
    for b, d in (('x', 'x\n'), ('y', 'y\n')):
        p.git('checkout', '-q', '-b', b, 'HEAD~' + ('0' if b == 'x' else '1'), '-f'); p.put('d/b.txt', d); p.git('add', 'd/b.txt'); p.git('commit', '-qm', b)
    for s in 'gb': p.use(s); git(p.dir, 'checkout', '-qf', 'y'); git(p.dir, 'merge', '-q', 'x', check=False)
    for a in ([], ['-u'], ['-s'], ['-t'], ['-u', '-z'], ['-m', '-t'], ['-m', '--deduplicate'], ['--deduplicate'], ['-c', '-t', 'd'], ['--eol', '-s']): p.ask('ls-files', *a)


@case
def adding_and_removing():
    """add and rm with pathspecs of every kind."""
    magic = ['', '', '', '', ':/', ':!', ':(literal)', ':(icase)', ':(glob)', ':(top,exclude)', ':(attr:text)']
    for seed in range(rounds(12, 100)):
        r = random.Random(5000 + seed)
        p = Pair(f'adding{seed}')
        files = tree(p, r)
        p.git('add', '-f', '--', *[':(top,literal)' + x for x in files[::3]]); p.git('commit', '-qm', 'x')
        open(p.dir + '/.gitignore', 'w').write(''.join(pattern(r) + '\n' for _ in range(3))); open(p.dir + '/.gitattributes', 'w').write('*a* text\nsub text\n')
        dirs = sorted({'/'.join(q.split('/')[:k]) for q in files for k in range(1, q.count('/') + 1)})
        def word():
            w = r.choice([pattern(r).lstrip('/'), r.choice(files), r.choice(files), r.choice(dirs), r.choice(dirs) + '/', '.', '*', './' + r.choice(files), 'nope'])
            return r.choice(magic) + w
        for _ in range(14):
            for q in r.sample(files, 3):
                f = p.path(q)
                if os.path.exists(f):
                    if r.random() < 0.4: os.unlink(f)
                    else: p.put(q, str(r.random()))
            cwd = r.choice([d for d in dirs if os.path.isdir(p.path(d))] + ['.', '.', '.'])
            for a in (['add', *r.choice([[], [], ['-u'], ['-f'], ['-A']]), '--', *[word() for _ in range(r.randint(1, 3))]], ['rm', '--cached', *r.choice([[], ['-r'], ['-r', '-f'], ['--ignore-unmatch', '-r', '-f']]), '--', *[word() for _ in range(r.randint(1, 2))]]):
                bad = len(H.failed)
                p(*a, cwd=cwd, err=False)
                if len(H.failed) > bad: break
            else: continue
            break


@case
def cleaning():
    for seed in range(rounds(10, 80)):
        r = random.Random(4000 + seed)
        base = None
        for opts in (['-n'], ['-n', '-d'], ['-n', '-x'], ['-n', '-d', '-x'], ['-n', '-X'], ['-n', '-d', '-X'], ['-n', '-d', '-ffx'], ['-f'], ['-f', '-d'], ['-f', '-d', '-x'], ['-f', '-X', '-d'], ['-f', '-f', '-d'], ['-f', '-e', '*o*', '-x'], ['-f', '-q', '-d'], ['-n', 'WORD'], ['-f', 'WORD'], ['-f', '-x', 'WORD', 'WORD']):
            r = random.Random(4000 + seed)
            p = Pair('cleaning')
            files = tree(p, r)
            for x in files[::4]: p.git('add', '-f', '--', ':(top,literal)' + x)
            open(p.dir + '/.gitignore', 'w').write(''.join(pattern(r) + '\n' for _ in range(3)))
            dirs = sorted({'/'.join(q.split('/')[:k]) for q in files for k in range(1, q.count('/') + 1)})
            os.makedirs(p.dir + '/empty/x'); git(p.dir, 'init', '-q', r.choice(dirs) + '/repo')
            os.symlink('a', p.dir + '/link')
            cwd = r.choice(dirs + ['.', '.'])
            words = [r.choice([r.choice(dirs), r.choice(files), '*', pattern(r).lstrip('/!:#'), '.']) if o == 'WORD' else o for o in opts]
            keep = p.dir + '.keep'
            subprocess.run(['rm', '-rf', keep]); p.use(None); subprocess.run(['cp', '-a', p.dir, keep])
            seen = []
            def back():
                seen.append(H.listing(p.dir)); p.use(None)
                subprocess.run(f'find {p.dir} -mindepth 1 -delete; cp -a {keep}/. {p.dir}', shell=True)
            r1, r2 = p('clean', *words, cwd=cwd, setup=back, out=False)
            ok(f'{p.name} {seed} {words} {cwd} output', sorted(r1[1].split(b'\n')) == sorted(r2[1].split(b'\n')), apart(*[b'\n'.join(sorted(x[1].split(b'\n'))) for x in (r1, r2)]))
            now = H.listing(p.dir)
            ok(f'{p.name} {seed} {words} {cwd} files', seen[0] == now, (set(map(str, seen[0])) ^ set(map(str, now))))
    # A pattern that is for a folder but for nothing in it, and folders above the user with `icase`.
    for i, files in enumerate((['p/f'], ['p/s/f'], ['p/f', 'p/s/f'], ['p/s/t/f'], ['p/.x/f', 'p/f'])):
        p = Pair(f'patterned{i}'); p.put('q'); p.git('add', 'q')
        for f in files: p.put(f)
        for w in ([':(glob)*/'], [':(glob)p/*'], [':(glob)p/*/'], ['?/'], ['*/'], [':(glob)p/s/*'], ['p', ':!*/f'], ['.', ':!p/s']):
            p.ask('clean', '-n', '-d', '--', *w); p.ask('ls-files', '-o', '--directory', '--', *w)
        for w in ('.', '*', '../*', 'f'):
            for d in {os.path.dirname(f) for f in files}: p.ask('ls-files', '-o', '--', ':(icase)' + w, cwd=d)
    p = Pair('clean-words')
    p.put('x'); p.ask('clean'); p.ask('clean', '-x', '-X', '-n')
    for s in 'gb': p.use(s); git(p.dir, 'config', 'clean.requireForce', 'false')
    p.ask('clean', '-n'); p.ask('clean', setup=lambda: p.put('x'))


@case
def beside_exclusions():
    """Ignored folders beside a pathspec that excludes: git lists them although no other pathspec names them."""
    shapes = ((['a/a', 'b/c/a', 'b/ig/a', 'd.o/y.o', 'ig/a', 'k'], ['a/a'], '*.o\nig/\n'), (['a/k', 'a/ig/x', 'ig/x.o', 'x.o', 'b/k'], ['a/k'], '*.o\nig/\n'), (['ig/a/b', 'a/x.c', 'w/x.o'], ['a/x.c'], 'ig\nw/\n'))
    for i, (files, known, rules) in enumerate(shapes):
        p = Pair(f'beside{i}')
        for f in files: p.put(f, 'x\n')
        p.put('.gitignore', rules); p.git('add', '-f', *known)
        for w in ([':!*.o'], ['a', ':!*.o'], ['zz', ':!*.o'], [':!*.o', 'a'], ['a', ':!b*'], ['a', ':(exclude,glob)*.o'], ['.', ':!*.o'], ['*.o', ':!zz']):
            for c in (['ls-files', '-o', '--ignored', '--exclude-standard', '--directory'], ['ls-files', '-o', '--ignored', '--exclude-standard'], ['clean', '-n', '-d'], ['clean', '-n', '-d', '-x'], ['clean', '-n', '-d', '-X'], ['status', '--porcelain', '--ignored'], ['status', '--porcelain', '--ignored=matching']):
                p.ask(*c, '--', *w)


CRLF, LF = b'a\r\nb\r\n', b'a\nb\n'
SAMPLES = {'crlf': CRLF, 'lf': LF, 'mixed': CRLF + LF, 'cr': b'a\rb\n', 'crcr': b'a\r\r\nb\r\n', 'nul': CRLF + b'\0', 'none': b'abc', 'empty': b'', 'odd': b'\x01\x02\r\n', 'end': b'a\r\n\x1a', 'id': b'$Id$\r\nx $Id: abc $ $Id: two words $\n', 'ids': b'$Id: \n$ $Id$$Id$ $Idx$ $Id'}


@case
def conversions():
    """Every combination of attributes and settings, in and back out: add, status, diff of stat data, hash-object."""
    kinds = ['', 'text', '-text', 'text=auto', 'text eol=crlf', 'text eol=lf', 'text=auto eol=crlf', 'text=auto eol=lf', 'eol=crlf', 'crlf', '-crlf', 'crlf=input', 'text=input', 'text=input eol=crlf', 'crlf=input eol=crlf', 'ident', 'text ident', 'ident eol=crlf', 'text=auto -crlf', '-text eol=crlf']
    config = [[], ['core.autocrlf=true'], ['core.autocrlf=input'], ['core.eol=crlf'], ['core.safecrlf=true'], ['core.safecrlf=false'], ['core.autocrlf=true', 'core.safecrlf=true'], ['core.autocrlf=input', 'core.eol=crlf']]
    for n, cfg in enumerate(config[:3] if H.QUICK else config):
        p = Pair(f'conversions{n}', config=cfg)
        p.put('.gitattributes', ''.join(f'k{i}/* {k}\n' for i, k in enumerate(kinds) if k))
        for i in range(len(kinds)):
            for s, d in SAMPLES.items(): p.put(f'k{i}/{s}', d)
            p.ask('hash-object', *[f'k{i}/{s}' for s in SAMPLES]); p('hash-object', '-w', f'k{i}/mixed', f'k{i}/lf')
            p.ask('hash-object', '--no-filters', f'k{i}/mixed'); p.ask('hash-object', '--stdin', f'--path=k{i}/zz', inp=CRLF)
        p('add', '.')
        for i in range(len(kinds)): p(*'add'.split(), f'k{i}')
        for i in range(len(kinds)): p('add', f'k{i}/lf', f'k{i}/crlf', f'k{i}/id')
        p.git('add', '.', check=False); p.git('commit', '-qm', 'x')
        p.ask('status', '--porcelain', err=False)
        # The other line ends: modified or not?
        for i in range(len(kinds)):
            p.put(f'k{i}/lf', CRLF); p.put(f'k{i}/crlf', LF); p.put(f'k{i}/mixed', LF + CRLF); p.put(f'k{i}/id', b'$Id: 123 $\nx $Id$ $Id: two words $\n')
        p.ask('status', '--porcelain', err=False); p.ask('ls-files', '-m', err=False); p.ask('ls-files', '--eol')
        p('update-index', '--refresh', err=False)
        p('commit', '-aqm', 'again')


@case
def line_ends_out():
    """What a checkout makes of blobs that are stored as they are, also of a lone CR, for each way to say what the line ends are."""
    kinds = ['', 'text', '-text', 'text=auto', 'text=input', 'crlf', '-crlf', 'crlf=input', 'eol=crlf', 'eol=lf'] + [f'{t} {e}' for t in ('text', '-text', 'text=auto', 'text=input', 'crlf', '-crlf', 'crlf=input') for e in ('eol=crlf', 'eol=lf')]
    blobs = [*SAMPLES.values(), b'a\rb\r\nc\n', b'\r', b'a\n\r', b'a\r\r\nb\n', b'x\ny\r', b'a\0b\n', b'\n', b'a\x01\x02b\n']
    d = f'{H.WORK}/line_ends_out'; subprocess.run(['rm', '-rf', d]); os.makedirs(d); git(d, 'init', '-q')
    names = [f'k{i}/{j}' for i in range(len(kinds)) for j in range(len(blobs))]
    for i in range(len(kinds)): os.makedirs(f'{d}/k{i}')
    for n in names: open(f'{d}/{n}', 'wb').write(blobs[int(n.split('/')[1])])
    git(d, 'add', '.'); open(d + '/.gitattributes', 'w').write(''.join(f'k{i}/* {k}\n' for i, k in enumerate(kinds) if k))
    for cfg in ([], ['core.autocrlf=true'], ['core.autocrlf=input'], ['core.eol=crlf'], ['core.eol=lf'], ['core.autocrlf=true', 'core.eol=lf']):
        open(d + '/.git/config', 'w').write('[core]\n' + ''.join(c.split('.')[1] + '\n' for c in cfg)); got = []
        for prog in ('git', BIN):
            for n in names: os.path.exists(f'{d}/{n}') and os.unlink(f'{d}/{n}')
            r = sh([prog, 'checkout', '-f', '--', '.'], d); got.append([r[0]] + [open(f'{d}/{n}', 'rb').read() if os.path.exists(f'{d}/{n}') else None for n in names])
        for n, x, y in zip(['exit'] + names, *got): ok(f'line_ends_out {cfg} {n} {kinds[int(n[1:].split("/")[0])] if n != "exit" else ""}', x == y, (x, y))


@case
def encodings():
    p = Pair('encodings')
    names = ['UTF-16', 'utf16', 'UTF-16LE', 'UTF-16BE', 'UTF-16LE-BOM', 'UTF-16BE-BOM', 'UTF-32', 'UTF-32LE', 'UTF-32BE', 'ISO-8859-1', 'latin1', 'utf-8', 'UTF8']
    p.put('.gitattributes', ''.join(f'*.{i} working-tree-encoding={n}\n' for i, n in enumerate(names)) + '*.set working-tree-encoding\n*.un -working-tree-encoding\n*.empty working-tree-encoding=\n*.crlf working-tree-encoding=UTF-16 text eol=crlf\n')
    p('add', '.gitattributes')
    text = 'añ\r\n😀 x\n'
    forms = {'le': text.encode('utf-16-le'), 'be': text.encode('utf-16-be'), 'bomle': b'\xff\xfe' + text.encode('utf-16-le'), 'bombe': b'\xfe\xff' + text.encode('utf-16-be'), 'le32': text.encode('utf-32-le'), 'bom32': b'\xff\xfe\0\0' + text.encode('utf-32-le'), 'be32': b'\0\0\xfe\xff' + text.encode('utf-32-be'),
             'lat': 'añ\n'.encode('latin1'), 'u8': text.encode(), 'odd': b'\xff\xfea', 'half': b'\xff\xfe\x00\xd8', 'low': b'\xff\xfe\x00\xdca\0', 'empty': b''}
    for i in list(range(len(names))) + ['set', 'un', 'empty', 'crlf']:
        for k, d in forms.items():
            p.put(f'{k}.{i}', d)
            p('add', f'{k}.{i}', err=False); p.ask('hash-object', f'{k}.{i}', err=False)
    p.git('commit', '-qm', 'x')
    p.ask('status', '--porcelain', err=False)
    p.no('add', 'odd') if False else None
    p.put('.gitattributes', '*.sj working-tree-encoding=SHIFT-JIS\n'); p.put('a.sj', b'\x82\xa0'); p.no('add', 'a.sj')


@case
def filters():
    log = f'{H.WORK}/filter.log'
    one = lambda how: f'python3 -I {FILTER} once {how} {log} %f'
    long = lambda how: f'python3 -I {FILTER} long {how} {log}'
    sets = {'clean': {'clean': one('clean'), 'smudge': one('smudge')}, 'process': {'process': long('clean,smudge')}, 'both': {'process': long('smudge'), 'clean': one('clean')}, 'broken': {'clean': 'false'}, 'gone': {'process': 'no-such-program'}, 'only': {'smudge': one('smudge')},
            'early': {'process': long('die')}, 'cat': {'clean': 'cat', 'smudge': 'cat'}, 'empty': {'clean': '', 'process': ''}}
    for need in ('false', 'true'):
        for name, cmds in sets.items():
            cfg = [f'filter.f.{k}={v}' for k, v in cmds.items()] + [f'filter.f.required={need}']
            p = Pair(f'filters-{name}-{need}', config=cfg)
            p.put('.gitattributes', '*.f filter=f\n*.t filter=f text\n*.i filter=f ident\n*.o filter=other\n')
            def run(*a, **k):
                logs = []
                def between(): logs.append(open(log).read() if os.path.exists(log) else ''); open(log, 'w').close()
                open(log, 'w').close()
                told = k.pop('err', True) and name in ('clean', 'process', 'cat', 'empty', 'broken', 'only')
                p(*a, setup=between, err=told, **k)
                ok(f'{p.name} {a} filter calls', logs[0] == open(log).read(), (logs[0], open(log).read()))
            for n, d in {'a.f': b'hello', 'b.f': b'x' * 200000, 'c.t': CRLF, 'd.i': b'$Id: x $', 'e.o': b'plain', 'error.f': b'1', 'abort.f': b'2', 'g.f': b'after', 'sp ace\'q!.f': b'odd name', 'empty.f': b''}.items(): p.put(n, d)
            run('add', 'a.f'); run('add', '.gitattributes', 'c.t', 'd.i', 'e.o'); run('add', '.'); run('hash-object', 'a.f', 'g.f'); run('hash-object', '-w', 'c.t', 'nofile')
            p.git('add', '.', check=False); p.git('commit', '-qm', 'x', check=False)
            p.put('a.f', b'hello'); p.put('g.f', b'other'); p.put('c.t', LF)
            for a in (['status', '--porcelain'], ['ls-files', '-m']): p.ask(*a, err=False)
            run('update-index', '--refresh', err=False); p.put('g.f', b'another'); run('commit', '-am', 'y', err=False, out=False); run('rm', '-q', 'a.f', err=False)


@case
def without_case():
    for seed in range(rounds(6, 60)):
        r = random.Random(3000 + seed)
        p = Pair(f'case{seed}', config=['core.ignorecase=true'])
        low = ['a', 'b/c', 'b/d/e', 'f.txt', 'Dir/x', 'Dir/Y/z']
        for n in low: p.put(n, n)
        p.git('add', '.'); p.git('commit', '-qm', 'x')
        for n in r.sample(low, 3): p.rm(n)
        for _ in range(4):
            n = r.choice(low + ['new', 'b/new', 'dir/new', 'dir/y/new'])
            n = ''.join(c.upper() if r.random() < 0.5 else c.lower() for c in n)
            if not os.path.exists(p.path(n)): p.put(n, n + str(r.random()))
        p.ask('status', '--porcelain', '-uall', '--no-renames'); p.ask('ls-files', '-o'); p.ask('ls-files', '-o', '--directory'); p.ask('ls-files', '-t', '-m', '-d')
        p('add', '-A') if seed % 2 else p('add', '.')
        p.ask('status', '--porcelain', '--no-renames')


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
    print(f'{n} groups, {H.passed + len(H.failed)} checks, {H.passed} passed, {len(H.failed)} failed')
    sys.exit(bool(H.failed))


if __name__ == '__main__': main()
