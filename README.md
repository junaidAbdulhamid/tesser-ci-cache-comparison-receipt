# Tesser CI Cache Comparison Receipt

An independent offline prototype inspired by Tesser’s [snapshot-backed
devboxes and CI](https://www.ycombinator.com/companies/tesser). It compares
two supplied manifests, not any real CI runtime, cloud account, or Tesser API.
It makes no claim about features missing from Tesser.

If a cached run fails and a clean run passes, the difference is worth
investigating only after checking that both runs declared the same commit,
fixture revision, toolchain, and test suite. Different inputs produce
`INCOMPARABLE`, even if the outcomes match. Unfinished runs are
`INCOMPLETE`. A matched divergence is a clue, not evidence that the cache
caused the failure; hidden state and nondeterminism can still matter.

## Run it

Requires Python 3.9+ and no dependencies.

```sh
python3 receipt.py demo.json
python3 -B -m unittest -q
```

The fictional book-search demo returns `DIVERGENCE`, no mismatched fields,
cached fail, clean pass. Exit 0: both pass on declared matched inputs.
Exit 1: valid non-pass receipt. Exit 2: invalid input.
