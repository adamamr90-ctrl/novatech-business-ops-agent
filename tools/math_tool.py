from langchain_core.tools import tool
import ast
import operator

MAX_EXPONENT = 100

OPERATORS = {
    ast.Add:  operator.add,
    ast.Sub:  operator.sub,
    ast.Mult: operator.mul,
    ast.Div:  operator.truediv,
    ast.Pow:  operator.pow,
    ast.Mod:  operator.mod,
    ast.USub: operator.neg,
}


def _eval_node(node):
    # Case 1: a plain number (int or float, but not bool or text)
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value

    # Case 2: binary operation (two sides), e.g. 2 + 3
    if isinstance(node, ast.BinOp):
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        op_type = type(node.op)

        if op_type not in OPERATORS:
            raise ValueError(f"Operator not allowed: {op_type.__name__}")

        if op_type is ast.Pow and abs(right) > MAX_EXPONENT:
            raise ValueError(f"Exponent too large (max is {MAX_EXPONENT}).")

        return OPERATORS[op_type](left, right)

    # Case 3: unary operation (one side), e.g. -5
    if isinstance(node, ast.UnaryOp):
        operand = _eval_node(node.operand)
        op_type = type(node.op)

        if op_type not in OPERATORS:
            raise ValueError(f"Operator not allowed: {op_type.__name__}")

        return OPERATORS[op_type](operand)

    # Anything else (function calls, variable names, text, ...) is rejected
    raise ValueError(f"Unsupported expression: {type(node).__name__}")


@tool
def calculate(expression: str) -> str:
    """
    Evaluate a mathematical expression and return the exact numeric result.
    ALWAYS use this tool for any arithmetic (discounts, refunds, totals,
    taxes, percentages). Do NOT calculate numbers yourself, because mental
    math is error-prone.

    SUPPORTED SYNTAX
        - Numbers: integers and decimals (e.g. 5, 0.85, 1200.50)
        - Operators: +  -  *  /  **  %
        - Parentheses for grouping: ( )
        - Negative numbers (e.g. -5)

    RULES AND LIMITS
        - Only numbers and the operators above are allowed. Variable names,
          function calls (e.g. round(), sqrt()), text, and any other Python
          code are rejected.
        - Write percentages as decimals: 15% is 0.15, so "20% off 1200"
          becomes "1200 * (1 - 0.20)".
        - Exponents larger than 100 are rejected. Division by zero is rejected.
        - If the expression is rejected, an error message is returned.
          Read it, fix the expression, and try again.

    Args:
        expression: A single arithmetic expression as a string,
                    e.g. "1200 * 0.85".

    Returns:
        The numeric result as a string, or an error message if the
        expression is invalid or not allowed.

    Example:
        calculate("1200 * (1 - 0.15)")   # 15% discount on a 1200 price -> "1020.0"
    """
    try:
        tree = ast.parse(expression, mode="eval")
        result = _eval_node(tree.body)
        return str(result)
    except Exception as e:
        return f"Error: {e}"
