import ast


class DataFlowAnalyzer(ast.NodeVisitor):

    def __init__(self):
        self.variables = {}
        self.findings = []

    def visit_Assign(self, node):
        """
        Track simple variable assignments.

        Example:
            x = 0
            y = 10
        """

        if len(node.targets) == 1:

            target = node.targets[0]

            if isinstance(target, ast.Name):

                variable_name = target.id

                # Track constant values
                if isinstance(node.value, ast.Constant):

                    self.variables[variable_name] = node.value.value

                else:

                    self.variables[variable_name] = None

        self.generic_visit(node)

    def visit_BinOp(self, node):

        # Detect division
        if isinstance(node.op, ast.Div):

            divisor = node.right

            # Case 1:
            # 10 / 0
            if isinstance(divisor, ast.Constant):

                if divisor.value == 0:

                    self.findings.append({
                        "type": "Division by Zero",
                        "severity": "HIGH",
                        "line": node.lineno,
                        "message": "Division by zero detected."
                    })

            # Case 2:
            # x = 0
            # 10 / x
            elif isinstance(divisor, ast.Name):

                variable_name = divisor.id

                value = self.variables.get(variable_name)

                if value == 0:

                    self.findings.append({
                        "type": "Division by Zero",
                        "severity": "HIGH",
                        "line": node.lineno,
                        "message": (
                            f"Variable '{variable_name}' contains zero "
                            "and is used as a divisor."
                        )
                    })

        self.generic_visit(node)


def analyze_dataflow(tree):

    analyzer = DataFlowAnalyzer()

    analyzer.visit(tree)

    return analyzer.findings