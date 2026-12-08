# Release process

We use [Semantic Versioning](https://semver.org/): `MAJOR.MINOR.PATCH`.
While the project is `0.x`, a `MINOR` bump may include breaking changes; we say
so in the changelog.

| Change | Bump |
|---|---|
| New command, option, role or obligation set | MINOR |
| Bug fix, wording fix, source correction | PATCH |
| Removal or incompatible output change | MINOR (pre-1.0), MAJOR (1.0+) |

## Checklist

1. All task cards for the release are `[review]` or `[done]`.
2. Human content review is signed where required.
3. `CHANGELOG.md` has the new version with the date and grouped entries.
4. `.venv/bin/ruff check src tests`, `ruff format --check`, `mypy --strict src`
   and `PYTHONPATH=src .venv/bin/pytest` pass on `main` (or on the release PR).
5. Open a release PR titled `release: vX.Y.Z` containing the changelog entry.
6. After merge, tag and publish:

   ```bash
   git checkout main && git pull
   git tag -a vX.Y.Z -m "vX.Y.Z"
   git push origin vX.Y.Z
   gh release create vX.Y.Z --title vX.Y.Z --notes-from-tag
   ```

7. Confirm `main` contains the tag and that the changelog entry matches it.

## Content releases

Obligation content and translations follow the same version number as the code.
A content-only change is still a PATCH release, and its changelog entry names
the affected roles or languages and the official sources that changed.

## Never in a release

- A "compliant", "certified" or "exempt" verdict.
- An unsourced obligation or an unverified date.
- A translation without a human sign-off marked as final.
