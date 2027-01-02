# bgit.net: ls-remote, fetch, clone, push, and the server for them

`pkt` packets, `proto` protocol v2 and the v0/v1 advertisement, `negotiate` which commits are offered (consecutive, newest first), `wire` the transports behind `service Wire`,
`url`, `refspec`, `plan` (which ref goes where), `receive` (quarantine, indexing, installing), `connected` (nothing is missing), `fetch`, `clone`; `match` (which refs a push
changes), `push`, `pushing` (the command and its words); `depth` (shallow repositories), `bundle`, `thin` (completing thin packs); `http` (requests, redirects, gzip, settings by URL), `credential` (logins), `proxy`.
The server: `serve` (what both sides share), `upload` with `pick` (which objects), `take` with `intake` (a pack from a stranger).
The caller provides `Wire.Live` (or `Wire.Scripted` in tests), `CaFile` and `http.tls.Live` for https, `http.HostLookup` and `std.tasks.Tasks`.
A layer does not read files with `std.os.Libc`, and asks for no service that does: Blood 0.0.24 refuses that on Windows, in `main` too. It reads through `std.sys.Fs`, or the caller hands on a function instead
(the `gate` of a push, the `yard` of a `receive_pack`). A function with `needs { std.tasks.Tasks }` takes none that needs `std.sys.Env`, so `receive_pack` provides its threads itself.

## Commands
`push_command` in pushing.blood, and `ls_remote_command`, `clone_command` and `fetch_command` in main.blood take the words behind the command's name, append to `out` and give the exit code; the
options are in their comments. A fault means 128.

Before the pack is read, `Wire.last` closes the input of a server that keeps its connection. If bytes of the pack are missing the server hangs up then, instead of both sides waiting.
Nothing can be asked on that connection afterwards: tags that did not come along are fetched over a new one.

## Line ends
Checkout writes CRLF by git's rules for `text`, `crlf`, `eol`, `core.autocrlf` and `core.eol`. The caller passes the configuration in `CheckoutOptions`,
with `filters` for the filters that have a command; without `filters` any filter attribute is unsupported (git.git has one).

## How a fetch keeps the repository whole
The pack goes to `objects/tmp_objdir-bgit-*` (a name that `git prune` cleans up after a crash), whose alternate is the object folder. There it is indexed
(bgit.indexpack hashes it, receiving does not), every wanted id is looked up, and commits and trees are walked until they meet what the local refs have.
The pack is indexed while it arrives (`bgit.indexpack.Growing`, every half megabyte or more), with the same checks and the same result as afterwards. With two threads this is a
task of its own (`follow` in receive.blood), so that the one who reads the pipe never keeps the server waiting; what is left when the last byte is there goes to both threads, and the
file is flushed to the disk meanwhile. The pack's checksum is computed along with the objects from the start. A push that comes in (`intake`) does it in turn, as only the pack tells where it ends.
For a clone the indexing also notes every id that commits, trees and tags refer to and looks each up in the pack, with its type (`Indexed.closed`); only if one is missing
or the notes would be too large does the walk run. `IndexOptions.budget` is 192 MiB of decoded bases by default.
All decisions about refs are made there too. Then `.keep`, `.pack` and `.idx` move into place, the refs change, and `.keep` goes away.
A clone that fails removes everything it made, also when only the checkout failed (git keeps the repository then).

## Shallow repositories
`FetchOptions` and `CloneOptions` have `depth`, `shallow_since`, `shallow_exclude`; fetch also `deepen`, `unshallow` and `update_shallow`, clone `single` and `reject_shallow`.
The file `shallow` has the commits whose parents are left out. `Local.shallow` is that border during a fetch: the old one while talking, then what the server made of it
(`Border.after`). It is written under its lock after the objects are in place and before any ref moves, and only if nobody changed it meanwhile.
After a deepening all local refs and all new ones are walked again up to the new border; the older history counts as complete only without `depth`.
- From a server that is shallow itself, a fetch leaves out refs whose history comes to its border (`RejectedShallow`, which is no failure, as in git), or takes the border over
  with `update_shallow`. A clone always takes it over. Tags that only follow are left out too, where git was seen to take one.
- The border has every commit that the server names, also one that did not come because it lies behind another end (`--shallow-since` with dates that go back). git dies when such a
  commit is no end any more ("error in object: unshallow"); bgit goes on.
- `push` tells its border; the server decides (`receive.shallowUpdate`).
- As in git, a new depth is only asked for refs that moved on the server, or for all if none did. `deepen` counts from the border that the client has, but only where that lies on the way of what it asks for (`pick.blood`).
- `clone --depth` of a plain path warns and copies all, as git; but through the protocol, so only tags of the cloned branch come along.
- Not there: `--shallow-submodules`, `fetch --depth` for several remotes at once, `clone --also-filter-submodules`.
- Partial clones (partial.blood): `clone` and `fetch` with `--filter`, `--no-filter`, `--refetch`; a pack from a promisor remote gets its `.promisor` file, and only what such packs refer to may be missing. `fill` gets what a checkout needs in one batch, folders before files. `gc` and `repack` refuse such a repository (gc/NOTES.md).
- `upload-pack` takes filters with `uploadpack.allowFilter`, and the limits of `uploadpackfilter.*`. `sparse:oid=` works where the filter in rev/sift.blood does.

## Bundles
`Bundle.read`, `Bundle.check` (what it builds on is here), `unbundle`, `create_bundle` (the head is byte for byte git's, the pack is not). For `fetch`, `clone` and `ls_remote` a file that is a
bundle talks like a server of version 0 (`open_bundle` in wire.blood). Bundles are read by mapping the file, and version 3 only without a filter.
A pack with deltas on objects that are not in it is completed by `thin`, which holds it in memory; servers are never asked for one.
- `create` understands refs, ranges, `^`, `--not`, `--all`, `--branches`, `--tags`, `--remotes`, `--stdin`, a number of commits and `--since`.
- An annotated tag that is left out by itself (`^tag`) or below another tag is no end of a bundle, without a word; one whose commit alone is left out still is. Only a commit that the limits
  leave out gets the warning, by the name as it was given; with any `^end` also those that `--since` leaves out get none, nor does a prerequisite. As git.
- Where a bundle has several prerequisites their lines can be in another order than git's.
- Reading a bundle from the standard input is unsupported.

`bin/suite depth [--quick] [shallow|bundle|damage]` compares both with git.

## Push
`push` asks for the server's refs, matches refspecs, judges each ref by git's rules, sends commands and a (thin) pack from bgit.pack, reads the report
(`report-status-v2` with its options), and moves the remote-tracking refs. `PushReport` has the fate of every ref; the command prints git's table, `remote:`
lines, hints and exit codes. Over ssh and pipes the pack is streamed; over http it is one request that is held in memory.
- Before anything is sent, `push` asks the function `gate` that it was given, with all refs. bgit.cli's gate runs the `pre-push` hook and looks after submodules
  (`PushOptions.recurse`); `plain_gate` (gate.blood), that of `bin/net` and of `send_pack`, refuses both. `check_protocol` has the rules of `protocol.*.allow` and GIT_ALLOW_PROTOCOL.
- `--signed` (and `push.gpgSign`) sends a push certificate, made by `bgit.sign`, if the server advertises `push-cert`. Our own server doesn't: checking nonces and signatures is not there, so it takes no signed push.
- `send_pack` is `git send-pack`: the same push without what the configuration says about remotes. `git fetch-pack` is in cli/net.blood; it lists the refs over a connection of its own first, keeps the pack as a pack, and prints only names that the server has.
- A name of a group (`remotes.<group>`) pushes to each remote in it. A push to a URL that only one remote pushes to moves the refs that follow that remote.
- Unsupported, with a message: `--force-if-includes`, `--repo` with refspecs behind it.
- As in git, a negative refspec is compared with the full name on the server, not on this side: `main:b ^refs/heads/b` pushes nothing, and `refs/heads/*:refs/x/*` with
  `^refs/heads/a` leaves nothing out. This was found by trying it out; git-push(1) does not say it.
- `match`: refspecs become pairs (what, where) first, those for one ref before patterns; then the pairs are attached to the server's refs. The first pattern that fits a ref counts, `:` only if
  none does. A source that cannot be found is told before anything about targets. git tells errors about targets even when it then stops with "cannot be resolved to branch"; here only that is told.
- Wrong options are told in one line, without git's page of usage.

## Origin of the parts written anew
- `negotiate`: after `gix-negotiate/src/consecutive.rs` and `mark_complete_and_common_ref` in `gix-protocol/src/fetch/negotiate.rs` (gitoxide 5fde445), with one mark for "the server has it"
  that the queue hands on. A ref of the server counts as shared only if a ref of ours reaches it, looked for back to the newest of them.
- `match` and `url` (hosts, ports, `anonymous`, `clone_dir`) from git-push(1), git-clone(1) and tries with the program.
- URLs, where git differs: `anonymous` takes away all up to the last `@` before the path (git: up to the first, so `a@b@h` still shows `b@`), and leaves the bracket of `[me@h:22]:p`.
  In a local path with `@[...]`, git takes only what follows the `]` for the path; here it is a path like others. Learned by running git: the port goes to ssh as it was written (`022`),
  `host:` and `:path` go to ssh with an empty path or host, one byte before a `~` at the beginning of a path is dropped, and `://` anywhere makes what stands before it a scheme.
- `urlmatch` (which `http.<url>.*` and `credential.<url>.*` count) from git-config(1) and tries with `git config --get-urlmatch`: both URLs are brought to one spelling first. A dot at the end of a
  host says nothing when hosts are compared, but counts for their length.
- A local path given to `fetch`, `push` or `ls-remote` may begin with `~/`; the home folder of another user is `unsupported:`. `clone` takes a folder that is there before it reads the name as a URL.
- Refspecs (`suite/urls` refspecs, fetching, pruning, tracking, asked): the entries of FETCH_HEAD, the lines and the faults follow what git does with several refspecs at once, also the names that
  it ignores (`Ignoring funny ref`), two refs for one place and refs that cannot be written, after which it goes on with the others.
- git 2.98.0 with `--prune` deletes a ref whose refspec names its source in short (`main:refs/x`), and then says that it cannot write it. bgit keeps such a ref and moves it.
- A bad refspec of any remote stops `fetch`, `pull`, `push`, `ls-remote`, `remote` and `clone`. In git it also stops commands that only look at what a branch follows, such as `branch -vv`,
  `status -sb` and `for-each-ref` with `%(upstream)`; there bgit leaves it out.
- With `--atomic`, if more than one ref cannot be written, git and bgit may name another one of them. Nothing is changed in either.
- For a held lock bgit has its own words.
- A signal in the middle of a pack leaves what is half made: the folder of a clone, or `objects/tmp_objdir-bgit-*` after a fetch. git takes them away; without FFI there is no way to act on a signal.
  A server that hangs up is no signal: then nothing stays, as in git. The words about it are others.
- `clone` refuses `--revision`, `-c`, `clone.*`, core.sharedRepository, GIT_WORK_TREE, GIT_DIR and GIT_INDEX_FILE before it makes anything. With `--single-branch`, from a repository whose HEAD has no commit, it brings no tags.
- A fetch into a repository with damaged refs fails or goes on with other codes than git now and then, and `--dry-run` may say it where git does not. `@{push}` is `unsupported:`.
- No warning that `refs/heads/HEAD` makes HEAD ambiguous. A push URL without a path has other words.

## https
Blood's `tls` is, in its own words, "early pre-alpha and unaudited". https is refused unless `bgit.unauditedTls=true` or BGIT_UNAUDITED_TLS=1 (the variable wins).
Certificate chain, dates, host name and purpose are always checked, against GIT_SSL_CAINFO, `http.sslCAInfo` or the system's bundle; TLS 1.3 only.
`http.sslVerify=false`, GIT_SSL_NO_VERIFY, client certificates, CA folders and `http.sslCAInfo` for a single URL are unsupported.

## Logins for http
A login is only sent after a 401, or at once with `http.proactiveAuth`, only to the scheme, host and port that it was found for, and at most once per question. It comes from the URL,
then from git's credential helpers (`credentials` has them as text, for the command `credential` and the file of credential-store) (`credential.helper`, `.username`, `.useHttpPath`, also for URLs), then from GIT_ASKPASS, `core.askPass` or SSH_ASKPASS;
nothing is asked on a terminal. Helpers get `store` after success and `erase` after a refusal, as from git. Over plain http this is git's rule too: the user or a
helper that was told `protocol=http` must have given a login for it.
- After a redirect to another server neither the login nor `http.extraHeader` goes along (git sends the header). A redirect whose address has a user name is refused.
- Messages, reflogs and FETCH_HEAD never have the login of a URL; `.git/config` keeps the URL as given, as in git.
- A name and password are only for `Basic`; Digest, NTLM and Negotiate are not there. But a helper that knows `authtype` may answer with a credential for any scheme that the server offers (`Bearer`), and with `state`
  and `continue` for a login of several steps. Such items reach only those who said `capability[]=authtype` or `state`, as in git (credentials.blood, `Knows`).
- A name without a password in the URL is sent alone first, as git does, if the server offers `Basic` and nothing of Negotiate, Digest and NTLM: it may be a token. git tries an empty login where the server offers Negotiate; bgit does not.
- git and bgit refuse a blank or a second `@` in the login of an http URL; `%20` and `%40` are fine.
- Which `credential.<url>` sections count is decided in one place (`Credential.helpers`), for http and for the command: as for `http.<url>.*`, and by the letter only where one of the two is not a valid URL.
- An empty `http.userAgent`: git sends no such header, bgit an empty one (the http library writes it). A carriage return in a credential: git starts the helper before it refuses, bgit refuses first.

## Proxies
`http.proxy`, also for a URL (empty: none), then `http_proxy`, `https_proxy`/`HTTPS_PROXY`, `all_proxy`/`ALL_PROXY`; `no_proxy`/`NO_PROXY` has hosts, domains, `*` and ranges
of IPv4 addresses and counts for all of them. Http goes to the proxy with the whole URL; for https the proxy only connects (`CONNECT`) and TLS, with all its checks, goes up to
the server. https itself stays off without `bgit.unauditedTls`. The name of the server is looked up by the proxy. A login in the proxy's URL is sent as `Basic` with the
first request, only to the proxy, and never shown. Unsupported: proxies over https and SOCKS, `http.proxyAuthMethod` but `basic` and `anyauth`.
`remote.<name>.proxy` and `.proxyAuthMethod` come before all of them, for a remote that is called by its name; an empty one turns the proxy off. For a name without a password in the proxy's URL the
helpers and the askpass program are asked once, for the proxy and not for the server; a name that is not there is not asked for.
- Understood: `http.extraHeader`, `.userAgent`, `.followRedirects`, `.sslCAInfo`, `.sslVerify`, for all or for one URL. Any other `http.*` that fits the URL is refused.
- gzip answers are undone as they come; requests of more than 1 KiB are compressed.

## Object formats
The server says its format (`Advert.hash`, from the capability `object-format`, SHA-1 without it), and all that it sends is read by that. Learned by running git:
- A clone takes the format of the server, also of an empty one, whatever GIT_DEFAULT_HASH says; that only decides whether `[extensions]` comes before or after `[remote]` in the configuration.
- `ls-remote` shows any server. Fetching from and pushing to the other format fails, but only when there is something to fetch or push, and a push first calls the `pre-push` hook.
- An id in full of the other format is a name like any other in a refspec, so `Spec.parse` and `PushSpec.parse` want the format of the repository.
- Bundles with SHA-256 are of version 3. One of version 2 names no format and is for SHA-1.
- A client of version 2 that names no format means SHA-1; so does one that pushes, if it names any capability. In version 0 git does not look at what a fetching client names; `upload-pack` here refuses another one.
- There is no fetch between formats, as in git: nothing translates ids.

## The HEAD of a remote
`fetch` keeps `refs/remotes/NAME/HEAD` by `remote.NAME.followRemoteHEAD`, or else `fetch.followRemoteHEAD` (`note_head` in cli/fetch.blood): `create` when it is missing (the default), `always`, `warn`, `warn-if-not-BRANCH`, `never`.
In a bare mirror it is `HEAD` itself that follows the server. A clone from a server that says nothing of its HEAD takes the default branch if that is there.

## Differences from git
- No `.rev` files and no sample hooks.
- `clone --progress` shows what the server says and `Receiving objects`, but not `Resolving deltas` or `Updating files`; `fetch` and `pull` take `--progress` and show nothing. A clone of a local path shows nothing, as in git.
- Refs change in one transaction per reflog text (`storing head`, `fast-forward`, ...), not one per ref: a name conflict refuses the whole fetch, where git
  skips that ref. If a later one of these transactions fails, the earlier ones stay, with their objects.
- `fetch` here empties FETCH_HEAD just before it changes refs, and bgit.cli after an earlier failure; git empties it before it starts. The changes of refs, and of remote-tracking refs after a push, go through the reference-transaction hook. With `--dry-run` it hears of a change of nothing, as from git.
- `--dry-run` throws away what was sent; git keeps the pack.
- With v0/v1 servers there is one request with up to 256 ids and no `multi_ack`, so packs can be larger than needed.
- Refused where git goes on: trees that are out of order, have the same path twice or a file and a folder of one name, or names with a slash; a server that
  lists a ref twice; an empty path (`host:`); a server that is silent for `idle_ms` (10 minutes).
- Unsupported, with a message that says so: git://, remote helpers, dumb http, files that need `$Id$`, a filter that is configured, or another encoding,
  links whose name or target is not UTF-8.
- Not read here (bgit.cli refuses or reads them): `core.sshCommand`, `protocol.*`, `fetch.fsckObjects`, `transfer.hideRefs`, `clone.*`.

## The server
    provide { Peer.Live(timeout) } { upload_pack(Served.open(dir, strict, true)?, ServeOptions { .. })? }
    provide { Peer.Live(timeout) } { receive_pack(served, options, who, { repo, cfg, old, new => try follow(repo, cfg, old, new) })? }

`Served.open` takes the folder that was named, or `.git` in it, never one around it. Either can be a file that begins with `gitdir: `, as in a linked worktree. It checks the owner of its git dir (`bgit.config.check_git_dir`), not of its worktree, unless `anyone` may own it: git 2.98.0 checks it for `receive-pack` and not for `upload-pack`.
`check_source` does the same for a path that `clone` copies; what it gets through the protocol is not asked. `Peer` is the client: standard input and output, or
another layer. The function that `receive_pack` gets last moves a worktree for `updateInstead`; bgit.cli has one. A fault means exit code 128; what is wrong with single refs of a push is told to the client.

`upload_pack`: versions 0, 1 and 2, `multi_ack`, `multi_ack_detailed`, `no-done`, both side bands, thin packs, `include-tag`, `ref-in-want`, `wait-for-done`, and all kinds of depth. Not
advertised: `object-info`, `packfile-uris`, `bundle-uri`. For a client that has nothing, `bgit.pack.whole_pack` may know from a bitmap that it gets a whole pack (`pack.useBitmaps` and
`pack.allowPackReuse` turn that off). Else, without a depth, the objects come from `bgit.pack.select`; with one, `pick` walks what the client gets and
what it has with a border for each.
- `uploadpack.allow*SHA1InWant` count for version 2 as well. git gives any object to who names it there; so `git fetch <server> <id>` of an id that is no tip needs a setting here.
- An id that is hidden or not allowed gets the same answer as one that does not exist. `include-tag`, `deepen-not`, `want-ref` and `--unshallow` do not lead to hidden refs either.
  What stays, as in git: who knows an id can ask with `have` whether the server has the object.
- A symbolic ref (also HEAD) is as hidden as what it leads to, unless a rule names it. git shows HEAD all the same, and with it the hidden branch.
- Refused: `uploadpack.packObjectsHook` (outside the repository's own file, where it does not count), info/grafts, GIT_NAMESPACE.
- No keepalive packets while a pack is made, and progress only as four lines.

`receive_pack`: the pack goes to a quarantine as in a fetch, is indexed while it comes, thin ones are completed, `receive.fsckObjects` looks at every object, and all that the new
refs need has to be there. Then `pre-receive`, then the settings; only if some ref may still change do the objects move, as single files below `receive.unpackLimit`. Then the `update` hook for each
ref, and the changes, each for itself or all or nothing with `atomic`.
- Nothing but the pack tells where it ends, and the client waits for the answer with the connection open. So when no more comes for a moment, the pack is gone through up to there.
  Damage is told at once, and more than twice the size that an entry claims (and 1 MiB) is not read.
- If an `update` hook or a lock refuses after the objects moved, they stay, as in git: another push may use them already. Everything that is refused earlier leaves no trace.
- Without `atomic` the refs change in one go, deletions first, each for itself: where two names are in each other's way only one is refused.
- The errors of a server program on this machine are shown only if it fails.
- With `atomic`, a missing object or a hidden ref refuses all; git still makes the other refs. If the ref cannot move, `updateInstead` takes its files back; git leaves them.
- The ids of hidden refs and of alternates are not sent as `.have`. Failures do not name hidden refs.
- Output of hooks comes when they have ended, not line by line.
- Refused: signed pushes (not advertised), `receive.procReceiveRefs`, core.sharedRepository. `receive.autogc` starts nothing: run `gc --auto` in `post-receive`.
- Memory: a pack that is completed is held in memory, and objects that are being hashed are, eight at a time.

A program at the other end that is gone before it said anything (`no_contact` in `proto.blood`) is told as git does: its own complaint, when that begins with `fatal: `, `error: ` or `warning: `, then the words about access rights. Other complaints go in one line behind "the server hung up unexpectedly", which git does not say. `as_told` puts the path of the user for the one that the server was started with. What a server says on its error output is not shown when all goes well; git shows it.

`--upload-pack` and `--receive-pack` may be lines for the shell, so `--upload-pack "bgit upload-pack"` works for local folders.

## The http package
Checked on 27 Dec 2026: `package.lock` has six entries (http, http.tls, schedule, tls, tls.io, html), all from github.com/anomalyco/blood.git at commit 41b020de0f82;
that is `v0.0.24^{commit}` in /home/claude/src/blood-0.0.24, and `diff -r` of each folder in ~/.cache/blood/v1/pkgs with `pkg/` there finds no difference.
html has no grant.

## Tests
`bin/suite net [--quick]`; `blood test bgit.net` runs the property tests, `--engine native` those that need the host services.
`bin/suite push` runs git and bgit on two copies of a pair of repositories and compares exit code, output, refs, reflogs and configuration; `bin/suite http`
has logins, compression, settings and https with authorities made on the spot (`suite tool net-server`). NET_BIN=<program> runs both on another program.
`bin/suite serve [--quick] [wire|push|hidden|hostile|bitmaps|pairs|http|proxy]` tests the server packet by packet against git's, with secrets, with hostile input, and with git and bgit on both
sides over local processes and `git http-backend`; and proxies (`suite tool net-proxy`). BGIT names the program.
The tools are in suite/net_tools.blood: `net-httpd` is `git http-backend` on localhost, `net-broken` a `git-upload-pack` that cuts, flips or inserts bytes.

## for core
- `Url`, `anonymous` and `wildcard` matching of URLs are here; `bgit.config` could have `http.<url>.*` lookups (`http_values`).
- `Lock` that can be closed and held (`extra.blood: write_file`; bgit.refs has `Held` for the same reason).
- `create_file` with a mode and a flush, `remove_tree`, `peel` with the kind, `tag_target`.
- Links with names or targets that are not UTF-8: std 0.0.24 has only `symlinkat(str, str)`.
- A binary heap of commits by date is in log, negotiate and rev.
## for refs
- A reflog message per edit, so that a fetch is one transaction. A way to write `packed-refs` of a new repository (`refs.blood: write_packed`).
- `bundle unbundle` checks that everything the refs lead to is there before it keeps anything. git keeps a tag whose commit is in neither the bundle nor the repository, and says nothing.
