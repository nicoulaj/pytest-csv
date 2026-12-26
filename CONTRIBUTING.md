Contributing
============

Contributions are welcome, please take a look at the [issues list](https://github.com/nicoulaj/pytest-csv/issues).


Development environment
-----------------------

[mise](https://mise.jdx.dev) installs [uv](https://docs.astral.sh/uv), which installs Python and the dependencies:

```shell
mise install
mise run test                      # all tests
mise run test tests/test_cli.py    # some tests
mise run coverage                  # tests, with a coverage report in build/coverage
mise run lint                      # check code style
mise run format                    # fix code style
mise run test-lowest               # tests with the oldest supported pytest
mise run build                     # packages, in dist
```

Set `UV_PYTHON` to use another Python version: `UV_PYTHON=pypy3.11 mise run test`.

Optionally, `uvx pre-commit install` checks the code style on each commit, and
`git config blame.ignoreRevsFile .git-blame-ignore-revs` hides formatting commits in `git blame`.


Commits and pull requests
-------------------------

[Release Drafter](https://github.com/release-drafter/release-drafter) writes the release notes from the titles of pull
requests and of commits pushed directly to `master`. Titles must follow
[Conventional Commits](https://www.conventionalcommits.org), with one commit or pull request per change:

| Title | Release notes section | Version |
|---|---|---|
| `feat!: ...`, `fix!: ...` | Breaking changes | major |
| `feat: ...`, `perf: ...` | Features | minor |
| `fix: ...` | Bug fixes | patch |
| `build(deps): ...` | Dependencies | patch |
| `docs: ...` | Documentation | patch |
| `build: ...`, `ci: ...` | Build and CI | patch |
| `refactor: ...`, `test: ...`, `style: ...`, `chore: ...` | Internal changes | patch |
| `chore(release): ...` | not listed | |

Pull requests without such a title are classified by label: `feature` or `improvement`, `bug`, `dependencies`.


Continuous integration
----------------------

- To change the supported Python versions, update `requires-python` and the classifiers in `pyproject.toml`, and the matrix
  in `.github/workflows/build.yml`.
- To change the oldest supported pytest version, update `dependencies` in `pyproject.toml`, the `test-lowest` task in
  `mise.toml`, and `README.rst`.
- Pin actions to the commit of a release, followed by its exact version: `actions/checkout@<sha> # v7.0.1`. Dependabot
  updates both. The build fails if the version is missing or does not match.


Releasing
---------

Releases are published to PyPI by the `Release` GitHub Actions workflow, with
[trusted publishing](https://docs.pypi.org/trusted-publishers/): there is no token to manage. This requires:

- on [PyPI](https://pypi.org/manage/project/pytest-csv/settings/publishing/), a trusted publisher with owner `nicoulaj`,
  repository `pytest-csv`, workflow `release.yml` and environment `pypi`
- on GitHub, a `pypi` environment only accepting the `[0-9]*` tags, with a maintainer as required reviewer

To release version `X.Y.Z`:

1. Run `mise run release X.Y.Z`. It requires [`gh`](https://cli.github.com) and a Git signing key. In a temporary clone of
   `master`, it creates the release commit and tag, and the commit of the next development version. It asks for
   confirmation before pushing them.
2. Approve the deployment of the `Release` workflow, started by the tag. It tests, builds and publishes the packages, then
   updates the draft GitHub release. Do not push to `master` until step 3 is done, this would change the draft.
3. Review and publish the draft GitHub release.
4. Update the `python-pytest-csv` AUR package.
