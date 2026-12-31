# Tests of gix-lock

The tests of the crate `gix-lock` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| src/acquire.rs | tests::add_lock_suffix_preserves_non_utf8_bytes | not applicable | about the type of a path in Rust. bgit keeps paths as bytes (`CONVENTIONS.md`) |
| src/acquire.rs | tests::add_lock_suffix_to_file_with_extension | translated | `suite/refstore` held: the lock of `config`, of `packed-refs` and of refs is the name and `.lock` |
| src/acquire.rs | tests::add_lock_suffix_to_file_without_extension | translated | `suite/refstore` held: the lock of `config`, of `packed-refs` and of refs is the name and `.lock` |
| src/acquire.rs | tests::permission_denied_preserves_the_io_source | translated | `suite/refstore` held: a folder that takes no file |
| src/acquire.rs | tests::resource_is_resolved_on_each_lock_attempt | translated | `suite/refstore` links |
| tests/lock/file.rs | acquire::lock_create_dir_write_commit | covered | `suite/refs` scenarios: create nested |
| tests/lock/file.rs | acquire::lock_following_symlinks_writes_their_target | translated | `suite/refstore` links |
| tests/lock/file.rs | acquire::lock_non_existing_dir_fails | translated | `suite/refstore` held: `config -f none/x` |
| tests/lock/file.rs | acquire::lock_permissions_can_be_adjusted_after_applying_the_umask | translated | `suite/refstore` refusals: bgit has no `core.sharedRepository` |
| tests/lock/file.rs | acquire::lock_write_drop | covered | `suite/refs` scenarios: all or none, locked; no lock is left behind |
| tests/lock/file.rs | acquire::resource_path_does_not_parse_the_lock_file_name | not applicable | a function that only the crate has: the path behind an open lock |
| tests/lock/file.rs | acquire::shared_permissions_reach_directories_created_by_files_and_markers | translated | `suite/refstore` refusals: bgit has no `core.sharedRepository` |
| tests/lock/file.rs | close::acquire_close_commit_to_existing_file | covered | `suite/refs` scenarios: update |
| tests/lock/file.rs | commit::failure_to_commit_does_return_a_registered_file | translated | `suite/refstore` folders: what is locked cannot take its place, and no lock stays |
| tests/lock/file.rs | commit::failure_to_commit_does_return_a_registered_marker | translated | `suite/refstore` folders: what is locked cannot take its place, and no lock stays |
| tests/lock/marker.rs | acquire::fail_mode_after_duration_fails_after_a_given_duration_or_more | translated | `suite/refstore` held: with and without a time to wait |
| tests/lock/marker.rs | acquire::fail_mode_immediately_produces_a_descriptive_error | translated | `suite/refstore` held: with and without a time to wait |
| tests/lock/marker.rs | commit::fails_for_ordinary_marker_that_was_never_writable | not applicable | the types of the crate: a marker that is no file has no commit |
| tests/lock/marker.rs | commit::failure_to_commit_does_return_a_registered_marker | translated | `suite/refstore` folders: what is locked cannot take its place, and no lock stays |

Where git and gitoxide differ, or git is no model:

- git makes the folders for the lock of a ref, but not for the file of `git config -f`.
- A lock that is a folder counts as held in both.
- With `HEAD.lock` or `packed-refs.lock` held, `reset --hard` and `gc` of bgit end with 128 where git ends with 1 and 0 (`refs/NOTES.md`).
