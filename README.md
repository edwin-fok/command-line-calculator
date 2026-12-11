# Command-Line Calculator

This is a command-line calculator written in Python. This calculator evaluates arithmetic expressions with correct operator precedence, brackets, decimals and negative numbers. I have written the tokeniser and parser from scratch, with no `eval()` or parsing libraries.

A few example inputs and outputs are below:
```
> 2 + 3 * 4
14
> -(2 + 3) * 4
-20
> 10 / 4
2.5
```

## Features

- Operations: Addition, subtraction, multiplication, division, modulo, and exponents
- Correct mathematical precedence (`^` first, then `*`, `/` and `%`, then `+` and `-`)
- Nested brackets
- Negative numbers including `-(2 + 3)`
- Supports floating point arithmetic
- Clear error messages for invalid input, such as a missing bracket or division by zero

## How The Algorithm Works

Evaluation happens in two stages:

1. **Tokeniser:** this breaks the input text into labelled strings called tokens. For instance, `12 + 3` becomes `NUMBER(12)`, `PLUS`, `NUMBER(3)`. This step also determines whether a `-` means subtraction or a negative sign.
2. **Parser:** a recursive-descent parser that reads the tokens left to right and calculates the result as it goes. It uses one method per grammar level (outlined below).

## Grammar

Each level is built from the one below it, which is what ensures `^` occurs before `*`, `/` and `%`, and those occur before `+` and `-`.

| Level | Handles | Rule |
|-------|---------|------|
| **Expression** | `+` and `-` | One or more terms joined by `+` or `-` |
| **Term** | `*`, `/` and `%` | One or more powers joined by `*`, `/` or `%` |
| **Power** | `^` | A factor, optionally followed by `^` and another power (grouped right to left) |
| **Factor** | Numbers, brackets and negation | A number, a bracketed expression, or a negated bracket |

A bracket sends the parser back to the top level, allowing brackets to nest as deeply as needed.

**Example -- Multiplication First: `2 + 3 * 4` = 14**
- This expression is made of two terms: `2` and `3 * 4`.
- `3 * 4` is resolved first (12), then `2 + 12`.

**Example -- Bracket First: `(2 + 3) * 4` = 20**
- The term is made of two factors: `(2 + 3)` and `4`.
- The bracket holds its own expression, which is resolved first (5), then `5 * 4`.

**Example -- Modulo: `7 % 3` = 1**
- `%` gives the remainder after division: 7 divided by 3 is 2, with 1 left over.
- It has the same precedence as `*` and `/`, so `10 * 3 % 4` is `(10 * 3) % 4` = 2.

**Example -- Exponents Go Right to Left: `2 ^ 3 ^ 2` = 512**
- Unlike the other operators, `^` is grouped from the right.
- `3 ^ 2` is resolved first (9), then `2 ^ 9` = 512, rather than `(2 ^ 3) ^ 2` = 64.

## Usage

Requires Python 3.10 or newer.

```
python calculator.py
```

Type an expression and press Enter. You can quit by pressing Enter on a blank line.

## Running the Tests

```
pip install -r requirements.txt
pytest
```

## Project Files

- `calculator.py`: the tokeniser, parser and command-line loop
- `test_calculator.py`: pytest tests for valid and invalid expressions
- `requirements.txt`: the test dependency (pytest)
