# Tests of gix-submodule

The tests of the crate `gix-submodule` of gitoxide, commit 5fde445, and where bgit has what they check. The words for the verdicts, and how to check this list: `README.md` in this folder.

| File | Test | Verdict | Case or reason |
|---|---|---|---|
| tests/file/baseline.rs | common_values_and_names_by_path | translated | `suite/submodule` settings: no settings, for names and paths |
| tests/file/mod.rs | append_submodule_overrides::last_of_multiple_values_wins | translated | `suite/submodule` settings: several in the configuration |
| tests/file/mod.rs | append_submodule_overrides::overrides_preserve_their_section_metadata | translated | `suite/submodule` settings: the messages about a value in the configuration name its place, and those about the file name that |
| tests/file/mod.rs | branch::valid | translated | `suite/submodule` settings: branch = ... |
| tests/file/mod.rs | branch::validate_upon_retrieval | translated | `suite/submodule` settings: branch = ... |
| tests/file/mod.rs | fetch_recurse::default | translated | `suite/submodule` settings: fetch with 'unset' |
| tests/file/mod.rs | fetch_recurse::valid | translated | `suite/submodule` settings: fetchRecurseSubmodules = ..., fetch with ... |
| tests/file/mod.rs | fetch_recurse::validate_upon_retrieval | translated | `suite/submodule` settings: fetchRecurseSubmodules = ..., fetch with ... |
| tests/file/mod.rs | ignore::default | translated | `suite/submodule` settings: the module without a value in status and diff |
| tests/file/mod.rs | ignore::valid | translated | `suite/submodule` settings: ignore = ... |
| tests/file/mod.rs | ignore::validate_upon_retrieval | translated | `suite/submodule` settings: ignore = ... |
| tests/file/mod.rs | is_active_platform::pathspecs_matter_even_if_they_do_not_match | translated | `suite/submodule` settings: a pattern, a pattern that excludes |
| tests/file/mod.rs | is_active_platform::submodules_with_active_config_are_considered_active_or_inactive | translated | `suite/submodule` settings: active |
| tests/file/mod.rs | is_active_platform::submodules_with_active_config_override_pathspecs | translated | `suite/submodule` settings: active over patterns |
| tests/file/mod.rs | is_active_platform::without_any_additional_settings_all_are_inactive_if_they_have_a_url | translated | `suite/submodule` settings: no settings |
| tests/file/mod.rs | is_active_platform::without_submodule_in_index | translated | `suite/submodule` settings: a file in its place |
| tests/file/mod.rs | legacy_names_can_be_used_for_lookup | translated | `suite/submodule` settings: old names, old names in both |
| tests/file/mod.rs | non_utf8_names_preserve_all_configuration_lookups | translated | `suite/submodule` settings: a name above ASCII |
| tests/file/mod.rs | path::missing_path_is_optional_but_remains_required_by_path | translated | `suite/submodule` settings: no path |
| tests/file/mod.rs | path::name_by_path_skips_missing_fields_but_propagates_invalid_ones | translated | `suite/submodule` settings: another with path ... |
| tests/file/mod.rs | path::optional_path_rejects_invalid_values | translated | `suite/submodule` settings: path ... |
| tests/file/mod.rs | path::valid | translated | `suite/submodule` settings: path ... |
| tests/file/mod.rs | path::validate_upon_retrieval | translated | `suite/submodule` settings: path ... |
| tests/file/mod.rs | rejects_settings_from_lines_git_rejects | translated | `suite/submodule` settings: lines, each also at the end of the file |
| tests/file/mod.rs | shallow | translated | `suite/submodule` settings: shallow; clone with shallow |
| tests/file/mod.rs | update::default | translated | `suite/submodule` settings: update without a value for it |
| tests/file/mod.rs | update::modules_command_is_authorized_by_unrelated_same_named_override | translated | `suite/submodule` settings: a command in the file |
| tests/file/mod.rs | update::valid | translated | `suite/submodule` settings: update = ... |
| tests/file/mod.rs | update::valid_in_overrides | translated | `suite/submodule` settings: a command in the configuration |
| tests/file/mod.rs | update::validate_upon_retrieval | translated | `suite/submodule` settings: update = ... |
| tests/file/mod.rs | url::valid | translated | `suite/submodule` settings: url ... |
| tests/file/mod.rs | url::validate_upon_retrieval | translated | `suite/submodule` settings: url ... |
