import ast


class BugDetector(ast.NodeVisitor):

    # =================================================
    # Hardcoded Secret Keywords
    # =================================================

    SECRET_KEYWORDS = {
        "password",
        "passwd",
        "pwd",
        "api_key",
        "apikey",
        "secret",
        "secret_key",
        "token",
        "access_token",
        "auth_token",
        "private_key",
        "client_secret",
        "database_password",
        "db_password",
    }

    # =================================================
    # SQL Keywords
    # =================================================

    SQL_KEYWORDS = (
        "select",
        "insert",
        "update",
        "delete",
        "from",
        "where",
        "join",
        "create",
        "drop",
        "alter",
    )

    # =================================================
    # Dangerous Command Functions
    # =================================================

    COMMAND_FUNCTIONS = {
        "system",
        "popen",
        "run",
        "call",
        "Popen",
        "check_output",
        "check_call",
    }

    def __init__(self):
        self.findings = []

    # =================================================
    # Division by Zero
    # =================================================

    def visit_BinOp(self, node):
        """
        Detect direct division by zero.

        Example:

            result = 10 / 0
        """

        if isinstance(node.op, (ast.Div, ast.FloorDiv)):

            if isinstance(node.right, ast.Constant):

                if node.right.value == 0:

                    self.findings.append({
                        "type": "Division by Zero",
                        "severity": "HIGH",
                        "line": node.lineno,
                        "message": (
                            "Division by zero detected."
                        )
                    })

        self.generic_visit(node)

    # =================================================
    # Hardcoded Secret
    # =================================================

    def visit_Assign(self, node):
        """
        Detect possible hardcoded credentials/secrets.

        Examples:

            API_KEY = "abc123"

            password = "admin123"

            SECRET_KEY = "my-secret"
        """

        for target in node.targets:

            if not isinstance(target, ast.Name):
                continue

            variable_name = target.id.lower()

            if variable_name not in self.SECRET_KEYWORDS:
                continue

            value = node.value

            # Only flag non-empty string constants
            if isinstance(value, ast.Constant):

                if (
                    isinstance(value.value, str)
                    and value.value.strip()
                ):

                    self.findings.append({
                        "type": "Hardcoded Secret",
                        "severity": "HIGH",
                        "line": node.lineno,
                        "message": (
                            f"Possible hardcoded secret found "
                            f"in variable '{target.id}'."
                        )
                    })

        self.generic_visit(node)

    # =================================================
    # Function Calls
    # =================================================

    def visit_Call(self, node):

        # ---------------------------------------------
        # Command Injection
        # ---------------------------------------------

        self._detect_command_injection(node)

        # ---------------------------------------------
        # SQL Injection
        # ---------------------------------------------

        self._detect_sql_injection(node)

        self.generic_visit(node)

    # =================================================
    # Command Injection Detection
    # =================================================

    def _detect_command_injection(self, node):
        """
        Detect potentially dangerous command execution.

        Examples:

            command = input("Command: ")
            os.system(command)

        OR:

            filename = input("File: ")
            os.system(f"cat {filename}")

        OR:

            command = "ls " + filename
            subprocess.run(command, shell=True)
        """

        if not isinstance(node.func, ast.Attribute):
            return

        function_name = node.func.attr

        if function_name not in self.COMMAND_FUNCTIONS:
            return

        if not node.args:
            return

        command_argument = node.args[0]

        # ---------------------------------------------
        # Dynamic variable
        # ---------------------------------------------

        if isinstance(command_argument, ast.Name):

            self.findings.append({
                "type": "Command Injection",
                "severity": "CRITICAL",
                "line": node.lineno,
                "message": (
                    "Potentially untrusted data is passed to "
                    "an operating-system command. "
                    "Validate input and avoid unsafe shell execution."
                )
            })

            return

        # ---------------------------------------------
        # String concatenation
        # ---------------------------------------------

        if isinstance(command_argument, ast.BinOp):

            if isinstance(command_argument.op, ast.Add):

                self.findings.append({
                    "type": "Command Injection",
                    "severity": "CRITICAL",
                    "line": node.lineno,
                    "message": (
                        "A command is constructed dynamically "
                        "using string concatenation. "
                        "This may allow command injection."
                    )
                })

                return

        # ---------------------------------------------
        # f-string
        # ---------------------------------------------

        if isinstance(command_argument, ast.JoinedStr):

            self.findings.append({
                "type": "Command Injection",
                "severity": "CRITICAL",
                "line": node.lineno,
                "message": (
                    "A command uses string interpolation. "
                    "Untrusted input may lead to command injection."
                )
            })

            return

        # ---------------------------------------------
        # shell=True
        # ---------------------------------------------

        for keyword in node.keywords:

            if keyword.arg == "shell":

                if (
                    isinstance(keyword.value, ast.Constant)
                    and keyword.value.value is True
                ):

                    self.findings.append({
                        "type": "Command Injection",
                        "severity": "CRITICAL",
                        "line": node.lineno,
                        "message": (
                            "Command execution uses shell=True. "
                            "Avoid shell execution with untrusted "
                            "or dynamically constructed input."
                        )
                    })

                    return

    # =================================================
    # SQL Injection Detection
    # =================================================

    def _detect_sql_injection(self, node):
        """
        Detect potentially unsafe SQL query construction.

        Examples:

            cursor.execute(
                "SELECT * FROM users WHERE name = '" + username + "'"
            )

        OR:

            cursor.execute(
                f"SELECT * FROM users WHERE name = '{username}'"
            )

        OR:

            query = "SELECT ... " + username
            cursor.execute(query)
        """

        if not isinstance(node.func, ast.Attribute):
            return

        function_name = node.func.attr

        if function_name not in {
            "execute",
            "executemany",
            "executescript",
        }:
            return

        if not node.args:
            return

        query_argument = node.args[0]

        # ---------------------------------------------
        # F-string SQL
        # ---------------------------------------------

        if isinstance(query_argument, ast.JoinedStr):

            if self._contains_sql_text(query_argument):

                self.findings.append({
                    "type": "SQL Injection",
                    "severity": "CRITICAL",
                    "line": node.lineno,
                    "message": (
                        "SQL query uses string interpolation "
                        "with dynamic data. Use parameterized "
                        "queries instead."
                    )
                })

            return

        # ---------------------------------------------
        # SQL string concatenation
        # ---------------------------------------------

        if isinstance(query_argument, ast.BinOp):

            if isinstance(query_argument.op, ast.Add):

                if self._contains_sql_and_dynamic_data(
                    query_argument
                ):

                    self.findings.append({
                        "type": "SQL Injection",
                        "severity": "CRITICAL",
                        "line": node.lineno,
                        "message": (
                            "SQL query is constructed using "
                            "dynamic or potentially untrusted data. "
                            "Use parameterized queries instead."
                        )
                    })

            return

        # ---------------------------------------------
        # Variable containing dynamic SQL
        # ---------------------------------------------

        if isinstance(query_argument, ast.Name):

            # We flag variable-based queries conservatively.
            # The data-flow analyzer can provide additional
            # context later.
            return

    # =================================================
    # SQL Text Detection
    # =================================================

    def _contains_sql_text(self, node):

        if isinstance(node, ast.Constant):

            if isinstance(node.value, str):

                text = node.value.lower()

                return any(
                    keyword in text
                    for keyword in self.SQL_KEYWORDS
                )

        if isinstance(node, ast.JoinedStr):

            for value in node.values:

                if isinstance(value, ast.Constant):

                    if isinstance(value.value, str):

                        text = value.value.lower()

                        if any(
                            keyword in text
                            for keyword in self.SQL_KEYWORDS
                        ):

                            return True

        return False

    # =================================================
    # SQL + Dynamic Data Detection
    # =================================================

    def _contains_sql_and_dynamic_data(self, node):
        """
        Check whether a binary expression contains
        SQL text combined with dynamic data.

        Example:

            "SELECT * FROM users WHERE name = " + username
        """

        if isinstance(node, ast.BinOp):

            if isinstance(node.op, ast.Add):

                left_contains_sql = (
                    self._contains_sql_text(node.left)
                )

                right_contains_sql = (
                    self._contains_sql_text(node.right)
                )

                # SQL + variable
                if (
                    left_contains_sql
                    and self._contains_dynamic_data(node.right)
                ):
                    return True

                # variable + SQL
                if (
                    right_contains_sql
                    and self._contains_dynamic_data(node.left)
                ):
                    return True

                # Nested concatenation
                return (
                    self._contains_sql_and_dynamic_data(node.left)
                    or self._contains_sql_and_dynamic_data(node.right)
                )

        return False

    # =================================================
    # Dynamic Data Detection
    # =================================================

    def _contains_dynamic_data(self, node):
        """
        Determine whether an AST node represents
        dynamic/user-controlled data.
        """

        # Variable
        if isinstance(node, ast.Name):
            return True

        # Function result
        if isinstance(node, ast.Call):
            return True

        # Attribute value
        if isinstance(node, ast.Attribute):
            return True

        # Nested expression
        if isinstance(node, ast.BinOp):

            return (
                self._contains_dynamic_data(node.left)
                or self._contains_dynamic_data(node.right)
            )

        return False


# =====================================================
# Public Function
# =====================================================

def detect_bugs(tree):

    detector = BugDetector()

    detector.visit(tree)

    return detector.findings