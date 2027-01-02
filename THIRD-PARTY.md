# Notices of others

Parts of bgit follow the works below, or were made from their data. Whoever passes bgit on keeps these notices. bgit itself is under the licence in `LICENSE`,
except where a section says otherwise.

| Work | Licence | Our files |
|---|---|---|
| gitoxide | MIT (or Apache-2.0) | see section 1 |
| gix-imara-diff, from imara-diff | Apache-2.0 only | `diff/lines.blood`, and inputs of `suite/hunks.blood` |
| histogram diff of JGit, and of git after it | Eclipse Distribution License 1.0 (BSD, three clauses) | `diff/unique.blood`, function `rarest` |
| sha1dc 0.1.5 | MIT (or Apache-2.0) | `core/sha.blood`, `gen/` |
| Unicode character database | Unicode License v3 | `pretty/width_tables.blood`, `perl/tables.blood` |
| Rust standard library | MIT (or Apache-2.0) | `log/log.blood`; see section 6 |
| Blood 0.0.24, its skill for agents | MIT | `.claude/skills/blood/`, with its `LICENSE`; not part of the program |

## 1. gitoxide

gitoxide contributors (Sebastian Thiel and others; gix-blame: Christoph Rüßler and Sebastian Thiel), https://github.com/GitoxideLabs/gitoxide, commit 5fde445. Used under MIT.
The files translate it, or were written anew after a file of it:

| Our file | gitoxide |
|---|---|
| `core/delta` | gix-pack |
| `blame/git`, `blame/versions`, `blame/hunks`, `blame/trees` | gix-blame, gix-diff |
| `log/log` | gitoxide-core |
| `indexpack/main` | gix-pack |
| `diff/rename` | gix-diff |
| `merge/file`, `merge/collect`, `merge/entries`, `merge/moves`, `merge/renames`, and what `merge/NOTES.md` names | gix-merge, gix-diff |
| `refs/edit` | gix-ref (`src/store/file/transaction/prepare.rs`, `commit.rs`) |
| `net/negotiate` | gix-negotiate, gix-protocol |
| `rev/bases` | gix-revision (`merge_base`) |
| `rev/describe` | gix-revision (`describe.rs`) |
| `pretty/parse` | gix-date (time zones) |
| `suite/objects`, whose inputs follow its tests | gix-object (`tests/object/`, `tests/fixtures/`, and the tests in `src/`) |
| `suite/graph_damage`, the same way | gix-commitgraph (`tests/commitgraph/`, `tests/fixtures/`, and the tests in `src/`), gix-chunk (`tests/decode.rs`), gix-shallow (`tests/shallow.rs`) |
| `core/core_tests`, the search among ids | gix-commitgraph (`tests/commitgraph/access.rs`) |
| `suite/fsck`, function `sieved` | gix-fsck (`tests/connectivity/`, `tests/fixtures/`) |
| `suite/configfile`, whose inputs follow their tests; `config/values_tests`, `config/include_tests` and `pretty/color_tests` too | gix-config (`tests/`, and the tests in `src/`), gix-config-value (`tests/value/`) |
| `suite/names`, whose inputs follow their tests; `core/core_tests`, `refs/refs_tests` and `write/write_tests` in part | gix-hash (`tests/hash/`), gix-validate (`tests/validate/`), gix-actor (`tests/actor/`, `src/signature/decode.rs`) |
| `suite/packs`, `suite/packs_more`, whose inputs follow their tests | gix-pack (`tests/pack/`, and the tests in `src/`), gix-bitmap (`tests/bitmap.rs`) |
| `suite/stores`, whose inputs follow its tests | gix-odb (`tests/`) |
| `suite/refstore`, whose inputs follow their tests | gix-lock (`tests/lock/`), gix-ref (`tests/refs/`, `src/store/`) |
| `suite/urls`, whose inputs follow its tests | gix-url (`tests/url/`, and the tests in `src/`) |
| `suite/refspecs`, whose inputs follow its tests | gix-refspec (`tests/refspec/`) |
| `suite/dates`, whose inputs follow its tests | gix-date (`tests/time/`) |
| `suite/revisions`, whose inputs follow their tests | gix-revision (`tests/revision/`, `tests/fixtures/`), gix-traverse (`tests/traverse/`, `tests/fixtures/`, and the tests in `src/`) |
| `suite/patterns`, whose inputs follow their tests | gix-glob, gix-ignore, gix-attributes, gix-pathspec (`tests/` with their fixtures), gix-quote (`tests/quote.rs`) |
| `suite/people`, `suite/modules`, `suite/note_trees`, whose inputs follow their tests | gix-mailmap (`tests/`), gix-submodule (`tests/file/`), gix-note (`tests/note.rs`), with their fixtures |
| `suite/places`, `suite/walks`, whose inputs follow their tests | gix-discover (`tests/discover/`, `tests/isolated.rs`, `src/upwards/types.rs`), gix-dir (`tests/dir/`, `tests/dir_cwd.rs`), with their fixtures |
| `suite/origins`, `suite/contents`, `suite/hunks`, whose inputs follow their tests | gix-diff (`tests/diff/`, `tests/fixtures/`, and the tests in `src/`), gix-imara-diff (`tests/integration/`, `tests/fixtures/`, and the tests in `src/`) |
| `suite/merge_shapes`, `suite/merge_objects`, whose inputs follow its tests; the histories of its fixtures are written down there in a shorter form | gix-merge (`tests/merge/` with its fixtures, `src/tree/function/`) |
| `suite/blamed`, whose inputs follow its tests | gix-blame (`tests/blame.rs`, `tests/fixtures/`, and the tests in `src/`) |
| `suite/changed`, `suite/filtered`, whose inputs follow their tests | gix-status (`tests/status/`), gix-filter (`tests/filter/`), with their fixtures, gix-encoding (`tests/encoding/git_baseline.rs`, `tests/fixtures/git-baseline.sh`) |
| `suite/worktree_trees`, `suite/worktree_state`, `suite/worktree_rules`, whose inputs follow their tests; what the fixtures do is written down there in a shorter form | gix-worktree (`tests/worktree/` with its fixtures), gix-worktree-state (`tests/worktree-state/`) |
| `suite/archive_filters`, whose inputs follow their tests | gix-worktree-stream (`tests/stream.rs`), gix-archive (`tests/archive.rs`), with their fixtures |
| `suite/cleaned`, `suite/rooms`, `suite/rooms_restore`, `suite/rooms_tree`, `suite/rooms_module`, `suite/rooms_remote`, whose inputs follow its tests; what the fixtures do is written down there in a shorter form | gix (`tests/gix/` with its fixtures) |
| `suite/index_shapes`, `suite/index_kept`, whose inputs follow its tests | gix-index (`tests/index/`, `tests/fixtures/`, and the tests in `src/`) |
| `write/write_tests`, from "numbers of paths at the edges of a byte" on | gix-index (the tests in `src/`, `tests/index/entry/`) |
| `net/net_tests` credential tests, `suite/credential` protocol section, whose inputs follow their tests | gix-credentials (`tests/`) |

The `NOTES.md` of a package says which file follows which. Who writes another one adds it here.

    Permission is hereby granted, free of charge, to any person obtaining a copy
    of this software and associated documentation files (the "Software"), to deal
    in the Software without restriction, including without limitation the rights
    to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
    copies of the Software, and to permit persons to whom the Software is
    furnished to do so, subject to the following conditions:

    The above copyright notice and this permission notice shall be included in all
    copies or substantial portions of the Software.

    THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
    IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
    FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
    AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
    LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
    OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
    SOFTWARE.

## 2. gix-imara-diff

https://github.com/GitoxideLabs/gitoxide, folder `gix-imara-diff`, commit 5fde445, by Pascal Kuthe <pascalkuthe@pm.me> and Sebastian Thiel <sebastian.thiel@icloud.com>.
It is a copy of imara-diff by Pascal Kuthe, https://github.com/pascalkuthe/imara-diff, commit 32d1e45d3df061e6ccba6db7fdce92db29e345d8, changed for gitoxide; its files say so:
"Modified for gitoxide from the upstream imara-diff crate". It names no other owner of copyright and has no NOTICE file. Its licence is Apache-2.0 alone, not MIT.

`diff/lines.blood` translates its Myers search, the preparation for it (`myers/preprocess.rs`, `myers/middle_snake.rs`) and the sliding of hunks (`postprocess.rs`, `slider_heuristic.rs`) from Rust into
Blood and was changed: it compares many versions of a file one after the other, and with `Rules.Git` it chooses as git does. That file, changes included, is under Apache-2.0, whose text follows. The rest of bgit is not.

                                  Apache License
                            Version 2.0, January 2004
                         http://www.apache.org/licenses/

    TERMS AND CONDITIONS FOR USE, REPRODUCTION, AND DISTRIBUTION

    1. Definitions.

       "License" shall mean the terms and conditions for use, reproduction,
       and distribution as defined by Sections 1 through 9 of this document.

       "Licensor" shall mean the copyright owner or entity authorized by
       the copyright owner that is granting the License.

       "Legal Entity" shall mean the union of the acting entity and all
       other entities that control, are controlled by, or are under common
       control with that entity. For the purposes of this definition,
       "control" means (i) the power, direct or indirect, to cause the
       direction or management of such entity, whether by contract or
       otherwise, or (ii) ownership of fifty percent (50%) or more of the
       outstanding shares, or (iii) beneficial ownership of such entity.

       "You" (or "Your") shall mean an individual or Legal Entity
       exercising permissions granted by this License.

       "Source" form shall mean the preferred form for making modifications,
       including but not limited to software source code, documentation
       source, and configuration files.

       "Object" form shall mean any form resulting from mechanical
       transformation or translation of a Source form, including but
       not limited to compiled object code, generated documentation,
       and conversions to other media types.

       "Work" shall mean the work of authorship, whether in Source or
       Object form, made available under the License, as indicated by a
       copyright notice that is included in or attached to the work
       (an example is provided in the Appendix below).

       "Derivative Works" shall mean any work, whether in Source or Object
       form, that is based on (or derived from) the Work and for which the
       editorial revisions, annotations, elaborations, or other modifications
       represent, as a whole, an original work of authorship. For the purposes
       of this License, Derivative Works shall not include works that remain
       separable from, or merely link (or bind by name) to the interfaces of,
       the Work and Derivative Works thereof.

       "Contribution" shall mean any work of authorship, including
       the original version of the Work and any modifications or additions
       to that Work or Derivative Works thereof, that is intentionally
       submitted to Licensor for inclusion in the Work by the copyright owner
       or by an individual or Legal Entity authorized to submit on behalf of
       the copyright owner. For the purposes of this definition, "submitted"
       means any form of electronic, verbal, or written communication sent
       to the Licensor or its representatives, including but not limited to
       communication on electronic mailing lists, source code control systems,
       and issue tracking systems that are managed by, or on behalf of, the
       Licensor for the purpose of discussing and improving the Work, but
       excluding communication that is conspicuously marked or otherwise
       designated in writing by the copyright owner as "Not a Contribution."

       "Contributor" shall mean Licensor and any individual or Legal Entity
       on behalf of whom a Contribution has been received by Licensor and
       subsequently incorporated within the Work.

    2. Grant of Copyright License. Subject to the terms and conditions of
       this License, each Contributor hereby grants to You a perpetual,
       worldwide, non-exclusive, no-charge, royalty-free, irrevocable
       copyright license to reproduce, prepare Derivative Works of,
       publicly display, publicly perform, sublicense, and distribute the
       Work and such Derivative Works in Source or Object form.

    3. Grant of Patent License. Subject to the terms and conditions of
       this License, each Contributor hereby grants to You a perpetual,
       worldwide, non-exclusive, no-charge, royalty-free, irrevocable
       (except as stated in this section) patent license to make, have made,
       use, offer to sell, sell, import, and otherwise transfer the Work,
       where such license applies only to those patent claims licensable
       by such Contributor that are necessarily infringed by their
       Contribution(s) alone or by combination of their Contribution(s)
       with the Work to which such Contribution(s) was submitted. If You
       institute patent litigation against any entity (including a
       cross-claim or counterclaim in a lawsuit) alleging that the Work
       or a Contribution incorporated within the Work constitutes direct
       or contributory patent infringement, then any patent licenses
       granted to You under this License for that Work shall terminate
       as of the date such litigation is filed.

    4. Redistribution. You may reproduce and distribute copies of the
       Work or Derivative Works thereof in any medium, with or without
       modifications, and in Source or Object form, provided that You
       meet the following conditions:

       (a) You must give any other recipients of the Work or
           Derivative Works a copy of this License; and

       (b) You must cause any modified files to carry prominent notices
           stating that You changed the files; and

       (c) You must retain, in the Source form of any Derivative Works
           that You distribute, all copyright, patent, trademark, and
           attribution notices from the Source form of the Work,
           excluding those notices that do not pertain to any part of
           the Derivative Works; and

       (d) If the Work includes a "NOTICE" text file as part of its
           distribution, then any Derivative Works that You distribute must
           include a readable copy of the attribution notices contained
           within such NOTICE file, excluding those notices that do not
           pertain to any part of the Derivative Works, in at least one
           of the following places: within a NOTICE text file distributed
           as part of the Derivative Works; within the Source form or
           documentation, if provided along with the Derivative Works; or,
           within a display generated by the Derivative Works, if and
           wherever such third-party notices normally appear. The contents
           of the NOTICE file are for informational purposes only and
           do not modify the License. You may add Your own attribution
           notices within Derivative Works that You distribute, alongside
           or as an addendum to the NOTICE text from the Work, provided
           that such additional attribution notices cannot be construed
           as modifying the License.

       You may add Your own copyright statement to Your modifications and
       may provide additional or different license terms and conditions
       for use, reproduction, or distribution of Your modifications, or
       for any such Derivative Works as a whole, provided Your use,
       reproduction, and distribution of the Work otherwise complies with
       the conditions stated in this License.

    5. Submission of Contributions. Unless You explicitly state otherwise,
       any Contribution intentionally submitted for inclusion in the Work
       by You to the Licensor shall be under the terms and conditions of
       this License, without any additional terms or conditions.
       Notwithstanding the above, nothing herein shall supersede or modify
       the terms of any separate license agreement you may have executed
       with Licensor regarding such Contributions.

    6. Trademarks. This License does not grant permission to use the trade
       names, trademarks, service marks, or product names of the Licensor,
       except as required for reasonable and customary use in describing the
       origin of the Work and reproducing the content of the NOTICE file.

    7. Disclaimer of Warranty. Unless required by applicable law or
       agreed to in writing, Licensor provides the Work (and each
       Contributor provides its Contributions) on an "AS IS" BASIS,
       WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or
       implied, including, without limitation, any warranties or conditions
       of TITLE, NON-INFRINGEMENT, MERCHANTABILITY, or FITNESS FOR A
       PARTICULAR PURPOSE. You are solely responsible for determining the
       appropriateness of using or redistributing the Work and assume any
       risks associated with Your exercise of permissions under this License.

    8. Limitation of Liability. In no event and under no legal theory,
       whether in tort (including negligence), contract, or otherwise,
       unless required by applicable law (such as deliberate and grossly
       negligent acts) or agreed to in writing, shall any Contributor be
       liable to You for damages, including any direct, indirect, special,
       incidental, or consequential damages of any character arising as a
       result of this License or out of the use or inability to use the
       Work (including but not limited to damages for loss of goodwill,
       work stoppage, computer failure or malfunction, or any and all
       other commercial damages or losses), even if such Contributor
       has been advised of the possibility of such damages.

    9. Accepting Warranty or Additional Liability. While redistributing
       the Work or Derivative Works thereof, You may choose to offer,
       and charge a fee for, acceptance of support, warranty, indemnity,
       or other liability obligations and/or rights consistent with this
       License. However, in accepting such obligations, You may act only
       on Your own behalf and on Your sole responsibility, not on behalf
       of any other Contributor, and only if You agree to indemnify,
       defend, and hold each Contributor harmless for any liability
       incurred by, or claims asserted against, such Contributor by reason
       of your accepting any such warranty or additional liability.

    END OF TERMS AND CONDITIONS

    APPENDIX: How to apply the Apache License to your work.

       To apply the Apache License to your work, attach the following
       boilerplate notice, with the fields enclosed by brackets "[]"
       replaced with your own identifying information. (Don't include
       the brackets!)  The text should be enclosed in the appropriate
       comment syntax for the file format. We also recommend that a
       file or class name and description of purpose be included on the
       same "printed page" as the copyright notice for easier
       identification within third-party archives.

    Copyright [yyyy] [name of copyright owner]

    Licensed under the Apache License, Version 2.0 (the "License");
    you may not use this file except in compliance with the License.
    You may obtain a copy of the License at

    	http://www.apache.org/licenses/LICENSE-2.0

    Unless required by applicable law or agreed to in writing, software
    distributed under the License is distributed on an "AS IS" BASIS,
    WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
    See the License for the specific language governing permissions and
    limitations under the License.

## 3. sha1dc

https://crates.io/crates/sha1dc, version 0.1.5, used under MIT. `core/sha.blood` and what makes it in `gen/` have its rules and vectors for the detection of collisions.

    Copyright (c) 2017 Marc Stevens (Cryptology Group, Centrum Wiskunde & Informatica)
    Copyright (c) 2017 Dan Shumow (Microsoft Research)

    Copyright (c) 2026 Sam Reis

    Permission is hereby granted, free of charge, to any
    person obtaining a copy of this software and associated
    documentation files (the "Software"), to deal in the
    Software without restriction, including without
    limitation the rights to use, copy, modify, merge,
    publish, distribute, sublicense, and/or sell copies of
    the Software, and to permit persons to whom the Software
    is furnished to do so, subject to the following
    conditions:

    The above copyright notice and this permission notice
    shall be included in all copies or substantial portions
    of the Software.

    THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF
    ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED
    TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A
    PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT
    SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY
    CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION
    OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR
    IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
    DEALINGS IN THE SOFTWARE.

## 4. Unicode data

The tables in `pretty/width_tables.blood` and `perl/tables.blood` were made from the Unicode character database, version 15.1.

    UNICODE LICENSE V3

    COPYRIGHT AND PERMISSION NOTICE

    Copyright © 1991-2026 Unicode, Inc.

    NOTICE TO USER: Carefully read the following legal agreement. BY
    DOWNLOADING, INSTALLING, COPYING OR OTHERWISE USING DATA FILES, AND/OR
    SOFTWARE, YOU UNEQUIVOCALLY ACCEPT, AND AGREE TO BE BOUND BY, ALL OF THE
    TERMS AND CONDITIONS OF THIS AGREEMENT. IF YOU DO NOT AGREE, DO NOT
    DOWNLOAD, INSTALL, COPY, DISTRIBUTE OR USE THE DATA FILES OR SOFTWARE.

    Permission is hereby granted, free of charge, to any person obtaining a
    copy of data files and any associated documentation (the "Data Files") or
    software and any associated documentation (the "Software") to deal in the
    Data Files or Software without restriction, including without limitation
    the rights to use, copy, modify, merge, publish, distribute, and/or sell
    copies of the Data Files or Software, and to permit persons to whom the
    Data Files or Software are furnished to do so, provided that either (a)
    this copyright and permission notice appear with all copies of the Data
    Files or Software, or (b) this copyright and permission notice appear in
    associated Documentation.

    THE DATA FILES AND SOFTWARE ARE PROVIDED "AS IS", WITHOUT WARRANTY OF ANY
    KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
    MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT OF
    THIRD PARTY RIGHTS.

    IN NO EVENT SHALL THE COPYRIGHT HOLDER OR HOLDERS INCLUDED IN THIS NOTICE
    BE LIABLE FOR ANY CLAIM, OR ANY SPECIAL INDIRECT OR CONSEQUENTIAL DAMAGES,
    OR ANY DAMAGES WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS,
    WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION,
    ARISING OUT OF OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THE DATA
    FILES OR SOFTWARE.

    Except as contained in this notice, the name of a copyright holder shall
    not be used in advertising or otherwise to promote the sale, use or other
    dealings in these Data Files or Software without prior written
    authorization of the copyright holder.

## 5. Histogram diff

The function `rarest` in `diff/unique.blood`, which chooses where histogram diff splits a text, follows the method of JGit's `HistogramDiff` (https://www.eclipse.org/jgit/), as git has it too.
Both are under the Eclipse Distribution License 1.0. The rest of the file is under the licence of bgit.

    Copyright (C) 2010, Google Inc.
    and other copyright owners as documented in JGit's IP log.

    Redistribution and use in source and binary forms, with or
    without modification, are permitted provided that the following
    conditions are met:

    - Redistributions of source code must retain the above copyright
      notice, this list of conditions and the following disclaimer.

    - Redistributions in binary form must reproduce the above
      copyright notice, this list of conditions and the following
      disclaimer in the documentation and/or other materials provided
      with the distribution.

    - Neither the name of the Eclipse Foundation, Inc. nor the
      names of its contributors may be used to endorse or promote
      products derived from this software without specific prior
      written permission.

    THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND
    CONTRIBUTORS "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES,
    INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES
    OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
    ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR
    CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
    SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT
    NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
    LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
    CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT,
    STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
    ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF
    ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

## 6. Rust standard library

The Rust Project contributors, https://github.com/rust-lang/rust. Used under MIT; the text of the licence is that in section 1.
The heap in `log/log.blood` takes equal elements in the order in which `std::collections::BinaryHeap` does, as the results of gitoxide depend on it.
