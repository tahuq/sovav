# sovav

sovav checks INI config files for repeated sections and keys: a small Python CLI tool with no dependencies that exits non-zero when it finds any.

Reports INI sections opened twice and keys repeated inside one section, with the line of the first copy.

## Install

```sh
git clone https://github.com/tahuq/sovav
cd sovav
```

It needs Python 3.10 or newer and nothing else: the whole tool is `main.py`.

## Usage

```sh
python3 main.py sample.ini
```

Pass several files at once, or `-` to read standard input. From your own code:

```python
from main import check

with open("sample.ini", encoding="utf-8") as f:
    for line, message in check(f.read()):
        print(line, message)
```

## What it checks

- A section header such as `[server]` that appears a second time.
- A key that appears twice in the same section; names are compared case-insensitively, like configparser.
- A line that is neither a section, a comment (`#` or `;`) nor `key = value`.

## Options

| Option | Effect |
|---|---|
| `--json` | print one JSON object per finding |
| `--quiet` | print nothing; only set the exit status |
| `--max N` | stop after N findings |

## Example

Running it on the `sample.ini` file in this repository prints:

```text
sample.ini:4: key 'port' repeated in [server] (first on line 3)
sample.ini:9: section [server] already opened on line 1
sample.ini:11: line is neither a section, a comment nor key = value
```

## Exit status

`0` when nothing is found, `1` when there are findings, `2` when a file cannot be read.

## Use in CI

Run `python3 main.py <files>` as a build step. The job fails when sovav finds repeated sections and keys in your INI config files, and the log shows each file and line. Add `--json` if another tool reads the output.

## Design

- Findings are sorted by line, so two runs over the same input print the same report.
- Findings go to standard output and errors to standard error.
- No network access, no configuration file and no dependencies; flags only.

## FAQ

**Does it change my files?**
No. sovav only reads its input and never writes to it.

**Can it check many files at once?**
Yes. Pass them all on the command line; the exit status covers the whole run.

## Background

Python's configparser raises an error on duplicates in strict mode, but other readers keep the last value. Git config, systemd units and PHP ini files are all INI dialects with different duplicate rules. Key names are case-insensitive in configparser and many Windows tools. A section repeated at the end of a long file is easy to miss in review.

## Limitations

It does not support multi-line values or interpolation.

## License

MIT. See [LICENSE](LICENSE).
