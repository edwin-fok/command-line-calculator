# Token Constants
NUMBER = "NUMBER"
PLUS = "PLUS"
MINUS = "MINUS"
MULTIPLY = "MULTIPLY"
DIVIDE = "DIVIDE"
LPAREN = "LPAREN"
RPAREN = "RPAREN"
NEGATIVE = "NEGATIVE"
MODULO = "MODULO"
EXPONENT = "EXPONENT"


def tokeniser(text: str) -> list[str]:
    """
    Convert an expression string into a list of tokens.

    Raises ValueError for invalid characters or a trailing minus sign.
    """
    tokens = []
    num = ""
    neg = False
    decimal = False

    for i, char in enumerate(text):
        # Determines whether there is a valid digit either side of the dot.
        valid_dot = (char == "." and num and i < len(text) - 1
                     and text[i + 1].isdigit())

        if valid_dot and not decimal:
            decimal = True

        if char.isdigit() or valid_dot:
            num += char

            # True if the next character can be part of this number
            next_continues = i < len(text) - 1 and (
                text[i + 1].isdigit() or (text[i + 1] == "." and not decimal))

            if not next_continues:
                new = float(num) if decimal else int(num)
                if neg:
                    new *= -1
                    neg = False
                add_num(tokens, new)

                num = ""
                decimal = False

            continue

        # Determines which token to add based on input
        if char == "+":
            tokens.append(PLUS)
        elif char == "-":
            # Subtraction if the previous token ends a value
            if tokens and (tokens[-1].startswith(RPAREN)
                           or tokens[-1].startswith(NUMBER)):
                tokens.append(MINUS)
            else:
                # Toggle negative flag
                neg = not neg
        elif char == "*":
            tokens.append(MULTIPLY)
        elif char == "/":
            tokens.append(DIVIDE)
        elif char == "(":
            if neg == True:
                tokens.append(NEGATIVE)
                neg = False
            tokens.append(LPAREN)
        elif char == ")":
            tokens.append(RPAREN)
        elif char == "%":
            tokens.append(MODULO)
        elif char == "^":
            tokens.append(EXPONENT)
        elif char != " " and not char.isdigit():
            raise ValueError(f"Invalid character at index {i}")

    if neg:
        raise ValueError("Must not finish with a negative sign.")

    return tokens


def add_num(tokens: list[str], num: float | int):
    tokens.append(f"{NUMBER}({num})")


class Parser:
    """Recursive-descent parser that evaluates a list of tokens."""

    def __init__(self, tokens: list[str]):
        self.tokens = tokens
        self.index = 0

    def peek(self) -> str | None:
        if self.index == len(self.tokens):
            return None

        return self.tokens[self.index]

    def advance(self) -> str:
        self.index += 1
        return self.tokens[self.index - 1]

    def get_num(self, token: str) -> int | float:
        l = token.index("(") + 1
        number = token[l: -1]
        return float(number) if "." in number or "e" in number else int(number)

    def get_term(self) -> int | float:
        result = self.get_factor()

        while self.peek() in [MULTIPLY, DIVIDE, MODULO, EXPONENT]:
            operator = self.advance()

            # If the next token is an EXPONENT, evaluate the exponent
            # right-to-left first.
            if (self.index < len(self.tokens) - 1 and
                    self.tokens[self.index + 1] == EXPONENT):
                right_value = self.get_term()
            else:
                right_value = self.get_factor()

            if operator == MULTIPLY:
                result *= right_value
            elif operator == DIVIDE:
                if right_value == 0:
                    raise ZeroDivisionError("Cannot divide by zero.")
                result /= right_value
            elif operator == MODULO:
                result %= right_value
            elif operator == EXPONENT:
                result = result ** right_value

        return result

    def get_factor(self) -> int | float:
        result = 0
        neg = False

        if self.peek() and self.peek().startswith(NUMBER):
            result = self.get_num(self.advance())
        elif self.peek() and (self.peek() == LPAREN or self.peek() == NEGATIVE):
            if self.peek() == NEGATIVE:
                self.advance()
                neg = True

            # Advances from the left parenthesis token
            self.advance()

            result = self.get_expression() * -1 if neg else self.get_expression()

            if self.peek() != RPAREN:
                raise ValueError(
                    "There should be a right parenthesis to close the brackets.")
            else:
                self.advance()
        else:
            raise ValueError(f"Invalid input detected at index {self.index}.")

        return result

    def get_expression(self) -> int | float:
        result = self.get_term()

        while self.peek() in [PLUS, MINUS]:
            operator = self.advance()
            right_value = self.get_term()

            if operator == PLUS:
                result += right_value
            elif operator == MINUS:
                result -= right_value

        return result

    def parse(self) -> int | float:
        result = self.get_expression()

        # Catch invalid inputs
        if self.peek() is not None:
            raise ValueError(
                "Invalid input detected as there are remaining tokens.")

        return result


def main():
    print("Calculator. Press Enter on a blank line to quit.")
    while True:
        text = input("> ")

        if not text.strip():
            break

        try:
            print(Parser(tokeniser(text)).parse())
        except (ValueError, ZeroDivisionError) as e:
            print("Error:", e)


if __name__ == "__main__":
    main()
