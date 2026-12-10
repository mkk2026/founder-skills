# Versioning

The pack has one version, in `VERSION`, using semantic versioning `MAJOR.MINOR.PATCH`. All seven skills ship together.

| Change | Bump |
|---|---|
| Skill renamed or removed; operating-contract rule removed or loosened; evidence or risk classes changed; install paths or script options removed | MAJOR |
| New skill, reference, template, scenario or script option; contract rule added or tightened; description widened | MINOR |
| Wording fixes, clearer examples, bug fixes in scripts, narrower description to fix false activation | PATCH |

Before 1.0.0, minor versions may include breaking changes; the changelog says so.

`shared/operating-contract.md` carries its own version line. A contract change also bumps the pack version as above.

## Release steps

1. Move entries from `Unreleased` in `CHANGELOG.md` to a new version heading with the date.
2. Update `VERSION`.
3. Run the offline checks in `docs/TESTING.md`; all must pass.
4. Commit, tag `vX.Y.Z`. Publishing follows `docs/RELEASE-CHECKLIST.md` and needs the owner's approval.
