# LL(1) and SLR(1) parsers

[Versión en español](README.es.md)

A C++ console program that takes a context-free grammar and builds two parsers for it: a top-down LL(1) one and a bottom-up SLR(1) one. It shows the intermediate steps (FIRST and FOLLOW sets, LR(0) states, parsing tables), reports the conflict when a grammar does not fit a method, and checks whether strings belong to the language. No parser generator or external library is used.

Coursework by Santiago Gomez Alzate: final project for a formal languages and compilers course, 2023. The menus are in Spanish.

## A real session

[`examples/caso4.txt`](examples/caso4.txt) is a grammar for sums and products, followed by strings to check (the file has 13):

```
S[TF,]
T[IG,]
F[+S,^,]
G[*T,^,]
I[0,1,2,]
1+1
0+1*0*1*2+2*2+2
1+*2
```

Output of `./parsers examples/caso4.txt`, with the menus left out. `^` is the empty string, ε:

```
First:
S ==>  | 0 | 1 | 2 | 
T ==>  | 0 | 1 | 2 | 
F ==>  | + | ^ | 
I ==>  | 0 | 1 | 2 | 
G ==>  | * | ^ | 

Follow:
S ==>  | $ | 
T ==>  | + | $ | 
F ==>  | $ | 
I ==>  | * | + | $ | 
G ==>  | + | $ | 

  |     +     |    *     |    0     |    1     |    2     |    $     |    
S   error() | error() |  S-> TF  |  S-> TF  |  S-> TF  | error() | 
------------------------------------------------------------------
T   error() | error() |  T-> IG  |  T-> IG  |  T-> IG  | error() | 
------------------------------------------------------------------
F    F-> +S  | error() | error() | error() | error() |  F-> ^  | 
------------------------------------------------------------------
I   error() | error() |  I-> 0  |  I-> 1  |  I-> 2  | error() | 
------------------------------------------------------------------
G    G-> ^  |  G-> *T  | error() | error() | error() |  G-> ^  | 
------------------------------------------------------------------
```

The bottom-up table for [`examples/caso9.txt`](examples/caso9.txt), `S → aSb | (SS) | c`. `s2` shifts and goes to state 2, `r3` reduces by rule 3, and the `S` column holds the gotos:

```
  |   a   |   b   |   (   |   )   |   c   |   $   |   S   |   
0 |  s2   |       |  s3   |       |  s4   |       |   1   |
1 |       |       |       |       |       |  acc  |       |
2 |  s2   |       |  s3   |       |  s4   |       |   5   |
3 |  s2   |       |  s3   |       |  s4   |       |   6   |
4 |  r3   |  r3   |  r3   |  r3   |  r3   |  r3   |       |
5 |       |  s7   |       |       |       |       |       |
6 |  s2   |       |  s3   |       |  s4   |       |   8   |
7 |  r1   |  r1   |  r1   |  r1   |  r1   |  r1   |       |
8 |       |       |       |  s9   |       |       |       |
9 |  r2   |  r2   |  r2   |  r2   |  r2   |  r2   |       |
```

When two productions compete for one cell, the program names them and stops. This is LL(1) on `examples/caso3.txt`, where both productions of `S` start with `T`:

```
Doble entrada en misma casilla dentro de parser
Cuando se intenta poner esta produccion: S->T en la casilla S,0
Se encuentra que ya esta la produccion S->T+S
No es LL1
```

## Build and run

You need a C++14 compiler:

```bash
g++ -std=c++14 -O2 main.cpp -o parsers
./parsers examples/caso4.txt
```

Or with CMake 3.12 or later:

```bash
cmake -S . -B build
cmake --build build
./build/parsers examples/caso4.txt
```

Without an argument it opens `examples/caso4.txt`, relative to the current directory. The menus:

| Menu | Options |
|---|---|
| `1` Top-down | `1` FIRST and FOLLOW, `2` FIRST of any string, `3` LL(1) table, `4` check the strings in the file |
| `2` Bottom-up | `1` LR(0) states, `2` SLR(1) table, `3` check the strings in the file |

`0` goes back and `-1` quits.

## Grammar files

One line per nonterminal, `N[P1,P2,...,]`, with a comma after every production, including the last. The first line defines the start symbol. The remaining lines are the strings to check; an empty line is the empty string.

- Every symbol is one character. Uppercase letters are nonterminals; anything else is a terminal.
- `^` is ε. `[`, `]`, `,` and `$` are reserved.

`S → aSb | c` with two strings to check is:

```
S[aSb,c,]
aacbb
acbb
```

## How it works

1. **FIRST and FOLLOW.** FIRST(X) is the set of terminals that can begin a string derived from X, plus ε if X can derive the empty string. FOLLOW(X) is the set of terminals that can appear right after X, plus `$` for the end of the input.
2. **LL(1).** Production `A → α` goes in cell `[A, t]` for each `t` in FIRST(α) and, if α can derive ε, for each `t` in FOLLOW(A). Two productions in one cell mean the grammar is not LL(1).
3. **SLR(1).** The program adds a new start symbol, builds the LR(0) states with closure and goto, and reduces `A → α` only on the terminals in FOLLOW(A). A shift/reduce or reduce/reduce conflict means the grammar is not SLR(1).

How the classes relate: every LL(1) grammar is also LR(1), and so is every SLR(1) grammar. The program does not build an LR(1) parser, though, and LL(1) does not imply SLR(1): `caso11` is LL(1) but not SLR(1), and `caso3` is the opposite. "Not SLR(1)" therefore does not mean "not LR(1)".

## Examples and tests

| File | What it shows | LL(1) | SLR(1) |
|---|---|---|---|
| `caso1` | Ambiguous: `S → ASAB`, where `S` and `A` can both be empty | no | no |
| `caso2` | A finite language with no recursion | yes | yes |
| `caso3` | Sums and products; the alternatives share a prefix | no | yes |
| `caso4` | The language of `caso3`, left-factored | yes | yes |
| `caso5` | Ambiguous: `S → S+S \| S*S` with no precedence | no | no |
| `caso6` | Without left recursion, but still ambiguous (`0+1+2` has two trees) | no | no |
| `caso7` | A cycle: `S → A → B → S` | no | no |
| `caso8` | An optional `r` on each side of a nested structure | yes | yes |
| `caso9` | Nested pairs, `aSb` and `(SS)` | yes | yes |
| `caso10` | Only the empty string | yes | yes |
| `caso11` | LL(1) but not SLR(1): two ε-productions with the same FOLLOW | yes | no |
| `caso12` | Left recursion with ε: `S → Sc \| ε` | no | yes |
| `caso13` | Left recursion through another nonterminal: `S → AAa \| c`, `A → S` | no | yes |
| `gramatica` | Arithmetic with parentheses | yes | yes |

A Python 3 script (standard library only) runs all of them through both parsers. It compares the verdicts, each accepted or rejected string and some FIRST/FOLLOW sets with values worked out from the grammars:

```bash
python3 tests/run_examples.py ./parsers     # or: ctest --test-dir build
```

GitHub Actions runs these build and test commands on Linux.

## Limitations

- Grammar files are not validated. A missing final comma crashes the program, and so can a nonterminal with no productions. Put all the productions of a nonterminal on one line.
- A conflict ends the program, so run it again to try the other parser.
- String results are printed in file order, without repeating each string.
- In the "FIRST of a string" option, `0` means "go back", so the string `0` cannot be queried.
- It recognises strings; it does not build a parse tree.

## Layout

```
main.cpp                 the whole program
examples/                grammars with strings to check
tests/run_examples.py    regression test
.github/workflows/ci.yml build and test on Linux
```
