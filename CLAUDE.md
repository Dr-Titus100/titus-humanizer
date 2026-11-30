# Working on titus-humanizer

## Branches
- Push every change to the `dev` branch. Don't create a new branch for each change.
- Before you start, bring `dev` up to date with `main`.
- Never push to `main` directly. When the change is ready, open a pull request from `dev` to `main`. The repository owner reviews and merges every pull request.
- `main` is protected. GitHub blocks force pushes and deletion, and a pull request can merge only after `test (3.9)` and `test (3.13)` pass. If the pull request falls behind `main`, merge `main` into `dev` and push `dev`. Never force-push.
- The repository owner publishes releases.

## Writing
- Everything you write here follows the skill itself: no em dashes, no semicolons, no "not X, but Y" framing and no slogans. Run new text through `python3 skills/titus-humanizer/scripts/titus_tools.py score FILE`.

## Checks before you push
- `python3 -m unittest discover -s tests` (the suite also runs on Python 3.9 in CI)
- `python3 tests/update_expected.py --check`. When a script change is intended, run it without `--check`, review the diff and commit the stored output.
- Remove `__pycache__` folders before you commit.
- A change to the scoring script needs a CHANGELOG entry under "Unreleased", and the titus-web site pins each release by tag and checksum.
