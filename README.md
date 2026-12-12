# Command-Line Calculator

This is a command-line calculator written in Python. It evaluates arithmetic expressions with correct operator precedence, brackets, decimals and negative numbers.

I have written the tokeniser, parser and evaluator all from scratch, with no `eval()` or parsing libraries. The parser builds an abstract syntax tree (AST), and a separate step evaluates it to determine the final result.

Here are a few selected examples:
```
> 2 + 3 * 4
PLUS
  Num(2)
  MULTIPLY
    Num(3)
    Num(4)
14
> -(2 + 3) * 4
-20
> 10 / 4
2.5
```

## Features

- Addition, subtraction, multiplication, division, modulo and exponents
- Correct precedence (`^` first, then `*`, `/` and `%`, then `+` and `-`)
- Nested brackets
- Negative numbers such as `-(2 + 3)`
- Decimals
- An abstract syntax tree that keeps parsing and evaluation separate
- A printout of the tree for each expression
- Clear error messages for invalid input, such as a missing bracket, division by zero or a result that is too large

## How The Algorithm Works

An expression goes through three stages:

1. **Tokeniser:** this breaks the text into labelled pieces called tokens. For example, `12 + 3` becomes `NUMBER(12)`, `PLUS`, `NUMBER(3)`. This step also decides whether a `-` is subtraction or a negative sign.
2. **Parser:** a recursive-descent parser that reads the tokens and builds an AST. It has one function for each grammar level (see below).
3. **Evaluator:** a recursive function that walks through the tree and calculates the result.

## Abstract Syntax Tree

An AST shows the structure of an expression as a tree. Each operator is a node and its children are the values it works on. Operators that are lower in the tree are calculated first to ensure the tree holds the order of operations. Brackets do not need their own nodes.

There are three node types:

- `Num`: a number
- `BinOp`: an operator with a left and a right child
- `Negation`: a minus sign applied to a bracketed expression, with one child

For instance, the tree for `2 + 3 * 4` is printed with each level indented under its parent:

```
PLUS
  Num(2)
  MULTIPLY
    Num(3)
    Num(4)
```

Since `MULTIPLY` sits lower than `PLUS`, `3 * 4` is calculated first.

As another example, the tree for `2 ^ 3 ^ 2` shows that `^` groups from the right:

```
EXPONENT
  Num(2)
  EXPONENT
    Num(3)
    Num(2)
```

## Grammar

Each level is built from the one below it. This is what makes `^` happen before `*`, `/` and `%`, and those happen before `+` and `-`.

| Level | Handles | Rule |
|-------|---------|------|
| **Expression** | `+` and `-` | One or more terms joined by `+` or `-` |
| **Term** | `*`, `/` and `%` | One or more powers joined by `*`, `/` or `%` |
| **Power** | `^` | A factor, optionally followed by `^` and another power (grouped right to left) |
| **Factor** | Numbers, brackets and negation | A number, a bracketed expression, or a negated bracket |

A bracket sends the parser back to the top level. This allows brackets to nest as deeply as needed.

**Example 1: `(2 + 3) * 4` = 20**
- The term is made of two factors: `(2 + 3)` and `4`.
- The bracket holds its own expression. It is resolved first (5), then `5 * 4`.

**Example 2: `7 % 3` = 1**
- `%` gives the remainder after division. 7 divided by 3 is 2, with 1 left over.
- It has the same precedence as `*` and `/`, so `10 * 3 % 4` is `(10 * 3) % 4` = 2.

**Example 3: `2 ^ 3 ^ 2` = 512**
- `^` is grouped from the right.
- `3 ^ 2` is resolved first (9), then `2 ^ 9` = 512.

## Usage

Requires Python 3.10 or newer.

```
python calculator.py
```

Type an expression and press Enter. The program prints the result and then the tree. Press Enter on a blank line to quit.

## Limitations

- A minus sign applies before `^`, so `-2 ^ 2` returns 4 rather than `-4`.
- Very large whole-number exponents like `9 ^ 9 ^ 9` can take a long time to calculate.
- Division always returns a decimal result since `/` is used.
- Decimal operations can show tiny rounding errors. For example, 0.1 + 0.2 gives 0.30000000000000004.
- Numbers must be written in full. `.5`, `3.` and `1e5` are not accepted.
- Multiplication needs the `*` sign. `2(3)` is an error.
- % uses floored modulo in line with Python, so the result has the same sign as the divisor. E.g. `-7 % 3` returns `2`.
- There is no functionality for variables or functions.

## Running the Tests

```
pip install -r requirements.txt
pytest
```

## Project Files

- `calculator.py`: the tokeniser, parser, tree nodes, evaluator, tree printing and command-line loop
- `test_calculator.py`: pytest tests for the tokeniser, valid and invalid expressions, and tree printing
- `requirements.txt`: the test dependency (pytest)
