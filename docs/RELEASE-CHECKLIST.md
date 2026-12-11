# Release checklist (v0.1.0)

Nothing here has been run against GitHub. Every step that pushes, creates a repository or publishes needs the owner's explicit go-ahead at the time. Replace `OWNER` and `REPO` (suggested: `founder-skills`).

## 1. Local checks (free, repeatable)

```bash
cd path/to/your/working/copy
git status --short                       # expect nothing tracked-and-modified
python3 scripts/sync-shared.py
python3 scripts/validate.py              # all 9 checks OK, private-terms list present
python3 -m unittest discover -s tests
git ls-files | grep -i -E '\.pdf$|VALIDATION-REPORT|context-packs/private|/raw/' || echo "none: good"
```

## 2. Decide what history to publish

The local history is a working log. It contains internal plan documents that mention the owner's other projects and local folder layout, and every commit carries the author name and email set in Git. Recommended: publish a single fresh commit and keep the working history local.

Internal documents to leave out of the public tree: `docs/PHASE-1-AUDIT.md`, `docs/BASELINE-2026-12-10.md`, `docs/EXECUTION_PLAN.md`, `docs/specs/`. Raw eval output is already git-ignored.

```bash
git checkout --orphan public           # keeps the current files staged
git rm -r -q -f docs/PHASE-1-AUDIT.md docs/BASELINE-2026-12-10.md docs/EXECUTION_PLAN.md docs/specs
git commit -m "Founder Skills v0.1.0"
git ls-files | wc -l                     # review the file list before going on
git log --format='%an <%ae>'             # the identity that will be public
git switch main                          # brings the removed docs back
```

To publish under a different identity, set it before that commit: `git -c user.name="NAME" -c user.email="ID+USERNAME@users.noreply.github.com" commit ...`.

## 3. Final scan of exactly what will be pushed

```bash
git switch public
python3 scripts/validate.py
git grep -n -I -i -E '/Users/|Desktop/|@gmail|@proton' -- ':!docs/RELEASE-CHECKLIST.md' || echo "none: good"
git switch main
```

## 4. Create the repository private first (needs approval)

```bash
gh repo create OWNER/REPO --private --description "Agent skills for AI-native founders: strategy, engineering, discovery, market, fundraising, GTM, operations" --disable-wiki
git remote add origin https://github.com/OWNER/REPO.git
git push -u origin public:main
git tag -a v0.1.0 public -m "v0.1.0"
git push origin v0.1.0
```

Review the repository on GitHub while it is private: README renders, LICENSE is detected as Apache-2.0, no internal docs.

## 5. Make it public and release (needs approval)

```bash
gh repo edit OWNER/REPO --visibility public --accept-visibility-change-consequences
gh api -X PUT repos/OWNER/REPO/private-vulnerability-reporting      # SECURITY.md relies on this
gh release create v0.1.0 --repo OWNER/REPO --title "v0.1.0" --notes-file CHANGELOG.md
```

## 6. After release

- Update `CHANGELOG.md`: give 0.1.0 its date, open a new `Unreleased` section.
- Later releases: commit on `public` (or cherry-pick from `main`), bump `VERSION`, tag, push, `gh release create`.

## Rollback

- Before step 5: `gh repo delete OWNER/REPO` removes the private repository (also needs approval).
- After step 5: anything public may already be copied. Revert with a new commit and rotate anything sensitive; deleting the repository does not recall clones.

## Plugin manifests

- Set the same version as `VERSION` in `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` and `gemini-extension.json`. Plugin users only receive an update when this version changes.
- Run `claude plugin validate .` and confirm it passes.
