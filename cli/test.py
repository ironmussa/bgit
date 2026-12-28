#!/usr/bin/env python3
"""Runs the same commands with git and with bgit on two git directories of one worktree (the harness of write/test.py), and compares
output, exit code, refs, reflogs, HEAD, configuration, index bytes and objects. Run: python3 -I cli/test.py [--quick] [--no-build] [NAME...]"""
import importlib.util, os, shutil, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('harness', ROOT + '/write/test.py')
H = importlib.util.module_from_spec(spec)
spec.loader.exec_module(H)
H.WORK = f'{ROOT}/work/cli/t'
BIN = os.environ.get('BGIT', f'{ROOT}/bin/bgit')
ok, git, sh = H.ok, H.git, H.sh
CASES = []


def case(f):
    CASES.append(f)
    return f


def files(d):
    out = {}
    for a, _, fs in os.walk(d):
        for x in fs:
            p = os.path.join(a, x)
            out[os.path.relpath(p, d)] = open(p, 'rb').read()
    return out


class Twin(H.Pair):
    def __init__(self, name, config=()):
        super().__init__(name, config=config)
        self.args = []

    def more(self, side):
        self.use(side)
        d = f'{self.dir}/.git'
        packed = open(d + '/packed-refs', 'rb').read() if os.path.exists(d + '/packed-refs') else None
        if packed and packed.count(b'\n') == 1: packed = None  # `git tag -d` leaves a file with the first line only
        return {'refs': files(d + '/refs'), 'logs': files(d + '/logs'), 'packed-refs': packed, 'config': open(d + '/config', 'rb').read(), 'HEAD': open(d + '/HEAD', 'rb').read()}

    def __call__(self, *a, inp=None, env=None, cwd='.', code=None, out=True, edit=None, setup=None, state=True):
        """The command on both sides. `edit` changes the expected output of git where the difference is known."""
        self.n += 1
        name = f'{self.name}#{self.n} {" ".join(map(str, a))[:80]}'
        d = os.path.join(self.dir, cwd)
        self.use('g'); r1 = sh(['git', *a], d, inp, env)
        if setup: setup()
        self.use('b'); r2 = sh([BIN, *a], d, inp, env)
        self.last = r1, r2
        ok(name + ' code', r1[0] == r2[0] and (code is None or r1[0] == code), (r1, r2))
        if out:
            ok(name + ' output', (edit(r1[1]) if edit else r1[1]) == r2[1], (r1[1][:700], r2[1][:700], r2[2]))
        if r2[0] >= 128 or r1[0] >= 128: ok(name + ' message', bool(r2[2]), r2)
        if state:
            self.same(name)
            x, y = self.more('g'), self.more('b')
            for k in x: ok(f'{name} {k}', x[k] == y[k], (x[k], y[k]))
        return r1, r2

    def no(self, *a, code=(128, 129), text=b'unsupported', cwd='.', env=None):
        """Only bgit: must refuse, in words, and change nothing."""
        self.n += 1
        self.use('b')
        before = self.state('b'), self.more('b')
        r = sh([BIN, *a], os.path.join(self.dir, cwd), env=env)
        ok(f'{self.name}#{self.n} refuses {" ".join(map(str, a))[:80]}', r[0] in code and text in r[2] and not r[1] and (self.state('b'), self.more('b')) == before, r)


def filled(name, config=()):
    p = Twin(name, config)
    p.put('a.txt', 'one\ntwo\nthree\n'); p.put('d/b.txt', 'b\n' * 30); p.put('d/e/c c', 'c\n'); p.put('run.sh', '#!/bin/sh\n', mode=0o755)
    p.git('add', '.'); p.git('commit', '-qm', 'first\n\nbody of it')
    return p


@case
def porcelain():
    p = Twin('porcelain')
    p('status', '--porcelain')
    p('log', code=128)
    p.put('a.txt', 'one\ntwo\n'); p.put('d/b', 'b\n'); p.put('d/x/y', 'y\n'); p.put('.gitignore', '*.o\n'); p.put('i.o', 'o')
    p('add', code=0)
    p('add', 'a.txt', 'd/b')
    p('status', '--porcelain'); p('status', '-s'); p('status', '--short', '-uall'); p('status', '--porcelain', '-z', '-uno')
    p('add', 'i.o', code=1); p('add', 'i.o', 'd/x', code=1); p('add', '-f', 'i.o'); p('add', 'none', code=128)
    p('commit', '-m', 'the first', '-m', 'second paragraph')
    p('commit', '-m', 'again', code=1, out=False)
    p('commit', '--allow-empty', '-m', 'empty one')
    p('commit', '--allow-empty', '-m', '', code=1)
    p('commit', '--allow-empty', '-q', '--allow-empty-message', '-m', '')
    p.put('a.txt', 'one\n2\n3\n'); p.rm('d/x/y'); p.put('d/new file', 'n')
    p('status', '--porcelain'); p('status', '-s', cwd='d'); p('status', '--porcelain', cwd='d')
    p('add', 'new file', '../a.txt', cwd='d')
    p('add', '../..', cwd='d', code=128)
    p('commit', '-am', 'all of it', cwd='d')
    p('commit', '-qm', 'msg', '--allow-empty', '--author=Some One <so@x>', '--date=@1200000000 +0100')
    p('commit', '-m', 'msg', '--allow-empty', '--author=Some One <so@x>', '--date=1200000000 -0330')
    p('commit', '--allow-empty', '-F', '-', '--cleanup=strip', inp=b'\n# no\n\nyes\n\n\n\nmore  \n')
    p('commit', '--allow-empty', '-F', '-', inp=b'\n# kept\nyes', env={'GIT_REFLOG_ACTION': 'my tool'})
    os.chmod(p.path('a.txt'), 0o755)
    p('add', '-u'); p('commit', '-m', 'mode')
    os.rename(p.path('d/b'), p.path('d/moved')); p.put('gone/x/deep', 'z' * 100 + '\n')
    p('add', '-A'); p('commit', '-m', 'move')
    os.makedirs(p.path('q/x')); os.rename(p.path('gone/x/deep'), p.path('q/x/deep'))
    p('add', '-A'); p('commit', '-m', 'move folder')
    p('add', '.', cwd='q')
    p('log'); p('log', '--oneline'); p('reflog'); p('reflog', 'main', '-n', '2'); p('reflog', 'show', 'HEAD')
    p('log', '-3', '--format=fuller'); p('log', '--pretty=full', '-n', '2', '--skip=1'); p('log', '--format=short', '--reverse'); p('log', '--pretty=oneline', '--abbrev-commit')
    p('log', '--format=%H %h %T %t %P %p%n%an|%ae|%at|%ad|%ai|%aI|%cn|%ce|%ct|%cd|%cs%x09%s%n%b--%B%%'); p('log', '--format=format:%s', 'HEAD~3..')
    p('checkout', '-q', '--detach') if False else p.git('checkout', '-q', '--detach')
    p('commit', '--allow-empty', '-m', 'detached')
    p('log', '-1', 'nothing', code=128)


@case
def removing():
    p = filled('removing')
    keep = p.dir + '.keep'
    def back():
        for n in os.listdir(p.dir):
            if n not in ('.git', '.g', '.b'): p.rm(n)
        subprocess.run(['cp', '-a', keep + '/.', p.dir], check=True)
    def rm(*a, **k):
        shutil.rmtree(keep, ignore_errors=True); os.makedirs(keep)
        for n in os.listdir(p.dir):
            if n not in ('.git', '.g', '.b'): subprocess.run(['cp', '-a', f'{p.dir}/{n}', keep], check=True)
        back()
        seen = []
        def between(): seen.append(H.listing(p.dir)); back()
        p('rm', *a, setup=between, **k)
        ok(f'{p.name}#{p.n} files', H.listing(p.dir) == seen[0], (H.listing(p.dir), seen))
    rm('c c', cwd='d/e'); rm('d', code=128); rm('--cached', 'run.sh'); rm('nope', code=128); rm('--ignore-unmatch', 'nope', code=0)
    p.put('a.txt', 'changed'); rm('a.txt', code=1); rm('-f', '-q', 'a.txt'); rm('-r', 'd'); rm(code=128)
    p('commit', '-m', 'gone')


@case
def merging():
    for mode in ('--no-ff', '--ff'):
        p = Twin('merging' + mode)
        p.use('g'); d = p.dir
        g = lambda *a: git(d, *a)
        p.put('f', 'base\n'); g('add', '.'); g('commit', '-qm', 'base'); g('checkout', '-qb', 'side'); p.put('f', 'side\n'); g('commit', '-qam', 'side work')
        g('checkout', '-q', 'main'); p.put('f', 'main\n'); g('commit', '-qam', 'main work'); sh(['git', 'merge', mode, 'side'], d)
        p.use('b'); p.use(None); shutil.rmtree(d + '/.b'); shutil.copytree(d + '/.g', d + '/.b', symlinks=True)
        p('status', '--porcelain')
        p('commit', '-m', 'x', code=128); p('write-tree', code=128); p('update-index', '--refresh', code=1)
        p.put('f', 'both\n'); p('add', 'f')
        p('commit', '--no-edit')
        p('log', '--merges'); p('log', '--no-merges', '-1'); p('merge-base', 'main', 'side'); p('log', '--first-parent', '--oneline')
        # A cherry-pick that stopped.
        p.git('checkout', '-q', 'main'); p.git('branch', '-f', 'pick', 'side~0')
        p.use('g'); g('checkout', '-q', 'pick'); p.put('f', 'other\n')
        g('commit', '-qam', 'other', '--author=Pi Cked <p@x>', '--date=@1000000000 +0200'); g('checkout', '-q', 'main'); sh(['git', 'cherry-pick', 'pick'], d)
        p.use('b'); p.use(None); shutil.rmtree(d + '/.b'); shutil.copytree(d + '/.g', d + '/.b', symlinks=True)
        p.put('f', 'picked\n'); p('add', 'f'); p('commit', '--no-edit')


@case
def tags():
    p = filled('tags')
    p('tag'); p('tag', 'light'); p('tag', '-m', 'note', 'v1'); p('tag', '-a', '-m', 'one', '-m', '# two', 'v1.1', 'HEAD^{tree}'); p('tag', '-F', '-', 'v2', 'v1', inp=b'from stdin\n\n\n')
    p('tag', 'v1', code=128); p('tag', '-f', 'v1', 'HEAD^{tree}'); p('tag', '-f', 'v1', 'HEAD^{tree}'); p('tag', 'a..b', code=128); p('tag', 'x', 'nothing', code=128)
    p('tag', '-l'); p('tag', '-l', 'v*'); p('tag', '-d', 'light', 'nope', code=1); p('tag', '--cleanup=verbatim', '-m', '# x ', 'v3')
    p('tag', '--create-reflog', 'logged'); p('describe'); p.git('tag', '-d', 'v2'); p('describe', '--long', '--abbrev=10', 'v3'); p('describe', '--tags', '--match-x', code=129, out=False)
    p('show-ref'); p('show-ref', '-d'); p('show-ref', '--tags', '-s'); p('show-ref', '--head', 'v1'); p('show-ref', '--verify', 'refs/tags/v1'); p('show-ref', '--verify', '-q', 'refs/tags/v9', code=1)
    p('show-ref', '--verify', 'v1', code=128); p('show-ref', 'zz', code=1); p('show-ref', '--heads', '--hash')
    p('for-each-ref'); p('for-each-ref', '--format=%(refname:short) %(objectname:short)%09%(objecttype) %(*objectname) %(*objecttype)%%', 'refs/tags'); p('for-each-ref', '--sort=-refname', '--count=2', '--format=%(refname)')
    p('for-each-ref', 'refs/tags/v*', 'refs/heads/main'); p('pack-refs', '--all'); p('show-ref'); p('tag', '-d', 'v3'); p('for-each-ref', 'refs/heads/')


@case
def refs():
    p = filled('refs')
    one = p.git('rev-parse', 'HEAD').decode().strip()
    p('commit', '--allow-empty', '-qm', 'two')
    z = '0' * 40
    p('update-ref', 'refs/heads/x', 'HEAD'); p('update-ref', '-m', 'why  not\nthis', 'refs/heads/x', one, 'HEAD'); p('update-ref', 'refs/heads/x', 'HEAD', 'HEAD', code=128)
    p('update-ref', 'refs/heads/x/y', 'HEAD', code=128); p('update-ref', 'refs/heads/new', one, z); p('update-ref', 'refs/heads/new', one, z, code=128); p('update-ref', 'refs/heads/bad..name', one, code=128)
    p('update-ref', '-d', 'refs/heads/new', one); p('update-ref', '-d', 'refs/heads/none'); p('update-ref', 'refs/x/y', 'nothing', code=128); p('update-ref', '-m', '', 'refs/heads/x', one, code=128)
    p('update-ref', '--stdin', inp=f'create refs/heads/s1 {one}\nupdate refs/heads/x HEAD {one}\nverify refs/heads/none\n'.encode())
    p('update-ref', '--stdin', '-z', inp=f'create refs/heads/s2\0{one}\0delete refs/heads/s1\0{one}\0'.encode()); p('update-ref', '--stdin', inp=f'create refs/heads/s3 {one}\ncreate refs/heads/s2 {one}\n'.encode(), code=128)
    p('update-ref', '--no-deref', 'HEAD', one); p('symbolic-ref', 'HEAD', code=128); p('symbolic-ref', '-q', 'HEAD', code=1)
    p('symbolic-ref', '-m', 'back again', 'HEAD', 'refs/heads/main'); p('symbolic-ref', 'HEAD'); p('symbolic-ref', '--short', 'HEAD'); p('symbolic-ref', 'refs/heads/sym', 'refs/heads/x')
    p('for-each-ref', '--format=%(refname) %(symref)'); p('symbolic-ref', '-d', 'refs/heads/sym'); p('symbolic-ref', '-d', 'refs/heads/x', code=128); p('symbolic-ref', 'HEAD', 'main', code=128)
    p('reflog'); p('reflog', 'x'); p('reflog', 'nothing', code=128); p('reflog', 'exists', 'refs/heads/x'); p('reflog', 'exists', 'refs/heads/q', code=1)
    p('pack-refs', '--all', '--no-prune'); p('pack-refs', '--all'); p('update-ref', '-d', 'refs/heads/x')
    for a in (['a'], ['a/b'], ['a/b..c'], ['--allow-onelevel', 'a'], ['--normalize', '//a///b'], ['--refspec-pattern', 'a/*'], ['a/b.lock'], ['--branch', 'topic'], ['--branch', '-x']): p('check-ref-format', *a)
    for a in (['HEAD'], ['HEAD~1', 'main'], ['HEAD~1..main'], ['--verify', 'HEAD'], ['--verify', 'zz'], ['--verify', '-q', 'zz'], ['--short', 'HEAD'], ['--short=10', 'HEAD'], ['--git-dir'], ['--show-toplevel'], ['--show-prefix'],
              ['--abbrev-ref', 'HEAD'], ['--is-inside-work-tree', '--is-bare-repository'], ['zz'], ['a.txt'], ['HEAD', 'a.txt'], ['--verify', 'HEAD', 'main'], ['--absolute-git-dir']):
        p('rev-parse', *a); p('rev-parse', *a, cwd='d')
    p('rev-list', 'HEAD'); p('rev-list', '--count', 'HEAD', '^HEAD~1'); p('rev-list', '--objects', 'HEAD'); p('rev-list', '--parents', '--all', '--topo-order'); p('rev-list', '--reverse', 'HEAD'); p('rev-list', '-1', 'HEAD'); p('rev-list', code=129, out=False)
    p('merge-base', '--is-ancestor', one, 'HEAD', code=0); p('merge-base', '--is-ancestor', 'HEAD', one, code=1); p('merge-base', '-a', 'HEAD', one); p('merge-base', 'HEAD', 'q', code=128); p('describe', code=128); p('describe', '--always')


@case
def configuration():
    p = Twin('configuration')
    p('config', 'user.name', 'Some "One"'); p('config', 'user.name'); p('config', '--get', 'nothing.here', code=1); p('config', 'nodots', code=1); p('config', 'nodots', 'x', code=2)
    p('config', '--add', 'a.list', 'one'); p('config', '--add', 'a.list', 'two'); p('config', 'a.list'); p('config', '--get-all', 'a.list'); p('config', 'a.list', 'three', code=5)
    p('config', '--unset', 'a.list', code=5); p('config', '--unset', 'a.missing', code=5); p('config', '--fixed-value', '--unset', 'a.list', 'one'); p('config', '--replace-all', 'a.list', 'x'); p('config', '--unset-all', 'a.list')
    p('config', 'a.bool', 'yes'); p('config', '--bool', 'a.bool'); p('config', '--type=bool', '--get', 'a.bool'); p('config', 'a.size', '2k'); p('config', '--int', 'a.size'); p('config', '--int', 'a.bool', code=128); p('config', '--path', 'a.bool')
    p('config', '-l'); p('config', '--list', '-z', '--show-origin', '--show-scope'); p('config', '--list', '--name-only', '--local'); p('config', '--show-origin', 'a.bool'); p('-c', 'x.y=1', '-c', "q.it's!=a b", '-c', 'k.novalue', 'config', '--list', '--show-scope')
    p('-c', 'x.y=1', '-c', 'x.y=2', 'config', '--get-all', 'x.y'); p('config', '--rename-section', 'a', 'b.sub'); p('config', '--rename-section', 'zz', 'b', code=128); p('config', '--remove-section', 'b.sub'); p('config', '-f', 'other', 'x.y', 'z'); p('config', '-f', 'other', '-l')
    p('config', '-f', 'missing', '-l', code=128); p('config', '--unknown', code=129, out=False); p('config', code=129, out=False)


@case
def plumbing():
    p = filled('plumbing')
    p('hash-object', 'a.txt', 'd/b.txt'); p('hash-object', '-w', '--stdin', inp=b'new'); p('hash-object', '-t', 'tree', '--stdin', inp=b''); p('hash-object', 'nothing', code=128); p('hash-object', '-t', 'bad', 'a.txt', code=128)
    t = p('write-tree')[0][1].decode().strip()
    p('mktree', inp=git(p.dir, 'ls-tree', 'HEAD')); p('mktree', '-z', inp=b'', code=0); c = p('commit-tree', '-m', 'x', '-p', 'HEAD', 'HEAD^{tree}')[0][1].decode().strip(); p('commit-tree', t, inp=b'raw'); p('commit-tree', 'zz', '-m', 'x', code=128)
    p('commit-tree', 'HEAD', '-F', 'a.txt', '-m', 'and')
    p('mktag', inp=f'object {c}\ntype commit\ntag x\ntagger A <a> 1 +0000\n\nm\n'.encode()); p('mktag', inp=b'junk', code=128)
    p('read-tree', '--empty'); p('read-tree', 'HEAD'); p('update-index', '-q', '--refresh'); p('update-index', '--refresh'); p('read-tree', 'zz', code=128)
    p.put('a.txt', 'different\n'); p('update-index', '--refresh', code=1); p('update-index', 'a.txt'); p.put('n', 'n'); p('update-index', 'n', code=128); p('update-index', '--add', 'n'); p('update-index', '--add', 'b.txt', cwd='d')
    p('update-index', '--add', '--cacheinfo', '100644', git(p.dir, 'hash-object', 'n').decode().strip(), 'old/form'); p('update-index', '--stdin', '--remove', inp=b'a.txt\n', code=129); p('update-index', '--remove', '--stdin', inp=b'a.txt\nn\n'); p('update-index', '--force-remove', 'old/form')
    p('diff-tree', 'HEAD', c)


@case
def differences():
    p = filled('differences')
    p.put('a.txt', 'one\n2\nthree\nfour\n'); os.rename(p.path('d/b.txt'), p.path('d/bb.txt')); p.put('bin', b'\0' * 50); p.put('d/\u00fc "x"', 'q\n'); p.rm('run.sh')
    p('add', '-A'); p('commit', '-m', 'second')
    for a in ([], ['--raw'], ['--name-status'], ['--name-only'], ['--stat'], ['--numstat'], ['--shortstat'], ['--no-renames', '--stat'], ['-U1'], ['-z', '--name-only'], ['--exit-code', '--raw'], ['--quiet'], ['-M90%', '--name-status'], ['--full-index'], ['--patience']):
        p('diff', *a, 'HEAD~1', 'HEAD', state=False)
    p('diff', 'HEAD~1..HEAD', '--stat', state=False); p('diff', 'HEAD', 'zz', code=128, state=False)
    for a in ([], ['-r'], ['-t'], ['-p'], ['-r', '-M', '--name-status'], ['-r', '--abbrev=8']): p('diff-tree', *a, 'HEAD~1', 'HEAD', state=False)


@case
def packs():
    p = filled('packs')
    for i in range(30): p.put('grow', 'line\n' * i * 40); p.git('add', '.'); p.git('commit', '-qm', str(i))
    p.git('repack', '-adq')
    d = H.WORK + '/packs.files'
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    p.use('g'); s = f'{p.dir}/.git/objects/pack'
    pack = [x for x in os.listdir(s) if x.endswith('.pack')][0]
    out = {}
    for who, prog in (('g', 'git'), ('b', BIN)):
        os.makedirs(f'{d}/{who}'); shutil.copy(f'{s}/{pack}', f'{d}/{who}/{pack}')
        r = [sh([prog, 'index-pack', pack], f'{d}/{who}'), sh([prog, 'index-pack', '--no-rev-index', '-o', 'other.idx', pack], f'{d}/{who}'), sh([prog, 'verify-pack', pack], f'{d}/{who}'), sh([prog, 'verify-pack', 'other'], f'{d}/{who}')]
        out[who] = [x[:2] for x in r], files(f'{d}/{who}')
        f = f'{d}/{who}/{pack}'
        b = bytearray(open(f, 'rb').read()); b[len(b) // 2] ^= 255; os.chmod(f, 0o644); open(f, 'wb').write(b)
        out[who] += ([sh([prog, 'verify-pack', pack], f'{d}/{who}')[0], sh([prog, 'index-pack', '-o', 'x.idx', pack], f'{d}/{who}')[0]],)
    ok('packs', out['g'] == out['b'], [(out[w][0], sorted(out[w][1]), out[w][2]) for w in 'gb'])
    p('log', '--oneline', state=False); p('status', '--porcelain')


@case
def refusing():
    """What git would do and bgit can't must be said, and change nothing."""
    p = filled('refusing')
    p.put('x', 'x'); p.git('add', 'x')
    set_ = lambda *kv: [y for x in kv for y in ('-c', x)]
    c = ('commit', '-m', 'm')
    p.no(*set_('core.sharedRepository=group'), *c)
    p.no(*set_('core.sharedRepository=group'), 'add', 'x'); p.no(*c, '-p'); p.no(*c, '--trailer', 'a: b')
    p.no('add', ':(attr:text)', text=b'magic not supported'); p.no('add', '-p'); p.no('log', '-L1,2:a.txt', text=b'unknown switch'); p.no('log', '--boundary', text=b'unknown option'); p.no('pack-refs');
    p.no('diff', '-R', text=b''); p.no('for-each-ref', '--format=%(subject)'); p.no('for-each-ref', '--sort=-committerdate'); p.no('config', '--get', 'a.b', 'regex.*'); p.no('--git-dir=x', 'log', text=b'not a git repository'); p.no('add', 'x', env={'GIT_INDEX_FILE': 'i'})
    p.no('commit', '--allow-empty', '-m', 'x', '--date=nonsense', text=b'invalid date format')
    p.no('commit', '--allow-empty', '-m', 'x', env={'GIT_COMMITTER_NAME': '', 'GIT_COMMITTER_EMAIL': ''}, text=b'identity')
    p.no('frobnicate', code=(1,), text=b'not a git command')
    p.use('b'); f = f'{p.dir}/.git/hooks/pre-commit'; open(f, 'w').write('#!/bin/sh\nexit 1\n'); os.chmod(f, 0o755)
    ok('refusing: --no-verify', sh([BIN, *c, '-n', '-q', '--allow-empty'], p.dir)[0] == 0)
    os.unlink(f)
    ok('refusing: --no-gpg-sign', sh([BIN, *set_('commit.gpgSign=true'), *c, '--no-gpg-sign', '--allow-empty', '-q'], p.dir)[0] == 0)
    r = sh([BIN, 'status', '--porcelain'], '/')
    ok('refusing: no repository', r[0] == 128 and b'not a git repository' in r[2], r)


@case
def folders():
    """-C, repositories without a worktree, linked worktrees, a folder below the top."""
    p = filled('folders')
    p('-C', 'd', 'status', '-s'); p('-C', 'd', '-C', 'e', 'rev-parse', '--show-prefix'); p.put('d/n', 'n'); p('-C', 'd', 'add', 'n'); p('-C', 'd', 'rm', '--cached', 'n'); p('-C', 'nowhere', 'log', code=128)
    p(*['add', f'{p.dir}/d/n']); p('add', '/etc/passwd', code=128); p('-C', p.dir, 'commit', '-m', 'abs')
    p.use('g'); bare = H.WORK + '/bare'
    shutil.rmtree(bare, ignore_errors=True); git(H.WORK, 'clone', '-q', '--bare', p.dir, bare)
    for a in (['log'], ['rev-parse', '--git-dir', '--is-bare-repository'], ['show-ref'], ['add', 'x'], ['status', '--porcelain'], ['write-tree'], ['config', 'core.bare']):
        x, y = sh(['git', *a], bare), sh([BIN, *a], bare)
        ok(f'bare {a}', x[:2] == y[:2], (x, y))
    wt = H.WORK + '/linked'
    shutil.rmtree(wt, ignore_errors=True); p.use('b'); git(p.dir, 'worktree', 'add', '-q', '-b', 'other', wt)
    open(wt + '/z', 'w').write('z')
    r = [sh([BIN, 'add', 'z'], wt), sh([BIN, 'commit', '-m', 'linked'], wt)]
    ok('linked', all(x[0] == 0 for x in r) and git(wt, 'log', '-1', '--format=%s', 'other') == b'linked\n' and git(wt, 'status', '--porcelain') == b'', r)
    for a in (['rev-parse', '--git-dir', '--show-toplevel'], ['reflog'], ['symbolic-ref', 'HEAD']):
        x, y = sh(['git', *a], wt), sh([BIN, *a], wt)
        ok(f'linked {a}', x[:2] == y[:2], (x, y))


@case
def identity():
    p = Twin('identity', config=['user.name=Con Fig', 'user.email=c@f'])
    p.put('a', 'a')
    e = {'GIT_AUTHOR_NAME': '', 'GIT_AUTHOR_EMAIL': '', 'GIT_COMMITTER_NAME': '', 'GIT_COMMITTER_EMAIL': ''}
    e2 = {k: v for k, v in e.items()}
    p('add', 'a')
    for k in ('GIT_AUTHOR_NAME', 'GIT_AUTHOR_EMAIL', 'GIT_COMMITTER_NAME', 'GIT_COMMITTER_EMAIL'): H.ENV.pop(k)
    try:
        p('commit', '-m', 'from the configuration'); p('-c', 'author.name=Au', '-c', 'user.email=o@x', 'commit', '--allow-empty', '-m', 'mixed'); p('tag', '-m', 'x', 't')
        for d in ('2005-04-07 12:13:14', 'Thu, 07 Apr 2005 22:13:13 +0200', '7 Apr 2005 3pm', '2005-04-07T22:13:13Z', '@5 +0100', '1112911993'): p('commit', '--allow-empty', '-m', 'dated', env={'GIT_AUTHOR_DATE': d, 'GIT_COMMITTER_DATE': d}); p('commit', '--allow-empty', '-m', 'dated', f'--date={d}')
        for d in ('April 7 2005', '2005-04-07 noon', '3 May 2004 5pm'): p('commit', '--allow-empty', '-m', 'dated', f'--date={d}', env={'GIT_COMMITTER_DATE': '@7 +0000'})
        # Without fixed dates only the zone and the form can be compared.
        r = sh([BIN, 'commit', '--allow-empty', '-qm', 'now'], p.dir, env={'GIT_AUTHOR_DATE': '', 'GIT_COMMITTER_DATE': '', 'TZ': 'Asia/Kolkata'})
        l = git(p.dir, 'log', '-1', '--format=%ad %at %ct').split()
        ok('identity: now', r[0] == 0 and l[-3] == b'+0530' and abs(int(l[-2]) - time.time()) < 60 and l[-1] == l[-2], (r, l))
    finally:
        H.ENV.update({'GIT_AUTHOR_NAME': 'A U Thor', 'GIT_AUTHOR_EMAIL': 'author@example.com', 'GIT_COMMITTER_NAME': 'C O Mitter', 'GIT_COMMITTER_EMAIL': 'committer@example.com'})


@case
def network():
    """clone, fetch and ls-remote over a local path."""
    p = filled('network')
    p('tag', '-m', 'x', 'v1'); p.git('checkout', '-qb', 'side'); p('commit', '--allow-empty', '-m', 'side'); p.git('checkout', '-q', 'main')
    p.use('g'); p.use(None)
    src = H.WORK + '/network.src'
    shutil.rmtree(src, ignore_errors=True); shutil.copytree(p.dir + '/.g', src); git(src, 'config', 'core.bare', 'true')
    for a in ([src], ['--heads', src], ['--tags', src], ['--refs', src], ['--symref', src], ['--exit-code', '--tags', src], [src + '/no']):
        x, y = sh(['git', 'ls-remote', *a], H.WORK), sh([BIN, 'ls-remote', *a], H.WORK)
        ok(f'ls-remote {a}', x[:2] == y[:2], (x, y))
    d = H.WORK + '/network.out'
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d + '/g'); os.makedirs(d + '/b')
    def both(*a, cwd='.', code=0):
        r = [sh([prog, *a], f'{d}/{w}/{cwd}') for w, prog in (('g', 'git'), ('b', BIN))]
        ok(f'network {a} code', r[0][0] == r[1][0] == code and r[0][1] == r[1][1], r)
    def compare(n, bare=False):
        s = []
        for w in 'gb':
            q = f'{d}/{w}/{n}'
            g = q if bare else q + '/.git'
            logs = {k: v for k, v in files(g + '/logs').items()}
            s.append((git(q, 'for-each-ref', '--format=%(refname) %(objectname) %(symref)'), git(q, 'cat-file', '--batch-all-objects', '--batch-check'), open(g + '/HEAD').read(), logs, git(q, 'config', '--list', '--local'),
                      None if bare else (H.listing(q), git(q, 'status', '--porcelain'), git(q, 'ls-files', '--stage'))))
            sh(['git', 'fsck', '--strict'], q)
        ok(f'network state of {n}', s[0] == s[1], [(x, y) for x, y in zip(*s) if x != y])
    both('clone', src); compare('network.src')
    both('clone', '-q', '-b', 'side', '-o', 'up', src, 'two'); compare('two')
    both('clone', '-q', '--bare', src, 'three'); compare('three', bare=True)
    both('clone', '-q', src + '/no', 'four', code=128); both('clone', src, 'two', code=128)
    p.use('g'); one = git(p.dir, 'commit-tree', '-p', 'HEAD', '-m', 'more', 'HEAD^{tree}').decode().strip(); git(p.dir, 'update-ref', 'refs/heads/main', one); git(p.dir, 'branch', 'fresh'); git(p.dir, 'branch', '-D', 'side')
    p.use(None); shutil.rmtree(src); shutil.copytree(p.dir + '/.g', src); git(src, 'config', 'core.bare', 'true')
    both('fetch', cwd='network.src'); compare('network.src'); both('fetch', '--prune', 'up', cwd='two'); compare('two'); both('fetch', 'origin', 'main:refs/heads/copy', cwd='network.src'); compare('network.src')
    both('-C', 'network.src', 'fetch', '-q', 'nowhere', code=128)
    for a in (['-c', 'transfer.fsckObjects=true', 'fetch'], ['ls-remote', 'https://example.invalid/x']):
        r = sh([BIN, *a], f'{d}/b/network.src'); ok(f'network refuses {a}', r[0] in (128, 129) and (b'unsupported' in r[2] or b'unknown option' in r[2]), r)


@case
def big_repository():
    if H.QUICK: return
    b = H.BIG
    for a in (['log', '--no-mailmap', '-3000'], ['log', '--format=%H%n%an %ae %ad%n%s%n%b', '-5000'], ['rev-list', '--count', 'v2.40.0..HEAD'], ['describe', 'HEAD~10'], ['merge-base', 'v2.30.1', 'v2.40.0'], ['show-ref'], ['for-each-ref'],
              ['diff', '--stat', 'v2.42.0', 'v2.43.0'], ['log', '--oneline', '--no-merges', '-n', '200']):
        x, y = sh(['git', *a], b), sh([BIN, *a], b)
        why = next(((m, n) for m, n in zip(x[1].split(b'\n'), y[1].split(b'\n')) if m != n), (len(x[1]), len(y[1])))
        ok(f'git.git {a}', x[:2] == y[:2], (why, y[2]))


def main():
    if '--no-build' not in H.FLAGS:
        r = subprocess.run(['blood', 'build', 'bgit.cli.main', '--opt', '3', '--lto', 'thin', '-o', BIN], cwd=ROOT, capture_output=True)
        if r.returncode: sys.exit(r.stdout.decode() + r.stderr.decode())
    os.umask(0o022)
    os.makedirs(H.WORK, exist_ok=True)
    n = 0
    for c in CASES:
        if H.ONLY and not any(c.__name__.startswith(o) for o in H.ONLY): continue
        n += 1
        try: c()
        except Exception as e: ok(c.__name__, False, repr(e))
    print(f'{n} groups, {H.passed + len(H.failed)} checks, {H.passed} passed, {len(H.failed)} failed')
    sys.exit(bool(H.failed))


if __name__ == '__main__': main()
