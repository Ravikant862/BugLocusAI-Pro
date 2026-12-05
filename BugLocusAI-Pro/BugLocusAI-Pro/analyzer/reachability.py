import ast


class ReachabilityAnalyzer(ast.NodeVisitor):

    def __init__(self):
        self.findings = []

    def check_statements(self, statements):

        unreachable = False

        for statement in statements:

            if unreachable:

                self.findings.append({
                    "type": "Unreachable Code",
                    "severity": "MEDIUM",
                    "line": statement.lineno,
                    "message": (
                        "This code is unreachable because "
                        "the previous statement always exits the block."
                    )
                })

            if isinstance(
                statement,
                (ast.Return, ast.Raise, ast.Break, ast.Continue)
            ):
                unreachable = True

    def visit_FunctionDef(self, node):

        self.check_statements(node.body)

        self.generic_visit(node)

    def visit_If(self, node):

        self.check_statements(node.body)

        if node.orelse:
            self.check_statements(node.orelse)

        self.generic_visit(node)


def analyze_reachability(tree):

    analyzer = ReachabilityAnalyzer()

    analyzer.visit(tree)

    return analyzer.findings