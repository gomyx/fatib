"""fatib - float special for TOML files, in Python"""
import re
import sys

NAME = "fatib"
NOUN = "table"


_HDR = re.compile(r"^\s*(\[\[?)\s*([A-Za-z0-9_.\"' -]+?)\s*\]\]?\s*(#.*)?$")


def split_units(text):
    units, cur = [], []
    for line in text.splitlines(True):
        if _HDR.match(line):
            k = len(cur)
            while k and cur[k - 1].lstrip().startswith("#"):
                k -= 1
            carry, cur = cur[k:], cur[:k]
            if "".join(cur).strip():
                units.append("".join(cur))
            cur = carry
        cur.append(line)
    if "".join(cur).strip():
        units.append("".join(cur))
    return units


def _header(unit):
    for line in unit.splitlines():
        match = _HDR.match(line)
        if match:
            return match.group(1), match.group(2).replace(" ", "")
        if line.strip() and not line.lstrip().startswith("#"):
            break
    return None, ""


def _body(unit):
    lines = unit.splitlines()
    for i, line in enumerate(lines):
        if _HDR.match(line):
            return lines[i + 1:]
    return lines


_SPECIAL = re.compile(r"=\s*([+-]?(?:nan|inf))\s*(?:#.*)?$", re.IGNORECASE)


def check_float_special(unit, n, units):
    for line in _body(unit):
        match = _SPECIAL.search(line)
        if match and match.group(1).lstrip("+-") != match.group(1).lstrip("+-").lower():
            return "float %s must be written in lower case" % match.group(1)
    return None


def fix_float_special(unit):
    out = []
    for line in unit.splitlines(True):
        match = _SPECIAL.search(line)
        if match:
            line = line[:match.start(1)] + match.group(1).lower() + line[match.end(1):]
        out.append(line)
    return "".join(out)


def check_multiline_inline(unit, n, units):
    for line in _body(unit):
        code = line.split("#", 1)[0]
        if re.search(r"=\s*\{", code) and "}" not in code:
            return "inline table is not closed on the same line; TOML 1.0 forbids newlines in it"
    return None


RULES = [
    ("float_special", check_float_special),
    ("multiline_inline", check_multiline_inline),
]


def read_source(path):
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding="utf-8", errors="replace") as handle:
        return handle.read()


def run(args: list[str]) -> int:
    paths = []
    for arg in args:
        if arg.startswith("-") and arg != "-":
            print("%s: unknown option %s" % (NAME, arg), file=sys.stderr)
            return 2
        paths.append(arg)
    if len(paths) != 1:
        print("usage: fatib [options] <file | ->", file=sys.stderr)
        return 2
    try:
        text = read_source(paths[0])
    except OSError as exc:
        print("%s: cannot read %s: %s" % (NAME, paths[0], exc.strerror or exc), file=sys.stderr)
        return 2
    units = split_units(text)
    found = 0
    for n, unit in enumerate(units):
        for rule_id, check in RULES:
            message = check(unit, n, units)
            if message:
                found += 1
                print("%s [note] %s #%d: %s" % (NAME, NOUN, n + 1, message))
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
