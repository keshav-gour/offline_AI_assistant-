import re
import operator


OPERATIONS = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.truediv,
    "%": operator.mod
}


def extract_expression(question):

    text = question.lower().strip()

    replacements = {
        "multiplied by": "*",
        "divided by": "/",
        "times": "*",
        "plus": "+",
        "minus": "-",
        "×": "*",
        "÷": "/"
    }

    for word, symbol in replacements.items():
        text = text.replace(word, symbol)

    text = re.sub(
        r"^(what is|calculate|solve|compute)\s+",
        "",
        text
    )

    text = text.rstrip("?").strip()

    return text


def calculate(question):

    expression = extract_expression(question)

    pattern = (
        r"(-?\d{1,15}(?:\.\d{1,10})?)"
        r"\s*([+\-*/%])\s*"
        r"(-?\d{1,15}(?:\.\d{1,10})?)"
    )

    match = re.fullmatch(pattern, expression)

    if not match:
        return None

    left, symbol, right = match.groups()

    a = float(left) if "." in left else int(left)
    b = float(right) if "." in right else int(right)

    try:

        result = OPERATIONS[symbol](a, b)

        return {
            "expression": expression,
            "answer": str(result),
            "success": True
        }

    except ZeroDivisionError:

        return {
            "expression": expression,
            "answer": "Division by zero is undefined.",
            "success": False
        }


if __name__ == "__main__":

    while True:

        question = input("You: ").strip()

        if question.lower() == "exit":
            break

        result = calculate(question)

        print(result)