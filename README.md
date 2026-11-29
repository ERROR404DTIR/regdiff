# regdiff

Compare Windows Registry .reg exports semantically and report added, removed or changed keys and values.

## Features

- Reads UTF-8 and UTF-16 exported registry text.
- Compares key paths and named/default values.
- Reports key additions/removals and value additions/removals/changes.
- Supports JSON output and a built-in self-test.
- Uses only the Python standard library.

## Run

    python3 main.py before.reg after.reg
    python3 main.py before.reg after.reg --json
    python3 main.py --self-test

## Safety

regdiff parses exported text only. It never imports a .reg file, opens Registry Editor, or changes Windows settings. Review sensitive exports locally and do not publish them in bug reports.

## Project files

- main.py — parser, comparison engine, CLI, and self-test.
- assets/regdiff.svg — animated registry comparison graphic.
- .github/workflows/tests.yml — syntax and self-test checks.

## Contributing

Add a small synthetic .reg sample and expected diff for new parsing cases.

## License

MIT — see LICENSE.
