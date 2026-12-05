import ast


class ASTParser:

    def parse(self, code):
        try:
            tree = ast.parse(code)

            return {
                "success": True,
                "tree": tree
            }

        except SyntaxError as e:
            return {
                "success": False,
                "error": str(e),
                "line": e.lineno
            }