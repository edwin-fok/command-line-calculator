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


class AST:
    pass


class BinOp(AST):
    def __init__(self, left: AST, op: str, right: AST):
        self.left = left
        self.op = op
        self.right = right

    def __str__(self) -> str:
        return self.op


class Num(AST):
    def __init__(self, value: int | float):
        self.value = value

    def __str__(self) -> str:
        return f"Num({self.value})"


class Negation(AST):
    def __init__(self, child: AST):
        self.child = child

    def __str__(self):
        return "Negation"


class Parser:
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

    def check_rparen(self):
        if self.peek() != RPAREN:
            raise ValueError(
                "There should be a right parenthesis to close the brackets.")

        self.advance()

    def get_num(self, token: str) -> int | float:
        l = token.index("(") + 1
        number = token[l: -1]
        return float(number) if "." in number or "e" in number else int(number)

    def get_term(self) -> AST:
        node = self.get_power()

        while self.peek() in [MULTIPLY, DIVIDE, MODULO]:
            operator = self.advance()
            right_node = self.get_power()
            node = BinOp(node, operator, right_node)

        return node

    def get_power(self) -> AST:
        node = self.get_factor()

        if self.peek() == EXPONENT:
            self.advance()
            right_node = self.get_power()
            node = BinOp(node, EXPONENT, right_node)

        return node

    def get_factor(self) -> AST:
        if self.peek() and self.peek().startswith(NUMBER):
            node = Num(self.get_num(self.advance()))
        elif self.peek() and self.peek() == LPAREN:
            # Advances from the left parenthesis token
            self.advance()

            node = self.get_expression()
            self.check_rparen()
        elif self.peek() and self.peek() == NEGATIVE:
            # Advances from the negative and left parenthesis token
            self.advance()
            self.advance()

            node = Negation(self.get_expression())
            self.check_rparen()
        else:
            raise ValueError(f"Invalid input detected at index {self.index}.")

        return node

    def get_expression(self) -> AST:
        node = self.get_term()

        while self.peek() in [PLUS, MINUS]:
            operator = self.advance()
            right_node = self.get_term()
            node = BinOp(node, operator, right_node)

        return node

    def parse(self) -> AST:
        tree = self.get_expression()

        # Catch invalid inputs
        if self.peek() is not None:
            raise ValueError(
                "Invalid input detected as there are remaining tokens.")

        return tree


def check_zero_div(right: int | float):
    if right == 0:
        raise ZeroDivisionError("Cannot divide by zero.")


def evaluate_node(node: AST) -> int | float:
    if isinstance(node, Num):
        return node.value
    elif isinstance(node, BinOp):
        left = evaluate_node(node.left)
        right = evaluate_node(node.right)

        if node.op == PLUS:
            return left + right
        elif node.op == MINUS:
            return left - right
        elif node.op == MULTIPLY:
            return left * right
        elif node.op == DIVIDE:
            check_zero_div(right)
            return left / right
        elif node.op == MODULO:
            check_zero_div(right)
            return left % right
        elif node.op == EXPONENT:
            try:
                return left ** right
            except (OverflowError):
                raise ValueError("Result is too large.")
    elif isinstance(node, Negation):
        return evaluate_node(node.child) * -1
    else:
        raise TypeError(f"Unknown node type: {type(node).__name__}")


def print_tree(node: AST, depth: int):
    print("  " * depth + str(node))

    if isinstance(node, BinOp):
        print_tree(node.left, depth + 1)
        print_tree(node.right, depth + 1)
    elif isinstance(node, Negation):
        print_tree(node.child, depth + 1)
    elif not isinstance(node, Num):
        raise TypeError(f"Unknown node type: {type(node).__name__}")


def main():
    print("Calculator. Press Enter on a blank line to quit.")
    while True:
        text = input("> ")

        if not text.strip():
            break

        try:
            tree = Parser(tokeniser(text)).parse()
            print(evaluate_node(tree))
            print_tree(tree, 0)
        except (ValueError, ZeroDivisionError, TypeError) as e:
            print("Error:", e)


if __name__ == "__main__":
    main()
