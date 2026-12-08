def tokeniser(text: str) -> list[str]:
    tokens = []
    num = ""
    neg = False
    decimal = False

    for i, char in enumerate(text):
        valid_dot = (char == "." and num and i < len(text) - 1
                     and text[i + 1].isdigit())

        if valid_dot and not decimal:
            decimal = True

        if char.isdigit() or valid_dot:
            num += char
            if i == len(text) - 1 or not (text[i + 1].isdigit() or
                                          (text[i + 1] == "." and not decimal)):
                new = float(num) if decimal else int(num)
                if neg:
                    new *= -1
                    neg = False
                add_num(tokens, new)
                num = ""
                decimal = False

            continue

        if char == "+":
            tokens.append("PLUS")
        elif char == "-":
            if tokens and (tokens[-1].startswith("RPAREN")
                           or tokens[-1].startswith("NUMBER")):
                tokens.append("MINUS")
            else:
                neg = not neg
        elif char == "*":
            tokens.append("MULTIPLY")
        elif char == "/":
            tokens.append("DIVIDE")
        elif char == "(":
            if neg == True:
                tokens.append("NEGATIVE")
                neg = False
            tokens.append("LPAREN")
        elif char == ")":
            tokens.append("RPAREN")
        elif char != " " and not char.isdigit():
            raise ValueError(f"Invalid character at index {i}")

    if neg:
        raise ValueError("Must not finish with a negative sign.")

    return tokens


def add_num(tokens: list[str], num: float | int):
    tokens.append(f"NUMBER({num})")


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
