# gitoxide-cases Specification

## Purpose
Says how the tests of gitoxide are used to check bgit against git 2.98.0: which are taken, who decides what is right, how their origin is named, and when the work is finished.

## Requirements

### Requirement: Every test in scope has a verdict
The inventory SHALL list every test of the crates in scope at gitoxide commit 5fde445, each with one verdict: `covered`, `translate`, `translated` or `not applicable`. `covered` and `translated` MUST name the case of bgit; `not applicable` MUST give a reason.

#### Scenario: A test is missing from the inventory
- **WHEN** the check of the inventory runs for a crate and a test of that crate has no entry
- **THEN** the check fails and names the file and the test

#### Scenario: An entry without its place or reason
- **WHEN** an entry says `covered` or `translated` without a case, or `not applicable` without a reason
- **THEN** the check fails and names the entry

#### Scenario: An entry for a test that does not exist
- **WHEN** an entry names a test that the crate does not have at that commit
- **THEN** the check fails and names the entry

### Requirement: git decides what is right
The expected result of a translated case SHALL be what git 2.98.0 does with the same input. A result that only gitoxide gives MUST NOT be expected.

#### Scenario: gitoxide and git differ
- **WHEN** gitoxide's test expects something other than what git 2.98.0 does
- **THEN** the case expects git's result, and `NOTES.md` of the package names the difference

#### Scenario: git cannot show the behaviour
- **WHEN** no command of git 2.98.0 shows the behaviour and git's documentation does not settle it
- **THEN** the test is `not applicable`, with that reason

### Requirement: What bgit lacks is refused
A case that needs a function bgit does not have SHALL check that bgit refuses it with a message that begins with `unsupported:`. It MUST NOT be left out silently.

#### Scenario: A test of a missing function
- **WHEN** a translated case uses something that bgit does not support
- **THEN** bgit fails with `unsupported:`, and the inventory says that the case checks the refusal

### Requirement: Damaged input gives an error
For every translated case with damaged or incomplete data, bgit SHALL end with an error, never with a trap, an endless loop or a wrong result.

#### Scenario: An object that is cut short
- **WHEN** a case gives bgit an object whose data ends too early
- **THEN** bgit reports an error and changes nothing in the repository

### Requirement: The origin of a case is named
Files with cases taken from gitoxide SHALL name gitoxide, its licence and the crate and test files they follow. No case SHALL come from git's own tests.

#### Scenario: A reader looks for the origin
- **WHEN** someone opens a file with translated cases
- **THEN** its header names the crate and the files of gitoxide, and `THIRD-PARTY.md` lists the file

### Requirement: Finished means nothing is open
A crate SHALL count as finished only when its inventory passes the check, no entry says `translate`, and all its translated cases pass. The work is finished when this holds for every crate in scope.

#### Scenario: A translated case fails
- **WHEN** all tests of a crate are classified but one translated case fails
- **THEN** the crate is not finished
