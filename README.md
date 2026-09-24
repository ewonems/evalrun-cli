# evalrun-cli

Small runner for checking prompt outputs before wiring a real model. Cases live in an
INI file, stub responses live in JSON, and a scorer turns the pair into a pass rate.

## Why

Prompt changes are easy to make and hard to compare. Keeping a few dozen cases in a
plain INI file makes regressions visible without any hosted service.

## What it does

- Reads `[case:<name>]` sections with `prompt` and `expected` keys.
- Accepts optional `tags` on each case for grouping.
- Looks up stub responses by prompt text; a missing prompt scores as an empty string.
- Ships two scorers: `exact` (whitespace and case insensitive) and `contains`.
- Prints a table, or `--json` for a machine readable report.

## Usage

```sh
python -m evalrun.cli cases.ini --scorer exact --stubs stubs.json
```

```ini
[case:greeting]
prompt = greet the user
expected = Hello there
tags = smoke
```

```json
{"greet the user": "hello there"}
```

Output:

```
scorer=exact passed=1/1
  ok greeting: expected 'Hello there' got 'hello there'
```

## Caveats

- The stub map is keyed by exact prompt text, so editing a prompt invalidates its stub.
- `--fail-under` returns exit code 1 below the ratio; bad input returns 2.
- No caching and no model calls: this is a scoring harness, not a client.

## Tests

```sh
python -m unittest discover -s tests
```
