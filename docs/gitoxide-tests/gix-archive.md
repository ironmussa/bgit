# Tests of gix-archive

The tests of the crate `gix-archive` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

`filters` is the section of `suite/archive` in `suite/archive_filters.blood`; the section `names` has the archives themselves.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| tests/archive.rs | from_tree::basic_usage_internal | not applicable | a format of gitoxide's own, only between two of its functions |
| tests/archive.rs | from_tree::basic_usage_tar | translated | `suite/archive` filters: no filter, and the others, byte for byte with `--prefix` and `--add-file` |
| tests/archive.rs | from_tree::basic_usage_tar_gz | translated | `suite/archive` filters: filtered tgz |
| tests/archive.rs | from_tree::basic_usage_zip | translated | `suite/archive` filters: filtered zip, files from outside zip |
