# bgit.sign

Signatures of commits and tags, made and checked by the programs that git uses: `gpg`, `gpgsm` and `ssh-keygen`. No cryptography here.

    let t = bgit.sign.Tool.of(repo, cfg)?                  // gpg.*, user.signingKey; fails for values that mean nothing
    let d = t.sign_commit(raw, key)?                       // Option: None if the program did not sign; also sign_tag, sign
    let p = t.check_commit(raw)?                           // bgit.pretty.Proof: grade (%G?), signer, key, trust, output, status, passed
    if t.accepts(p) { ... }                                // as verify-commit decides, with gpg.minTrustLevel
    ... t.told ...                                         // what git would say on standard error; the caller prints it

- `Tool`: `of`, `sign`, `sign_commit`, `sign_tag`, `check`, `check_commit`, `check_tag` (`None` without a signature), `accepts`, `vet` (`merge --verify-signatures`),
  `describe` (the lines of `--show-signature`, with those of merged tags), `comment_on` (a merged tag's signature for the message of the merge).
- `split_commit`, `split_tag`, `tag_end`, `with_signature`, `format_of`, `made_at`: where signatures stand. `mergetag`, `merge_headers`: the header for merged signed tags.
- `wanted`: `-S`, `--no-gpg-sign` and `commit.gpgSign` together. In options of merge, pick and rebase `sign` is that value: `None`, or a key, which is empty for the usual one.
- `bgit.pretty.Proof` lives in `bgit.pretty`, so that formats need no programs: who calls `Look.expand` asks `asks_proof(form)` and gives the answer in `Extra.proof`.
  `log` starts nothing and reads nothing twice unless a format or `--show-signature` wants it.

## Safety
- A signature is good only if the program ended with 0 **and** said so in its status lines, once. Two verdicts, or a trust level that is not known, are grade `E`. For ssh it has to be a
  check against a principal of `gpg.ssh.allowedSignersFile`; a check without one is `U` at most and never accepted.
- As in git, `%G?` shows what gpg says, even if it ends with an error; `Proof.passed`, and with it `verify-*` and `merge --verify-signatures`, want both.
- Programs come from the configuration only and are started without a shell, except `gpg.ssh.defaultKeyCommand`. What they read lies in a folder below `$TMPDIR` that only the user can open and that
  is removed afterwards. The programs stay in the group of the terminal, so they can ask for a passphrase.

## Known differences from git
- Doubtful status lines are grade `E` in bgit: a good verdict without a key or a signer, a `VALIDSIG` that is cut off or has empty fields, and two different fingerprints. git reads on into the next line there. Of several lines `TRUST_*` the
  lowest counts, in git the last. The first line of all is never a good verdict, as in git: the programs announce a signature first.
- Names of temporary files in messages. `gpg.ssh.defaultKeyCommand` runs in `sh`; git splits it into words itself. Programs, keys, principals and folders whose names are not UTF-8 are "unsupported:".
- `log` refuses commits whose line of the tree or of a parent is damaged; both programs refuse to verify them. Without a date or a person they are shown, as in git.
- Only a commit whose committer, or a tag whose tagger, has a mail address in `<>` has its signature checked, as in git; any other has the grade `N`.
- As in git, a wrong `gpg.format` or `gpg.minTrustLevel` counts only once there is something to sign or to check.
- A signature text without a line end at its end: git then runs the header into the message, bgit ends the line. The three programs always write one.
- An ssh signature that only `check-novalidate` was content with is never `G`, whatever the program prints.
- What gpg or a wrong setting (`gpg.format`, `gpg.minTrustLevel`) causes is told in one line, with other words than git's two.
- Refused: `verify-tag --format`, `tag -v --format`, `%G?` in `export-subst` for a signed commit (`archive` starts no programs), `push --signed`.

Tests: `bin/suite sign [--quick] [commit|verify|status|programs|ssh|tag|merge|sequence|am|pull|cross]`, with keys of its own in a temporary folder (the path of the agent's socket has to be short) that the real programs make. The clock of gpg stands
still there, so git and bgit make the same bytes; `cross` uses the clock as it is. It needs gpg, gpgsm, ssh-keygen and ssh-agent.
