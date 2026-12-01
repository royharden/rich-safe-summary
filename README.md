# Rich safe summary

Render deterministic plain-text summaries of synthetic check counts. The
renderer accepts exactly three keys: `pass`, `fail`, and `skip`. Each value
must be a built-in integer from 0 through 9999. It writes to a caller-owned
`StringIO` stream and returns `None` on success. Invalid input returns
`INVALID_INPUT` without writing. The labels and their order are fixed, and
Rich renders with a width of 60, colors off, and markup and highlighting disabled.

```python
from io import StringIO
from safe_summary import render_summary

output = StringIO()
assert render_summary({"pass": 2, "fail": 1, "skip": 0}, output) is None
assert output.getvalue() == "pass: 2\nfail: 1\nskip: 0\n"
```

## Run the tests

From the repository root, use Python 3.10 or newer in a fresh environment.

```sh
python -m pip install --target vendor "rich @ https://github.com/Textualize/rich/archive/6ac483cbea39cab124dfd3483bba70ffafb71050.zip" "markdown-it-py==4.2.0" "mdurl==0.1.2" "Pygments==2.21.0"
```

The manifest checks the October commit build, so install from that exact source
archive. Then run the tests with `vendor` on the Python import path.

On Linux or macOS:

```sh
PYTHONPATH=vendor python -B -m unittest -v test_safe_summary
```

In PowerShell:

```powershell
$env:PYTHONPATH = (Join-Path (Get-Location) 'vendor')
python -B -m unittest -v test_safe_summary
```

The tests check exact output, count bounds, invalid inputs, repeatability,
the Rich console configuration, and the installed Rich Python files against
the pinned-source manifest. The provenance test permits the original CRLF
archive bytes and their LF equivalents.

## Upstream dependency

This independent utility uses the public APIs of [Rich 15.0.0](https://github.com/Textualize/rich/tree/6ac483cbea39cab124dfd3483bba70ffafb71050).
Rich is MIT-licensed by Will McGugan. See [LICENSE-RICH](LICENSE-RICH) for the
upstream notice. This repository contains no Rich implementation files.
