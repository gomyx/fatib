# fatib

YAML pitfall detection tool: fatib finds values in a YAML document that will be read as a different type from the one you meant.

## Famous surprises

The country code for Norway becomes false, a version written as 3.10 becomes the number 3.1 and a time like 22:30 can turn into 1350. None of these is a parse error, so validation passes and the wrong value travels downstream.

## Usage

```sh
fatib values.yaml
fatib --spec 1.1 --format json charts/
```

Directories are searched for `.yml` and `.yaml` files.

## Why the specification version matters

YAML 1.1 treats yes, no, on and off as booleans and reads leading zeros as octal. YAML 1.2 dropped most of that, but many widely used libraries still implement 1.1. The same file therefore means different things to two programs in one pipeline. By default fatib reports anything whose meaning differs between the two, and `--spec` narrows it to one.

## What is flagged

| Rule | Example | Read as |
|---|---|---|
| bool-word | `country: NO` | false |
| float-version | `python: 3.10` | 3.1 |
| sexagesimal | `at: 22:30` | 1350 |
| octal | `mode: 0755` | 493 |
| null-word | `name: Null` | nothing |

## Structural traps

Duplicate keys are reported with both line numbers, since most parsers keep the last and discard the first without comment. Tabs used for indentation, anchors that are defined and never referenced and merge keys that override an explicit entry are also listed.

## Fixing

The safe fix is almost always to add quotes. `--fix` quotes flagged scalars in place while preserving comments, ordering and existing style, because it edits the specific byte ranges and leaves the rest of the document alone. It will not quote a value in a position where your schema clearly expects a boolean or a number if you supply that schema with `--schema`.

## Suppressing

A trailing comment `# fatib: ok` accepts a line. Project wide exclusions go in `.wiklomrc`.

## Exit status

It returns 0 with no findings, 1 with findings and 2 when a document cannot be parsed at all, in which case the parser's own message and position are passed through.

## Templated files

Documents containing template braces are not valid YAML until rendered, so fatib skips files it cannot parse only when `--skip-templates` is given and otherwise reports them. Checking the rendered output is more reliable than checking the template.

## Anchors and expansion

A few lines of nested aliases can expand into billions of elements in a careless loader. fatib counts the expanded size without building it and reports documents above a threshold, which is worth enabling wherever configuration arrives from users.

## Multi document streams

Files separated by `---` are checked document by document, and line numbers refer to the file as a whole. A stray separator at the end creates an empty document that some tools treat as null and apply as such, and it is mentioned.

## Adopting it on an old repository

The first run on a large codebase may report hundreds of lines. `--baseline` records the current findings and later runs report only new ones, so the check can be switched on today and the backlog cleaned up at leisure.

## Installing

It is a small Python package with a single parsing dependency, and it reads files locally without contacting any service.
