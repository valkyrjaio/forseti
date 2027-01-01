# AGENTS.md

**`forseti`** — the test vectors that every Valkyrja language port runs. This is
not a framework code repository, so only part of the canonical guide applies.

## Read first

- **Cross-language canonical** — <https://github.com/valkyrjaio/architecture/blob/master/AGENTS.md>.
  Its commit, pull request, branch and documentation rules apply here.
- **The vectors** — <https://github.com/valkyrjaio/architecture/blob/master/convention/TEST_VECTORS.md>.
  It defines the files, the keys and the values of a vector, and the rules for
  changing one.

The structure taxonomy, the coverage rule and the per-language gates do not
apply, because this repository holds data and no program code of a port.

## The vectors of the harness

`test-vector-harness/` holds the vectors that prove a harness package, and the
sample checkouts and manifests that they use.
[`TEST_VECTOR_HARNESS.md`](https://github.com/valkyrjaio/architecture/blob/master/convention/TEST_VECTOR_HARNESS.md)
defines them.

Warning: many of the samples are broken on purpose. Never repair a file in
`checkouts/broken/` or in `manifests/`, because a vector expects its defect. The
check below does not read this directory.

## Check the vectors

Run the check before you push. It reads the form of each vector file, and it
cannot tell whether an expected value is right:

```bash
python3 .github/ci/vector-check/check_vectors.py .
```

Run its tests when you change it:

```bash
python3 -m unittest discover --start-directory .github/ci/vector-check
```

## Extra care

- **A change to a vector changes the behavior that every port must have.**
- **State what must be.** Never write in a file, or in the description of a pull
  request, that a port differs or changes later. A port that differs gets a fix.
