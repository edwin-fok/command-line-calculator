## Rules Around Grammar

The calculator parses expressions using three levels. Each level is built from the one below it, which is what makes `*` and `/` happen before `+` and `-`.

| Level | Handles | Rule |
|-------|---------|------|
| **Expression** | `+` and `-` | One or more terms joined by `+` or `-` |
| **Term** | `*` and `/` | One or more factors joined by `*` or `/` |
| **Factor** | Numbers and brackets | A number, or an expression wrapped in brackets |

Brackets loop back to the top level (expression), which lets them nest as deeply as needed.

### Examples

**`2 + 3 * 4` = 14**
- Expression made of two terms: `2` and `3 * 4`
- The term `3 * 4` is resolved first, giving 12, then `2 + 12`

**`(2 + 3) * 4` = 20**
- Expression made of one term: `(2 + 3) * 4`
- That term is made of two factors: `(2 + 3)` and `4`
- The bracketed factor contains its own expression, `2 + 3`, which is resolved first

**`10 / 2 - 1` = 4**
- Expression made of two terms: `10 / 2` and `1`
- The term `10 / 2` is resolved first, giving 5, then `5 - 1`

**`((1 + 2) * 3)` = 9**
- A single factor, which is a bracket containing an expression
- Inside is the term `(1 + 2) * 3`, whose first factor is another bracket
- Nesting works because every bracket sends the parser back to the top level
