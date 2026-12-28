"""Files of the worktree DIR to compare: a fixed list, then a random choice with a fixed seed. Usage: pick.py DIR COUNT"""
import random, subprocess, sys
d, n = sys.argv[1], int(sys.argv[2])
files = [f for f in subprocess.run(['git', '-C', d, 'ls-files', '-s', '-z'], capture_output=True, check=True).stdout.split(b'\0') if f and not f.startswith(b'160000')]
files = [f.split(b'\t', 1)[1] for f in files]
fixed = [b'revision.c', b'git.c', b'Makefile', b't/test-lib.sh', b'Documentation/config.adoc', b'builtin/blame.c', b'read-cache.c', b'compat/regex/regexec.c', b'GIT-VERSION-GEN', b'.gitattributes', b'RelNotes', b'COPYING', b'xdiff/xdiffi.c', b'contrib/completion/git-completion.bash',
    # Binary, empty, not UTF-8, CRLF, no newline at the end, deep, moved with a merged project.
    b'gitweb/static/git-logo.png', b't/t3900/UTF-16.txt', b't/t5100/empty', b't/t3900/1-UTF-8.txt', b't/t8005/euc-japan.txt', b't/t5100/nul-plain', b't/lib-gpg/gpgsm_cert.p12', b'git-gui/lib/git-gui.ico', b'gitk-git/gitk', b'git-gui/git-gui.sh', b't/t5515/fetch.br-branches-default', b'perl/FromCPAN/Error.pm', b'builtin/log.c', b'cache.h', b'read-cache-ll.h']
fixed = [f for f in fixed if f in files]
rest = sorted(set(files) - set(fixed))
sys.stdout.buffer.write(b'\0'.join(fixed + random.Random(20260101).sample(rest, n - len(fixed))) + b'\0')
