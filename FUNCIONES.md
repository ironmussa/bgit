# Funciones de la librería

Referencia: los comandos y paquetes de gitoxide (5fde445) más lo que Git usa a diario. Hecho = pasa sus pruebas contra Git. Las limitaciones de cada una están en `NOTES.md` de su paquete.

## Hecho
- [x] Objetos: leer y escribir commits, árboles, archivos y etiquetas; SHA-1 con detección de colisiones
- [x] Paquetes: leer, crear el índice (index-pack), verificar
- [x] Configuración: leer con includes, escribir
- [x] Referencias: leer, cambiar con transacciones, reflog, pack-refs
- [x] Índice: leer y escribir, add, rm, write-tree, read-tree, update-index (todas las opciones salvo las del monitor de archivos); índice partido en dos
- [x] commit, commit-tree, tag
- [x] Historia: log, rev-list, rev-parse, merge-base, describe
- [x] diff entre dos versiones, con renombres, parches y estadísticas
- [x] blame y annotate como los de git (líneas, formatos, cambios sin confirmar, -L, -w, --reverse, rangos, líneas movidas o copiadas con -M y -C, --ignore-rev, -S), status
- [x] Red: clone, fetch y ls-remote por carpeta local, SSH y HTTP

- [x] Cambiar de rama y archivos: checkout, switch, restore, reset, branch, worktree, sparse-checkout
- [x] diff del índice y de la carpeta de trabajo, con reglas por lenguaje, colores y diferencias por palabra
- [x] merge, cherry-pick, revert, rebase (también interactivo), rerere, stash, bisect
- [x] push; HTTPS y credenciales (HTTPS apagado por defecto: el cifrado de Blood no está auditado)
- [x] pathspec, check-ignore, check-attr, ls-files, clean, mailmap, filtros de contenido, hooks
- [x] log completo, show, shortlog, ls-tree, cat-file, notes
- [x] Submódulos
- [x] pack-objects, repack, prune, gc, multi-pack-index, unpack-objects
- [x] commit-graph (escribir y verificar), fsck, archive, apply, cherry, range-diff
- [x] init
- [x] status largo; commit completo (amend, rutas, plantillas, editor)
- [x] format-patch, mailinfo, mailsplit, am
- [x] remote, pull, FETCH_HEAD
- [x] bundle, clones superficiales (depth, deepen, unshallow)
- [x] mv (con submódulos y sparse-checkout); rm de un submódulo; add y rm con --sparse; add con -n, -v, -N, --chmod, --refresh, --renormalize y --pathspec-from-file; submodule summary y --depth
- [x] GIT_DIR, GIT_WORK_TREE, core.worktree, GIT_CEILING_DIRECTORIES, `--git-dir`, `--work-tree`, `--bare`; rev-parse casi completo; `@{upstream}`
- [x] grep (también con --recurse-submodules y con -P, como log); diff entre versiones con rutas, `A...B` y --merge-base; diff-tree de commits, whatchanged
- [x] Órdenes pequeñas de scripts: var, version, stripspace, column, interpret-trailers, name-rev, patch-id, hook, checkout-index, merge-index, merge-one-file, show-index, get-tar-commit-id, for-each-repo, maintenance run
- [x] Lado servidor: upload-pack y receive-pack; proxies http
- [x] merge con autostash, octopus, drivers y hooks; rebase con --rebase-merges y --update-refs, y por parches (--apply, --whitespace, -C, --ignore-whitespace, rebase.backend); merge -s subtree y -X subtree

- [x] Elegir cambios a mano: add -p, -i y -e; -p en checkout, restore, reset, stash y commit; commit --interactive (como librería: `bgit.choose`)
- [x] for-each-ref, branch y tag: todos los campos de --format (también en verify-tag y tag -v), --sort por cualquiera de ellos y por versión, filtros por historia, --column, colores y comillas para scripts
- [x] Firmas OpenPGP, SSH y X.509: commit -S, tag -s, verify-commit, verify-tag, log --show-signature, merge --verify-signatures, y -S en merge, cherry-pick, revert, rebase, am y pull

- [x] Bitmaps de paquetes (repack -b, repack.writeBitmaps, gc de un repositorio bare), repack --filter y --filter-to, index-pack --promisor; fetch-pack, send-pack, push --signed
- [x] Objetos sustituidos: replace (salvo --edit y --convert-graft-file), refs/replace en todas las órdenes; GIT_OBJECT_DIRECTORY y GIT_ALTERNATE_OBJECT_DIRECTORIES
- [x] Repositorios SHA-256 (`init --object-format=sha256`): trabajo local, paquetes, clone, fetch, push, servidor, `git bundle` y submódulos

## Falta
- [ ] Recibir push --signed (enviarlo ya funciona)
- [ ] gc y repack de clones parciales (clonar con --filter ya funciona); repack --max-pack-size
- [ ] Órdenes de `git help -a` que faltan: pack-redundant, bugreport, diagnose, filter-branch, quiltimport, send-email, imap-send
- [ ] reftable

- [ ] LFS propio, fsmonitor

## Rendimiento
`bin/bench guard` compara con git y gitoxide; `bench/baseline.json` guarda la última medida.
- [x] Casos para merge, switch, add, commit, repack, gc, archive, push, fetch, describe, for-each-ref, ls-files y diff
- [ ] Ventaja más clara al clonar, que hoy va a la par de gitoxide

## Fuera del plan
Interfaz interactiva de gitoxide (tix), corpus, autocompletado de la terminal, config-tree: no son parte de una librería de Git. Tampoco gui, gitk, citool, gitweb, instaweb, scalar, ni los puentes a otros sistemas (svn, p4, cvs, archimport).
