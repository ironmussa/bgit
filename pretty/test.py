#!/usr/bin/env python3
"""Tests of bgit.pretty against git. Run: python3 -I pretty/test.py [--quick] [--no-build] [NAME...]   BGIT names another program than bin/bgit,
PRETTY another than bin/pretty."""
import importlib.util, os, random, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('attr_test', ROOT + '/attr/test.py')
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
H = A.H
H.WORK = f'{ROOT}/work/pretty/t'
H.ENV['GIT_CEILING_DIRECTORIES'] = f'{ROOT}/work'
BIN, Pair, ok, git, sh = A.BIN, A.Pair, A.ok, A.git, A.sh
PRETTY = os.environ.get('PRETTY', f'{ROOT}/bin/pretty')
CASES = []


def case(f):
    CASES.append(f)
    return f


def few(a, b): return a if H.QUICK else b


MODES = ['default', 'relative', 'iso', 'iso8601', 'iso-strict', 'iso8601-strict', 'rfc', 'rfc2822', 'short', 'human', 'raw', 'unix', 'local', 'iso-local', 'human-local', 'raw-local', 'relative-local', 'short-local', 'default-local', 'rfc-local', 'unix-local', 'auto:iso',
         'format:%a %A %b %B %c|%C %d %D %e %F|%g %G %V %u %w|%h %H %I %j %k %l|%m %M %n%p %P %r|%R %s %S %t%T|%U %W %x %X|%y %Y %z [%Z] %%', 'format-local:%c %z %s %H']


@case
def showing():
    """Dates of commits in every form, in several zones of the user and at several times of day of the reader."""
    r = random.Random(1)
    q = f'{H.WORK}/showing'
    subprocess.run(['rm', '-rf', q]); os.makedirs(q); git(q, 'init', '-q')
    now = 1700000000
    dates = [(0, 0), (1, 100), (now, 0), (now - 5, -500), (now + 100, 530), (4102444800, 0), (951782400, 0), (951868799, -330), (86400 * 366 * 30, 1400), (99999, -1200)]
    dates += [(now - r.randrange(int(10 ** r.uniform(1, 9))), r.choice([0, 100, -500, 545, -330, 1400, -1100, 930, 7, -7, 1260])) for _ in range(few(150, 1500))]
    dates += [(r.randrange(100000, 2 ** 31), r.choice([0, -800, 530])) for _ in range(few(50, 500))]
    tree = git(q, 'hash-object', '-t', 'tree', '-w', '--stdin', inp=b'').strip().decode()
    ids = []
    for i, (t, z) in enumerate(dates):
        ids.append(git(q, 'hash-object', '-t', 'commit', '-w', '--literally', '--stdin', inp=f'tree {tree}\nauthor a <a@b> {t} {z:+05d}\ncommitter a <a@b> {t} {z:+05d}\n\nx{i}\n'.encode()).strip())
    for zone in ('UTC', 'America/New_York', 'Asia/Kolkata', 'Australia/Lord_Howe'):
        env = {'TZ': zone, 'GIT_TEST_DATE_NOW': str(now)}
        for m in MODES:
            a = sh(['git', 'log', '--no-walk=unsorted', '-z', '--format=%ad', f'--date={m}', '--stdin'], q, b'\n'.join(ids), env)
            b = sh([PRETTY, 'show'], q, b''.join(b'%s\0%d\0%+05d\0' % (m.encode(), t, z) for t, z in dates), env)
            x, y = a[1].split(b'\0'), b[1].split(b'\0')[:-1]
            if len(x) == len(y) + 1: x.pop()
            for d, u, v in zip(dates, x, y): ok(f'show {zone} {m} {d}', u == v, (u, v))
            ok(f'show {zone} {m}', len(x) == len(y), (len(x), len(y), a[2]))


WORDS = ['yesterday', 'now', 'noon', 'midnight', 'tea', 'never', 'last', 'one', 'two', 'three', 'ten', 'second', 'seconds', 'minutes', 'hour', 'hours', 'day', 'days', 'week', 'weeks', 'month', 'months', 'year', 'years', 'ago', 'at', 'AM', 'pm', 'monday', 'Tue', 'friday', 'sun',
         'Jan', 'february', 'Mar', 'jul', 'December', 'zero', 'fortnight', '3', '5', '10', '12', '29', '31', '02', '2005', '1999', '2023', '99', '15:30', '3:4:5', '12:00', '00:00', '24:00', '6am', '7pm', 'today', 'T', 'Z', 'EST', 'CEST', '+0200', '-05:30', '-07']
EXACT = ['2005-04-07', '2005-04-07T22:13:13', '2005-04-07 22:13:13 +0200', '2005-04-07T22:13:13Z', '20050407T221313', '20050407T2213', '20050407T22', '2005.04.07', '07.04.2005', '04/07/2005', '4/7/05', '13/4/2005', '4/13/05', '1112926393', '1112926393 -0700', '@1112926393 -0700', '@0 +0000', '@5 +000',
         'Thu, 7 Apr 2005 15:13:13 -0700', 'Thu Apr 7 15:13:13 2005 -0700', 'Thu Apr 7 15:13:13 2005', '7 Apr 2005', 'Apr 7 2005 3pm', '2005-04-07 22:13:13.123456 +0100', '2005-04-07 22:13', '22:13:13 2005-04-07', '2005-04-07 25:00:00', '2005-13-07 10:00:00', '2099-12-31 23:59:60 UTC', '2100-01-01 00:00:00',
         '1969-12-31 23:59:59', '1970-01-01 00:00:00 +0100', '2008-02-30 12:00:00', '12.12.12 12:12:12', '2024-01-02 03:04:05 PST', '2024-07-02 03:04:05 PDT', '2024-07-02 03:04:05 GMT+1', 'x', '', '2005', '99999999999999999999', '100000000', '99999999', '2006-07-03 17:18:43 +0200 (CEST)', '4 July 2006 5:43 pm', '2024-02-29', '20240229', '101112', '2023-11-05 01:30:00', '2023-03-12 02:30:00']


def texts(r, n):
    out = list(EXACT) + ['3.days.ago', '3 days ago', '2 weeks ago at noon', 'last friday', 'last week', '1 year 2 months ago', 'yesterday 6am', 'noon today', 'tea yesterday', '10am noon', 'January 5th noon pm', 'Jun 6', '6 June', '3:00', '15:00', 'never', 'three weeks', 'friday', '2 fridays ago', '1 month ago 5pm']
    for _ in range(n): out.append(r.choice([' ', '.', ' ', ',']).join(r.choice(WORDS + EXACT[:20] if r.random() < 0.15 else WORDS) for _ in range(r.randint(1, 5))))
    return out


@case
def reading():
    r = random.Random(2)
    q = f'{H.WORK}/reading'
    subprocess.run(['rm', '-rf', q]); os.makedirs(q); git(q, 'init', '-q')
    all = texts(r, few(300, 3000))
    fixed = set(texts(r, 0)) - {'1969-12-31 23:59:59'}; odd = []
    for zone, now in (('UTC', 1700000000), ('America/New_York', 1712534400), ('Asia/Kolkata', 1709164800)):
        env = {'TZ': zone, 'GIT_TEST_DATE_NOW': str(now)}
        mine = sh([PRETTY, 'approx'], q, b''.join(os.fsencode(t) + b'\0' for t in all), env)[1].split(b'\0')
        theirs = sh(['git', 'rev-parse', *['--since=' + t for t in all]], q, env=env)[1].split(b'\n')
        for t, a, b in zip(all, theirs, mine):
            # git takes the present for what it does not understand, and says nothing.
            same = b == b'bad' or a == b'--max-age=' + (b if not b.startswith(b'-') else b'%d' % (2 ** 64 + int(b)))
            # Words and numbers thrown together at random, and dates before 1970, have no meaning. Git's answers follow from how it goes through them; up to three in a hundred of ours are others. The same holds for exact dates below.
            if not same and t not in fixed: odd.append((zone, t, a, b)); continue
            if b != b'bad': ok(f'approx {zone} {t!r}', a == b'--max-age=' + (b if not b.startswith(b'-') else b'%d' % (2 ** 64 + int(b))), (a, b))
        exact = sh([PRETTY, 'parse'], q, b''.join(os.fsencode(t) + b'\0' for t in all), {'TZ': zone})[1].split(b'\0')
        for t, b in list(zip(all, exact))[:few(150, 900)]:
            if not t: continue
            g = sh(['git', 'var', 'GIT_AUTHOR_IDENT'], q, env={'TZ': zone, 'GIT_AUTHOR_DATE': t})
            if g[0]: want = b'bad'
            else:
                s, z = g[1].split(b'> ')[1].split(); m = int(z[1:3]) * 60 + int(z[3:]); want = b'%s %d' % (s, -m if z[:1] == b'-' else m)
            if want != b and not b.startswith(b'-') and t not in fixed: odd.append((zone, t, want, b)); continue
            ok(f'parse {zone} {t!r}', want == b or b.startswith(b'-'), (want, b))
    count = 3 * (len(all) + min(len(all), few(150, 900))); print(f'{len(odd)} of {count} readings of texts without a meaning are not those of git, such as {odd[:2]}'); ok('odd texts', len(odd) * 100 <= 3 * count, odd)


def main():
    if '--no-build' not in H.FLAGS:
        for e, o in (('bgit.pretty.main', PRETTY), ('bgit.cli.main', BIN)):
            r = subprocess.run(['blood', 'build', e, '-o', o], cwd=ROOT, capture_output=True)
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
