"""Run every grammar in examples/ through both parsers and compare with the expected results.

Usage: python tests/run_examples.py path/to/parsers

The expected values were worked out from the grammars, not copied from the program's output.
"""
import re
import subprocess
import sys
from pathlib import Path

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"

# name: (is it LL(1)?, is it SLR(1)?, strings of the file that are NOT in the language)
EXPECTED = {
    "caso1": (False, False, None),
    "caso2": (True, True, {"00d", "0d10", "00d11"}),
    "caso3": (False, True, {"0+", "+1", "12"}),
    "caso4": (True, True, {"1+*2", "0+", "12"}),
    "caso5": (False, False, None),
    "caso6": (False, False, None),
    "caso7": (False, False, None),
    "caso8": (True, True, {"dncff", "dndncf", "cc"}),
    "caso9": (True, True, {"aacb", "(c)", "(cc)c"}),
    "caso10": (True, True, {"a"}),
    "caso11": (True, False, {"aa", "abb"}),
    "caso12": (False, True, {"d"}),
    "caso13": (False, True, {"cc", "ccc", "ca"}),
    "gramatica": (True, True, {"i*i+", "(i", "(i))"}),
}

# name: (FIRST sets, FOLLOW sets)
EXPECTED_SETS = {
    "caso1": ({"S": "ab^", "A": "b^", "B": "a"}, {"S": "ab$", "A": "ab", "B": "ab$"}),
    "caso4": (
        {"S": "012", "T": "012", "F": "+^", "G": "*^", "I": "012"},
        {"S": "$", "T": "+$", "F": "$", "G": "+$", "I": "*+$"},
    ),
    "caso12": ({"S": "c^"}, {"S": "c$"}),
    "gramatica": (
        {"E": "(i", "R": "+^", "T": "(i", "Y": "*^", "F": "(i"},
        {"E": ")$", "R": ")$", "T": "+)$", "Y": "+)$", "F": "*+)$"},
    ),
}


def run(binary, name, *options):
    """Start the program on one example, choose the given menu options and quit."""
    keys = "\n".join([*options, "0", "-1"]) + "\n"
    result = subprocess.run(
        [binary, str(EXAMPLES / f"{name}.txt")],
        input=keys, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        universal_newlines=True, timeout=30,
    )
    return result.returncode, result.stdout


def parse_sets(output, title):
    block = output.split(f"{title}:\n", 1)[1].split("\n\n", 1)[0]
    sets = {}
    for line in block.splitlines():
        symbol, values = line.split(" ==> ")
        sets[symbol] = {v.strip() for v in values.split("|") if v.strip()}
    return sets


def check_parser(binary, name, words, options, accepted, verdict, conflict, conflict_codes, invalid):
    """Return a list of problems for one grammar and one parser."""
    code, output = run(binary, name, *options)
    if not accepted:
        if code in conflict_codes and conflict in output:
            return []
        return [f"expected '{conflict}', got exit code {code}"]
    if code != 0:
        return [f"expected no conflict, got exit code {code}"]
    got = [m.group(1) is None for m in re.finditer(verdict, output)]
    if len(got) != len(words):
        return [f"expected {len(words)} answers, got {len(got)}"]
    return [
        f"string '{word}' was {'accepted' if ok else 'rejected'}"
        for word, ok in zip(words, got) if ok == (word in invalid)
    ]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    binary = str(Path(sys.argv[1]).resolve())
    failures = 0

    files = {p.stem for p in EXAMPLES.glob("*.txt")}
    if files != set(EXPECTED):
        sys.exit(f"examples/ and EXPECTED differ: {sorted(files ^ set(EXPECTED))}")

    for name, (is_ll1, is_slr, invalid) in EXPECTED.items():
        lines = (EXAMPLES / f"{name}.txt").read_text().splitlines()
        words = [line for line in lines if not line[:1].isupper()]
        problems = []
        if invalid and not invalid <= set(words):
            problems.append(f"not in the file: {sorted(invalid - set(words))}")
        problems += ["LL(1): " + p for p in check_parser(
            binary, name, words, ("1", "4"), is_ll1,
            r"La cadena (no )?es valida", "No es LL1", (2, 3), invalid)]
        problems += ["SLR(1): " + p for p in check_parser(
            binary, name, words, ("2", "3"), is_slr,
            r"Cadena (?:Valida|(Invalida))", "No es SLR(1)", (4, 6), invalid)]
        if name in EXPECTED_SETS:
            _, output = run(binary, name, "1", "1")
            for title, expected in zip(("First", "Follow"), EXPECTED_SETS[name]):
                expected = {symbol: set(values) for symbol, values in expected.items()}
                if parse_sets(output, title) != expected:
                    problems.append(f"{title.upper()} sets differ")

        if is_ll1 or is_slr:
            strings = f"{len(words) - len(invalid)} valid, {len(invalid)} invalid"
        else:
            strings = "strings not checked"
        print(f"{'FAIL' if problems else 'ok':4}  {name:9}  LL(1): {'yes' if is_ll1 else 'no':3}  "
              f"SLR(1): {'yes' if is_slr else 'no':3}  {strings}")
        for problem in problems:
            print(f"      {problem}")
        failures += bool(problems)

    print(f"{len(EXPECTED) - failures} of {len(EXPECTED)} grammars as expected")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
