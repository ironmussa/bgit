# Spec Delta

## Purpose

Says what bgit does with each option and subcommand that git 2.98.0 names for a command that bgit has: either git's result, or a refusal that tells the user plainly that bgit lacks it.

## ADDED Requirements

### Requirement: An option of git is never unknown
For every command that bgit has, each option and subcommand that git 2.98.0 names for it SHALL either work or be refused with a message that begins with `unsupported:`. bgit MUST NOT answer that git has no such option.

#### Scenario: An option that bgit lacks
- **WHEN** a command gets an option that git has and bgit lacks
- **THEN** bgit ends with code 128 and `unsupported:`, and changes nothing

#### Scenario: A word that git does not know either
- **WHEN** a command gets an option that git does not have
- **THEN** bgit answers as git does, with code 129

#### Scenario: A new git names a new option
- **WHEN** the comparison runs with a git that names an option bgit does not know
- **THEN** the comparison fails and names the command and the option

### Requirement: An option that works gives git's result
An option that bgit takes SHALL give the output, the code and the repository that git 2.98.0 gives. An option that has no effect in bgit MUST be taken only when git's result is the same with and without it.

#### Scenario: An option is added
- **WHEN** an option that was refused begins to work
- **THEN** a case in the suites compares it with git, alone and with the options it is often used with

### Requirement: Opposites and shortened names
Where git has an opposite `--no-X` of an option that bgit takes, or takes a shortened name for it, bgit SHALL do so too, or refuse with `unsupported:`.

#### Scenario: An opposite after the option
- **WHEN** a command gets `--X` and then `--no-X`
- **THEN** the result is git's, also where a setting asks for X

#### Scenario: A shortened name that fits several options
- **WHEN** a shortened name fits more than one option of git
- **THEN** bgit refuses it, and does not choose one without a word, even if it has only one of them itself

### Requirement: No write that leaves a repository incomplete
bgit SHALL refuse to write objects in a repository with `extensions.compatObjectFormat`, as long as it does not write both names of each object.

#### Scenario: Adding a file with two object formats
- **WHEN** `add` or `commit` runs in a repository whose `extensions.compatObjectFormat` is set
- **THEN** it ends with `unsupported:` and no object, index or ref has changed

### Requirement: Subcommands of config
`config` SHALL take `list`, `get`, `set`, `unset`, `rename-section`, `remove-section` and `edit` with the options that git gives each of them, beside the older options.

#### Scenario: Reading and writing a value
- **WHEN** `config set a.b c` runs and then `config get a.b`
- **THEN** the file, the output and the codes are those of git

#### Scenario: A value that is not there
- **WHEN** `config get` or `config unset` names a value that is not set
- **THEN** the code is git's for that subcommand

### Requirement: Clone with settings, templates and borrowed objects
`clone` SHALL follow `-c`, the settings `clone.*`, templates, `--shared`, `--reference` and `--dissociate` as git does.

#### Scenario: A setting counts for the clone itself
- **WHEN** `clone -c KEY=VALUE` names a setting that changes how files are written or refs are fetched
- **THEN** it counts during this clone, and stands in the configuration of the new repository

#### Scenario: A template with hooks
- **WHEN** a template folder is named for `clone` or `init`
- **THEN** its files are in the new git dir with git's permissions, and hooks in it run exactly when git runs them

#### Scenario: A clone that fails
- **WHEN** a clone with any of these options fails
- **THEN** what is left behind is what git leaves, and the repository that was borrowed from is unchanged
