# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.6.0] - 2026-12-08

### Added
- `deploy --diff` shows how each file to upload differs from its copy on PythonAnywhere, as a unified diff, e.g. `deploy --dry-run --diff` to see what a dry run's unexpected changes are. `--diff PATHS` (comma-separated files, directories or patterns) diffs only those. Files new to PythonAnywhere show as all additions; binary files get one line. Without `--dry-run`, it shows the diffs, then deploys.
- Shell completion for bash, zsh and fish, with a bash script for completing `uv run padeploy`.

## [0.5.1] - 2026-11-09

### Added
- `deploy --diff` shows how each file to upload differs from its copy on PythonAnywhere, as a unified diff, e.g. `deploy --dry-run --diff` to see what a dry run's unexpected changes are. `--diff PATHS` (comma-separated files, directories or patterns) diffs only those. Files new to PythonAnywhere show as all additions; binary files get one line. Without `--dry-run`, it shows the diffs, then deploys.
- Shell completion for bash, zsh and fish now offers the project's group names after `--with` and `--only`, the framework's included. The README's "Shell completion" section covers setup, including a bash script for completing `uv run padeploy`.

## [0.5.1] - 2026-11-09

### Changed
- `deploy` uploads files in parallel, up to 8 at a time, so small files upload alongside a large one instead of waiting for it. PythonAnywhere allows 40 uploads a minute; past that, `deploy` waits as before, with one warning per wait. Ctrl-C stops uploads, and `--verify`'s downloads, straight away, even mid-wait.
- In a terminal, `deploy` prints the file tree first with each file `pending`, then marks each `OK` or `FAIL` as it finishes, for uploads and deletes; the errors follow the tree. When output isn't a terminal, e.g. in CI, or the tree is taller than the screen, it prints each result in tree order, as before.

## [0.5.0] - 2026-11-06

### Added
- `deploy` skips files unchanged since the last deploy. It keeps each deployed file's sha256 in `.padeploy-manifest.json` in `REMOTE_DIR`. `--all-files` uploads every selected file anyway. `deploy` still reloads when nothing changed, so running it again retries a failed reload. With `API_TOKEN` set, `--dry-run` reads the manifest too, so it lists only the files a deploy would upload. pyproject.toml and uv.lock now upload only when they change, so the `uv sync` warning no longer appears on every full deploy.
- `deploy --verify` compares the selected files with their copies on PythonAnywhere and uploads those that differ, whatever the manifest says, e.g. after editing files there. Files changed or missing on PythonAnywhere since the last deploy are marked in the list. It records the server copies' hashes in the manifest, so on a site deployed before 0.5.0 it uploads only the files that differ. With `API_TOKEN` set, `--dry-run --verify` lists them too. It can't be combined with `--all-files`.
- `deploy --delete` deletes files from PythonAnywhere that an earlier deploy uploaded and that you've since deleted locally. It follows the selection's patterns, so `--code` never deletes static files, but not `--changes`, `--staged` or `--since`. It never deletes files in opt-in groups, which are often untracked or gitignored, like a database. `--delete PATHS` (comma-separated, repeatable) deletes exactly the files named, whatever the manifest, groups or selection say. `deploy` lists the files and asks before deleting any (`-y`/`--yes` skips this, and is needed to delete without a terminal, e.g. in CI), and copies each one to `BACKUP_DIR` first. Deletes run only after every upload succeeds, and `--dry-run` lists them.
- `deploy` lists files as a tree, directories first, like an IDE's project view, in dry runs, uploads and deletes. A directory holding only one directory shares its line with it (`src/padeploy/`). Uploads and deletes print `OK` or `FAIL` after each file's name.
- `BACKUP_DIR` config key: where `deploy --delete` keeps copies of deleted files, one folder per deploy. Default `deleted_from_pa` in the project; padeploy keeps it out of git with a `.gitignore` inside it.

## [0.4.0] - 2026-10-31

### Added
- `padeploy expiry` shows when the web app expires and how long is left, assuming it stops at 00:00 UTC on the expiry date. It exits non-zero if that's within a week, or past. `deploy` (also `--dry-run`), `reload` and `traffic` warn when it's that close.
- `FRAMEWORK` config key: `flask` (the default, unchanged behaviour) or `django`. Django leaves out every `tests/` directory and `tests.py`, and its `assets` group is every `static/` directory. Its `migrations` group, every `migrations/*.py` file, is opt-in: `--with migrations` uploads it. `deploy` warns when a Django deploy uploads migrations or static files, which need `python manage.py migrate` or `collectstatic` run on PythonAnywhere, and, with `--changes`, `--staged` or `--since`, when a migration changed, or is new and untracked, but isn't being uploaded.

## [0.3.0] - 2026-10-16

### Added
- `padeploy traffic` summarizes web app's access log/s, counting your requests separately. Your IPs come from `config --my-ip`/`MY_IP` or detected via ipify.org; networks work too, and an IPv6 address counts its whole /64. Options: `--my-ip`, `--all`, `--since DATE`, `--until DATE`, `--month [MONTH]`, `--year [YEAR]`, `--detail`, `--top N` (`false` for no limit).
- `MY_IP` config key, from the environment (`PADEPLOY_MY_IP`) or `.padeploy_secrets.toml` only.

## [0.2.1] - 2026-10-06

### Fixed
- `--changes`, `--staged` and `--since` no longer upload files removed from git with `git rm --cached` but kept on disk.
- `deploy` warns about `INCLUDE` and `--include` patterns that match no tracked file, and about untracked files they match (unless gitignored, excluded or in an opt-in group). These files were skipped silently.

## [0.2.0] - 2026-10-05

### Added
- `padeploy deploy` uploads the project's git-tracked files to `REMOTE_DIR` and reloads the web app, exiting non-zero without reloading if any upload fails. Options: `--changes`, `--staged`, `--since COMMIT`, `--with GROUP`, `--only GROUP`, `--code`, `--include`/`--exclude` (comma-separated, repeatable), `--dry-run`, `--no-reload`.
- `INCLUDE`, `EXCLUDE` and `GROUPS` now work. Opt-in groups (`default = false`) can hold untracked files; .gitignored ones must be named exactly, without wildcards.
- Patterns can be absolute paths inside the project.
- `.padeploy_secrets.toml` is excluded by default.
- `deploy` and `reload` ask for `API_TOKEN` when it isn't set and they're run in a terminal.
- `deploy` warns that `uv sync` may be needed on the server after uploading `pyproject.toml` or `uv.lock`.

### Changed
- Patterns in `INCLUDE`, `EXCLUDE` and `GROUPS` are checked when config loads: empty ones, ones containing `..`, and ones outside the project are errors.

## [0.1.0] - 2026-10-03

### Added
- Config keys `USER`/`REMOTE_DIR` (required), `DOMAIN`, `HOST`, `LOG_LEVEL`, `INCLUDE`, `EXCLUDE`, and `GROUPS`, read from the environment (as `PADEPLOY_<NAME>`), then a `.padeploy_secrets.toml` file next to pyproject.toml, then `[tool.padeploy]` in pyproject.toml. In the environment, lists and tables are TOML values, e.g. `PADEPLOY_EXCLUDE='["scripts/"]'`.
- API token as the `API_TOKEN` config key, from the environment (`PADEPLOY_API_TOKEN`) or `.padeploy_secrets.toml` only.
- Click CLI; `padeploy reload` reloads the web app, exiting non-zero on failure. PythonAnywhere's missing-CNAME response is reported as a warning. Rate-limited (429) requests are retried with backoff.
- `-v`/`--verbose` shows debug output, e.g. each rate-limit retry.

## [0.0.2] - 2026-10-02

### Fixed
- Dated the 0.0.1 changelog entry. No other changes; testing dev → publish workflow.

## [0.0.1] - 2026-10-02

### Added
- Project setup: packaging with uv, CI (ruff, pytest), PyPI release workflow.
