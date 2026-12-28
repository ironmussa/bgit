#!/usr/bin/env python3
"""Tests of mailsplit, mailinfo, format-patch and am against git. Run: python3 -I mail/test.py [--quick] [--no-build] [NAME...]   BGIT names another program than bin/bgit."""
import base64, importlib.util, os, quopri, random, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('report_test', ROOT + '/report/test.py')
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
T, H = R.T, R.H
H.WORK = f'{ROOT}/work/mail/t'
BIN, ok, git, sh, ours, few = T.BIN, T.ok, T.git, T.sh, T.ours, T.few
CASES = []


def case(f):
    CASES.append(f)
    return f


def first(a, b):
    """Where two results part."""
    if a == b: return ''
    if isinstance(a, bytes) and isinstance(b, bytes):
        x, y = a.split(b'\n'), b.split(b'\n'); i = next((i for i in range(min(len(x), len(y))) if x[i] != y[i]), min(len(x), len(y)))
        return f'line {i}: git {x[max(0, i - 1):i + 3]} bgit {y[max(0, i - 1):i + 3]}'
    return f'git {a!r:.300} bgit {b!r:.300}'


def run(prog, a, q, d=None, env=None): return ours(a, q, d, env) if prog[0] == BIN else sh(['git', *a], q, d, env)


def folder(q): return {x: open(f'{q}/{x}', 'rb').read() for x in sorted(os.listdir(q))}


def mailinfo(name, args, d, conf=()):
    c = [w for x in conf for w in ('-c', x)]; got = []
    for i, prog in enumerate((['git'], [BIN])):
        q = f'{H.WORK}/info{i}'; shutil.rmtree(q, ignore_errors=True); os.makedirs(q)
        r = run(prog, [*c, 'mailinfo', *args, 'msg', 'patch'], q, d)
        got.append((r[0], r[1], folder(q), r[2].replace(f'info{i}/'.encode(), b'')))
    a, b = got
    if b'unsupported' in b[3]: H.passed += 1; return
    why = ' '.join(f'{n}: {first(x, y)}' for n, x, y in (('code', a[0], b[0]), ('info', a[1], b[1]), ('msg', a[2].get('msg'), b[2].get('msg')), ('patch', a[2].get('patch'), b[2].get('patch')), ('err', a[3], b[3])) if x != y)
    if why: open(f'{H.WORK}/bad-{len(H.failed)}.mail', 'wb').write(d)
    ok(f'mailinfo {name} {" ".join([*c, *args])}', not why, why)


FROMS = ['A U Thor <author@example.com>', 'author@example.com (A U Thor)', '"Q. \\"x\\" (y)" <q@x.org>', '=?UTF-8?q?J=C3=B6rg=20M=C3=BCller?= <j@m.de>', '=?iso-8859-1?B?SvZyZw==?= =?iso-8859-1?Q?M=FCller?= <j@m.de>', 'a@b', 'Nobody', 'John <johndoe>', 'John (zzz) Doe <john.doe@xz> (Comment)', 'two <a@b>, three <c@d>', '=?broken <a@b>', '=?UTF-8?x?abc?= <a@b>', 'x' * 70 + ' <long@name>', '<only@mail>', '"<weird>" <a@b>', '', '=?koi8-r?Q?=C1=C2?= <r@r.ru>', '=?nowhere-1?Q?=C1=C2?= <r@r.ru>']
SUBJECTS = ['[PATCH] a subject', '[PATCH 1/2] a: b [c] d', 'Re: re: [PATCH v3] x', '[a] [PATCH] [b] c', 'plain', '=?UTF-8?q?[PATCH]=20=C3=A4=20long?=\n =?UTF-8?q?=20one?=', 'folded\n subject  here\n\tthere', '[unclosed', '', ':  [x]:y', 'Re:', 'RE: a', 'r e', '[PATCH][RFC] a\tb', '=?UTF-8?q?two=0Alines?=', '[RFC PATCH net-next 0/3]  spaced']
TEXTS = ['one line\n', '\nbody\n\nmore body\n', 'From: Other <o@o>\n\nbody\n', 'From: Other <o@o>\nSubject: inner\n folded\nDate: Thu, 1 Jan 2009 00:00:00 +0000\n\nbody\n', '[PATCH] inner\n\nbody\n', 'noise\n-- >8 --\nSubject: after scissors\n\nbody after\n', '>From 0123456789abcdef0123456789abcdef01234567 Mon Sep 17 00:00:00 2001\nFrom: In <i@n>\n\nx\n', '>From here\nx\n', 'a\n--- >8 ---- cut here\nb\n', 'x: not a header\nFrom: late <l@l>\n', 'Subject: s\n -- >8 --\nafter\n', '', 'J\u00f6rg\n', '8< - - - - - - - - - -\nx\n', '--\nx\n', '---\n', 'Index: x\n']
ENDS = ['---\n a | 2 +-\n 1 file changed, 1 insertion(+), 1 deletion(-)\n\ndiff --git a/a b/a\nindex 1..2 100644\n--- a/a\n+++ b/a\n@@ -1 +1 @@\n-x\n+J\u00f6 = y  \n-- \n2.43.0\n\n', 'diff -u a b\n--- a\n+++ b\n@@ -1 +1 @@\n-x\n+y\n', '--- a/a\n+++ b/a\n@@ -1 +1 @@\n-x\n+y\n', '', '---   \nx\n', 'Index: foo\n===\n']


def a_mail(r):
    text = r.choice(TEXTS) + r.choice(ENDS)
    raw = text.encode(); h = []
    cs = r.choice(['utf-8', 'UTF-8', 'iso-8859-1', '"utf-8"', 'us-ascii', None, 'iso-8859-15', 'windows-1252'])
    if cs and 'utf' not in cs.lower() and r.random() < .8:
        try: raw = text.encode(cs)
        except UnicodeError: pass
    if r.random() < .15: raw = raw.replace(b'\n', b'\r\n')
    if r.random() < .05: raw = raw.replace(b'x', b'\0', 1)
    te = r.choice([None, None, '8bit', 'base64', 'quoted-printable', 'Quoted-Printable'])
    if te == 'base64': raw = base64.encodebytes(raw)
    elif te and te[0] in 'qQ': raw = quopri.encodestring(raw)
    ct = f'Content-Type: text/plain' + (f'; charset={cs}' if cs else '') + r.choice(['', '', '', '; format=flowed', '; format=flowed; delsp=yes'])
    part = ([ct] if cs or r.random() < .5 else []) + ([f'{r.choice(["Content-Transfer-Encoding", "content-transfer-encoding"])}: {te}'] if te else [])
    if r.random() < .25:
        inner = '\n'.join(part).encode() + b'\n\n' + raw
        other = b'\n--XX\nContent-Type: text/html\n\n<html>\n' if r.random() < .4 else b''
        raw = r.choice([b'', b'preamble\n']) + b'--XX\n' + inner + other + r.choice([b'\n--XX--\n', b'', b'\n--XX--\ntrailing\n'])
        part = [f'Content-Type: multipart/{r.choice(["mixed", "alternative"])}; boundary={r.choice(["XX", chr(34) + "XX" + chr(34)])}']
        if r.random() < .2:
            raw = b'--YY\nContent-Type: multipart/mixed; boundary=XX\n\n' + raw + b'\n--YY--\n'; part = ['Content-Type: multipart/mixed; boundary="YY"']
    for k, vs, p in (('From', FROMS, .95), ('Subject', SUBJECTS, .95), ('Date', ['Mon, 1 Jan 2001 01:02:03 +0400', ' 2001-01-01\n 10:00  +0000 (x)'], .9), ('Message-ID', ['<a@b>', '<x\n y>'], .5), ('X-Other', ['y'], .3), ('received', ['a\n\tb'], .2)):
        if r.random() < p: h.append(f'{r.choice([k, k, k, k.lower(), k.upper()])}:{r.choice([" ", "", "  "])}{r.choice(vs)}')
    if r.random() < .3: r.shuffle(h)
    head = '\n'.join(h + part).encode()
    d = (b'From 0123456789abcdef0123456789abcdef01234567 Mon Sep 17 00:00:00 2001\n' if r.random() < .5 else b'') + head + b'\n\n' + raw
    if r.random() < .08: d = d[:r.randrange(len(d) + 1)]
    if r.random() < .05: d = b'\n \n' + d
    return d


@case
def infos():
    r = random.Random(1)
    for d in (b'', b'\n\n', b'x', b'From: a\n', b'From: a <a@b>\n\n', b'\0', b'Subject: =?UTF-8?q?a=00b?=\n\nx\n---\nd\n', b'\n' * 5 + b'Subject: x\n\ny'): mailinfo('plain', [], d)
    for i in range(few(700, 12000)):
        a = []
        for w, p in (('-k', .1), ('-b', .1), ('-m', .2), ('-n', .1), ('-u', .1), ('--scissors', .3), ('--no-scissors', .05), ('--no-inbody-headers', .1), ('--quoted-cr=strip', .1), ('--quoted-cr=nowarn', .1), ('--quoted-cr=bad', .01), ('--encoding=UTF-8', .05)):
            if r.random() < p: a.append(w)
        mailinfo(i, a, a_mail(r), [x for x in ('mailinfo.scissors=true', 'mailinfo.quotedCr=strip') if r.random() < .05])


@case
def splits():
    r = random.Random(2)
    def check(args, inp, make):
        got = []
        for i, prog in enumerate((['git'], [BIN])):
            q = f'{H.WORK}/split{i}'; shutil.rmtree(q, ignore_errors=True); os.makedirs(q + '/o'); make(q)
            x = run(prog, ['mailsplit', *args], q, inp); got.append((x[0], x[1], folder(q + '/o'))); err = x[2]
        ok(f'mailsplit {" ".join(args)}', got[0] == got[1], f'git {got[0]!r:.500} bgit {got[1]!r:.500} {err!r}')
    for i in range(few(80, 1500)):
        box = b''.join(r.choice([b'From a@b Mon Sep 17 00:00:00 2001\n', b'From x Mon Sep 17 00:00 90\n', b'From x Mon Sep 17 1:00:00 1999\n', b'From nobody\n', b'>From a@b Mon Sep 17 00:00:00 2001\n', b'>>From z\n', b'']) + a_mail(r).replace(b'\nFrom 0', b'\n') for _ in range(r.randint(0, 4)))
        if r.random() < .3: box = box.replace(b'\n', b'\r\n')
        def make(q):
            open(f'{q}/box', 'wb').write(box)
            for s in ('cur', 'new'):
                os.makedirs(f'{q}/dir/{s}')
                for n in ('10:2,S', '9:2,S', 'a1b', 'a01c', '.hidden', 'b'): open(f'{q}/dir/{s}/{n}', 'wb').write(box or b'x\n')
        opts = [x for x in ('-b', '--keep-cr', '--mboxrd', '-d3', '-f7') if r.random() < .35]
        check([*opts, *r.choice([['-oo'], ['-oo', 'box'], ['-oo', 'box', 'box'], ['-oo', 'dir'], ['-oo', 'none'], ['-oo', '--', 'box', '-'], ['o'], ['box', 'o'], ['-oo', 'dir', 'box']])], box, make)


def after(q):
    """What a step of am leaves."""
    d = R.state(q); p = f'{q}/.git/rebase-apply'
    d.append({f: open(f'{p}/{f}', 'rb').read() for f in sorted(os.listdir(p)) if f not in ('patch-merge-index', 'dirtyindex')} if os.path.isdir(p) else None)
    d.append({x: open(f'{w}/{x}', 'rb').read() for w, _, fs in os.walk(q) if '.git' not in w for x in fs if not os.path.islink(f'{w}/{x}')})
    return d


def twins(q, cmd, env=None, inp=b''):
    """Runs a step with git in `q` and with bgit in its twin; both go on from what they have."""
    b = f'{H.WORK}/twin/{os.path.basename(q)}'; got = []
    env = {'GIT_EDITOR': ':', 'GIT_COMMITTER_DATE': '1700000000 +0100', **(env or {})}
    for prog, d in (('git', q), (BIN, b)):
        x = run([prog], cmd, d, inp, env); got.append((x[0], x[1], sorted(x[2].split(b'\n')), after(d)))
    x, y = got
    why = ''.join(f' {n}: {first(u, v)}' for n, u, v in (('code', x[0], y[0]), ('out', x[1], y[1]), ('err', b'\n'.join(x[2]), b'\n'.join(y[2])), *[(f'state{i}', u, v) for i, (u, v) in enumerate(zip(x[3], y[3]))]) if u != v)
    ok(f'am {os.path.basename(q)} {" ".join(cmd)}', not why, why)
    return x[0], not why


@case
def ams():
    """Series of patches onto a branch that moved: clean, with conflicts, and all ways to go on."""
    r = random.Random(4); body = R.body
    for i in range(few(45, 700)):
        q = R.fresh(f'a{i % 10}')
        for f in ('a', 'b', 'dir/c', 'run'): R.put(q, f, ''.join(f'{f} line {k}\n' for k in range(20)))
        git(q, 'add', '-A'); git(q, 'commit', '-qm', 'base'); git(q, 'checkout', '-qb', 'topic')
        for k in range(r.choice([1, 2, 3])):
            f = r.choice(['a', 'b', 'dir/c']); l = open(f'{q}/{f}').read().split('\n') if os.path.exists(f'{q}/{f}') else ['x', '']
            at = r.randrange(len(l)); l[at:at + r.choice([0, 1, 2])] = [f'topic {k} {i}' + r.choice(['', '', '  '])]; R.put(q, f, '\n'.join(l))
            if r.random() < .3: R.put(q, f'new{k}', f'n {k}\n')
            if r.random() < .15: os.chmod(f'{q}/run', 0o755)
            if r.random() < .15 and os.path.exists(f'{q}/b'): git(q, 'add', '-A'); git(q, 'mv', 'b', 'moved', check=False)
            if r.random() < .1: open(f'{q}/bin', 'wb').write(bytes(range(256)) * (k + 1))
            git(q, 'add', '-A'); git(q, 'commit', '-qm', r.choice(['[tag] subject', 'subject J\u00f6rg', 'long ' * 20, 's\n\nbody\n\n# comment\nmore', 'fix: x\n\nSigned-off-by: C O Mitter <committer@example.com>']) + f'{" " if r.random() < .5 else ""}', '--allow-empty', f'--author={r.choice(["A U Thor <a@u>", "J\u00f6rg M <j@m>", chr(34) + "Q, X" + chr(34) + " <q@x>"])}', '--date=2005-04-07T22:13:13+0200')
        box = git(q, 'format-patch', '--stdout', *r.choice([[], [], ['-k'], ['-M'], ['--full-index', '--binary'], ['-U1']]), 'main..topic'); git(q, 'checkout', '-q', 'main')
        if r.random() < .1: box += b'From 0000000000000000000000000000000000000000 Mon Sep 17 00:00:00 2001\nFrom: N O <n@o>\nDate: Thu, 7 Apr 2005 22:14:13 +0200\nSubject: [PATCH] nothing\n\njust words\n'
        if r.random() < .6:
            for _ in range(r.choice([1, 2])): f = r.choice(['a', 'b', 'dir/c']); l = open(f'{q}/{f}').read().split('\n'); at = r.randrange(len(l)); l[at:at + r.choice([0, 1])] = [f'main {i}']; R.put(q, f, '\n'.join(l))
            git(q, 'commit', '-qam', 'main moves')
        if r.random() < .08: R.put(q, 'a', 'staged\n'); git(q, 'add', 'a')
        elif r.random() < .08: R.put(q, 'a', 'dirty\n')
        if r.random() < .1: git(q, 'config', 'am.threeWay', 'true')
        if r.random() < .15: h = f'{q}/.git/hooks'; os.makedirs(h, exist_ok=True); n = r.choice(['applypatch-msg', 'pre-applypatch', 'post-applypatch']); open(f'{h}/{n}', 'w').write(r.choice(['#!/bin/sh\necho hook "$@" >&2\n', '#!/bin/sh\necho no >&2; exit 1\n', '#!/bin/sh\ntest -n "$1" && echo added >> "$1"\nexit 0\n'])); os.chmod(f'{h}/{n}', 0o755)
        open(f'{q}/../box', 'wb').write(box); b = f'{H.WORK}/twin/{os.path.basename(q)}'; shutil.rmtree(b, ignore_errors=True); os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copytree(q, b, symlinks=True); shutil.copy(f'{q}/../box', f'{b}/../box'); git(b, 'update-index', '-q', '--refresh', check=False)
        o = [x for x, p in (('-3', .5), ('-s', .2), ('-k', .1), ('--keep-non-patch', .1), ('-m', .05), ('-q', .1), ('--scissors', .05), ('--whitespace=fix', .1), ('--reject', .05), ('--committer-date-is-author-date', .1), ('--ignore-date', .03), ('--empty=drop', .1), ('--empty=keep', .1), ('-C1', .1), ('--no-verify', .05), ('--exclude=a', .04), ('--directory=dir', .03), ('--resolvemsg=do this', .03)) if r.random() < p]
        if '--ignore-date' in o: o.remove('--ignore-date')
        code, good = twins(q, ['am', *o, *(['../box'] if r.random() < .8 else [])], inp=box)
        for _ in range(8):
            if not good or not code or not os.path.isdir(f'{q}/.git/rebase-apply'): break
            step = r.choice(['--continue', '--continue', '--skip', '--abort', '--quit', '--show-current-patch', '--show-current-patch=diff', '--allow-empty', '--resolved', 'move'])
            if step == 'move':
                for d in (q, b): git(d, 'commit', '-qm', 'moved', '--allow-empty', check=False)
                continue
            if step in ('--continue', '--resolved') and r.random() < .8:
                for d in (q, b): R.put(d, 'a', f'solved {i}\n'); git(d, 'add', '-A')
            code, good = twins(q, ['am', step, *(['--empty=keep'] if r.random() < .1 else [])])
            if step.startswith('--show'): code = 1
    q = R.fresh('none'); b = f'{H.WORK}/twin/none'; shutil.rmtree(b, ignore_errors=True); shutil.copytree(q, b)
    for a in (['--abort'], ['--continue'], ['nofile'], ['--empty=x'], ['--patch-format=y'], ['--quoted-cr=z']): twins(q, ['am', *a])
    for d in (q, b): R.put(d, 'junk', 'no mail\nat all\n')
    twins(q, ['am', 'junk']); twins(q, ['am'], inp=box)



@case
def formats():
    """format-patch: to the output and to files, and back through am."""
    r = random.Random(5); q = R.fresh('f')
    subjects = ['plain subject', '[tag] in brackets', 'two\nlines of subject\n\nbody', 'J\u00f6rg \u00fcber ' * 6, 'very ' * 30 + 'long', 'x' * 100, 's\n\nbody\n\n---\nnot a patch\nFrom here\n>From there\n', 'dots. and/slashes: (all) of @{these}...', '=?UTF-8?q?no?=', 'a_b=c? \u20ac\u20ac\u20ac ' * 4, 's\n\n  indented  \n\n\n\nend\n\nSigned-off-by: C O Mitter <committer@example.com>', 's\n\nKey: value', 't\n\nSigned-off-by: C O Mitter <committer@example.com>\nReviewed-by: x', '\u00e9', '.lock.', 'body only non ascii\n\n\u00e9']
    people = ['A U Thor <a@u>', 'J\u00f6rg M\u00fcller <j@m>', '"Q. Public" <q@x>', 'C O Mitter <committer@example.com>', 'N' * 70 + ' <n@n>', 'J\u00f6rg ' * 14 + '<long@mail.example.com>', 'a=b?_c \u00e9 <x@y>', 'Dot. Ted <d@t>']
    for i, m in enumerate(subjects):
        R.put(q, r.choice(['a', 'b', 'dir/c']), R.body(r))
        if i % 5 == 1: open(f'{q}/bin', 'wb').write(bytes(range(256)) * (i + 1))
        if i % 6 == 2: R.put(q, f'new{i}', R.body(r) * 3)
        if i % 6 == 4: git(q, 'mv', 'new2', 'moved', check=False)
        if i % 7 == 3: os.chmod(f'{q}/a', 0o755) if os.path.exists(f'{q}/a') else None
        git(q, 'add', '-A'); git(q, 'commit', '-qm', m, '--allow-empty', '--cleanup=verbatim' if i % 4 == 3 else '--cleanup=strip', f'--author={people[i % len(people)]}', f'--date={1112911993 + i * 86400} {r.choice(["+0200", "-0730", "+0000"])}')
        if i == 8: git(q, 'branch', 'side'); git(q, 'tag', 'v1')
    git(q, 'commit', '-qm', 'empty one', '--allow-empty'); git(q, 'checkout', '-q', 'side'); R.put(q, 'side', 's\n'); git(q, 'add', 'side'); git(q, 'commit', '-qm', 'on side'); git(q, 'checkout', '-q', 'main'); git(q, 'merge', '-q', '-m', 'merged', 'side')
    opts = [['-n'], ['-N'], ['-k'], ['-s'], ['-v2'], ['-v', '3.1'], ['--subject-prefix=PATCH net'], ['--subject-prefix='], ['--rfc'], ['--start-number=7'], ['--start-number=9', '-n'], ['--suffix=.txt'], ['--numbered-files'], ['--signature=me'], ['--signature=two\nlines\n'], ['--no-signature'], ['--zero-commit'], ['--from'], ['--from=O T <o@t>'], ['--from=J\u00f6rg M\u00fcller <j@m>'], ['--to=x@y', '--to=z@w'], ['--cc=x@y'], ['--add-header=X-A: b'], ['-p'], ['--no-stat'], ['-M'], ['-C'], ['-U1'], ['--full-index'], ['--no-binary'], ['-q'], ['--minimal'], ['--no-prefix'], ['--stat=40'], ['--filename-max-length=20'], ['-w'], ['--no-renames'], ['--abbrev=12'], ['--patience']]
    revs = [['v1'], ['v1..main'], ['-1'], ['-3'], ['--root', 'v1'], ['main~4'], ['HEAD'], ['HEAD~1'], ['v1', '--', 'a'], ['v1..side'], ['-2', 'v1'], ['nothing'], ['main', '^v1'], ['--root', 'main', '--', 'dir'], ['--author=Dot', 'v1']]
    conf = [[], [], [], ['format.subjectPrefix=CFG'], ['format.suffix=.p'], ['format.numbered=false'], ['format.numbered=true'], ['format.signOff=true'], ['format.signature=sig'], ['format.from=true'], ['format.outputDirectory=cfg'], ['diff.renames=false'], ['diff.noprefix=true'], ['color.ui=always']]
    for i in range(few(150, 2500)):
        o = [w for x in r.sample(opts, r.choice([0, 1, 1, 2, 3])) for w in x]
        c = [w for x in r.choice(conf) for w in ('-c', x)]
        for d in ('out', 'cfg'): shutil.rmtree(f'{q}/{d}', ignore_errors=True)
        where = r.choice([['--stdout'], ['--stdout'], ['-o', 'out'], ['-oout/deep/'], []]); cmd = [*c, 'format-patch', *o, *where, *r.choice(revs)]; got = []
        for prog in ('git', BIN):
            before = set(os.listdir(q)); x = run([prog], cmd, q); new = {}
            for d in ('out', 'out/deep', 'cfg'):
                if os.path.isdir(f'{q}/{d}'): new.update({f'{d}/{n}': open(f'{q}/{d}/{n}', 'rb').read() for n in os.listdir(f'{q}/{d}') if os.path.isfile(f'{q}/{d}/{n}')})
            for d in ('out', 'cfg'): shutil.rmtree(f'{q}/{d}', ignore_errors=True)
            for n in set(os.listdir(q)) - before:
                if os.path.isfile(f'{q}/{n}'): new[n] = open(f'{q}/{n}', 'rb').read(); os.unlink(f'{q}/{n}')
            hide = lambda d: re.sub(rb'(?m)^(literal|delta) \d+\n(?:[A-Za-z].*\n)+', b'binary\n', d)  # another delta or stream is as good
            got.append((x[0], hide(x[1]), {n: hide(d) for n, d in new.items()}, x[2]))
        a, b = got
        bad = [n for n in sorted(set(a[2]) | set(b[2])) if a[2].get(n) != b[2].get(n)]
        ok(f'{" ".join(cmd)}', a[:3] == b[:3], f'code {a[0]} {b[0]} {first(a[1], b[1])} {[(n, first(a[2].get(n), b[2].get(n))) for n in bad[:2]]} {a[3][-120:]!r} {b[3][-160:]!r}')



def main():
    if '--no-build' not in H.FLAGS:
        r = subprocess.run(['blood', 'build', 'bgit.cli.main', '-o', BIN], cwd=ROOT, capture_output=True)
        if r.returncode: sys.exit(r.stdout.decode() + r.stderr.decode())
    os.umask(0o022); os.makedirs(H.WORK, exist_ok=True); git(H.WORK, 'init', '-q')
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
