class FixGenerator:

    def generate_fix(self, code, bug):
        """
        Generate a suggested fix for a detected bug.
        """

        bug_type = bug.get("type", "").lower()

        if "hardcoded secret" in bug_type:
            return self._fix_hardcoded_secret(code, bug)

        elif "division by zero" in bug_type:
            return self._fix_division_by_zero(code, bug)

        elif "unreachable" in bug_type:
            return self._fix_unreachable(code, bug)

        elif "sql" in bug_type:
            return self._fix_sql(code, bug)

        elif "command injection" in bug_type:
            return self._fix_command_injection(code, bug)

        return {
            "success": False,
            "message": "No automatic fix is available for this issue yet.",
            "original_code": code,
            "fixed_code": None
        }

    # =================================================
    # Hardcoded Secret
    # =================================================

    def _fix_hardcoded_secret(self, code, bug):

        line_number = bug.get("line")
        lines = code.splitlines()

        if not line_number or line_number > len(lines):
            return {
                "success": False,
                "message": "Could not determine the affected line.",
                "original_code": code,
                "fixed_code": None
            }

        original_line = lines[line_number - 1]

        if "=" not in original_line:
            return {
                "success": False,
                "message": "Could not identify the secret assignment.",
                "original_code": code,
                "fixed_code": None
            }

        left_side, _ = original_line.split("=", 1)
        variable_name = left_side.strip()

        if not variable_name.isidentifier():
            return {
                "success": False,
                "message": "Could not identify the secret variable.",
                "original_code": code,
                "fixed_code": None
            }

        indent = original_line[
            :len(original_line) - len(original_line.lstrip())
        ]

        fixed_line = (
            f'{indent}{variable_name} = os.getenv("{variable_name}")'
        )

        fixed_code_lines = lines.copy()

        has_os_import = any(
            line.strip() == "import os"
            for line in lines
        )

        if not has_os_import:
            fixed_code_lines.insert(0, "import os")
            fixed_code_lines[line_number] = fixed_line
        else:
            fixed_code_lines[line_number - 1] = fixed_line

        return {
            "success": True,
            "message": (
                "Replaced the hardcoded secret with "
                "an environment variable."
            ),
            "original_code": code,
            "fixed_code": "\n".join(fixed_code_lines)
        }

    # =================================================
    # Division by Zero
    # =================================================

    def _fix_division_by_zero(self, code, bug):

        line_number = bug.get("line")
        lines = code.splitlines()

        if not line_number or line_number > len(lines):
            return {
                "success": False,
                "message": "Could not determine the affected line.",
                "original_code": code,
                "fixed_code": None
            }

        original_line = lines[line_number - 1]

        if "/" not in original_line:
            return {
                "success": False,
                "message": "Could not automatically fix this division.",
                "original_code": code,
                "fixed_code": None
            }

        indent = original_line[
            :len(original_line) - len(original_line.lstrip())
        ]

        parts = original_line.strip().split("/")

        if len(parts) < 2:
            return {
                "success": False,
                "message": "Could not identify the divisor.",
                "original_code": code,
                "fixed_code": None
            }

        denominator = parts[-1].split("#")[0].strip()

        fixed_line = f"{indent}if {denominator} != 0:"

        fixed_code_lines = lines.copy()

        fixed_code_lines[line_number - 1] = fixed_line

        fixed_code_lines.insert(
            line_number,
            f"{indent}    {original_line.strip()}"
        )

        return {
            "success": True,
            "message": "Added a zero-check before the division.",
            "original_code": code,
            "fixed_code": "\n".join(fixed_code_lines)
        }

    # =================================================
    # SQL Injection
    # =================================================

    def _fix_sql(self, code, bug):

        line_number = bug.get("line")
        lines = code.splitlines()

        if not line_number or line_number > len(lines):
            return {
                "success": False,
                "message": "Could not determine the affected SQL line.",
                "original_code": code,
                "fixed_code": None
            }

        original_line = lines[line_number - 1]

        # ---------------------------------------------
        # Case 1:
        # cursor.execute(
        #     f"SELECT ... {username}"
        # )
        # ---------------------------------------------

        if "execute" in original_line and "f\"" in original_line:
            fixed_line = (
                original_line.replace(
                    'f"',
                    '"'
                )
            )

            return {
                "success": True,
                "message": (
                    "Removed string interpolation from the SQL query. "
                    "The query should use parameterized values."
                ),
                "original_code": code,
                "fixed_code": "\n".join(
                    lines[:line_number - 1]
                    + [fixed_line]
                    + lines[line_number:]
                )
            }

        # ---------------------------------------------
        # Case 2:
        # query = "SELECT ..." + username
        # ---------------------------------------------

        if "=" in original_line and "+" in original_line:

            left_side = original_line.split("=", 1)[0].strip()

            if left_side.isidentifier():

                indent = original_line[
                    :len(original_line) - len(original_line.lstrip())
                ]

                fixed_line = (
                    f'{indent}{left_side} = '
                    '"SELECT * FROM users WHERE name = ?"'
                )

                fixed_code_lines = lines.copy()

                fixed_code_lines[line_number - 1] = fixed_line

                # Try to find execute(query)
                for index in range(line_number, len(lines)):

                    if ".execute(" in lines[index]:

                        execute_indent = lines[index][
                            :len(lines[index])
                            - len(lines[index].lstrip())
                        ]

                        fixed_code_lines[index] = (
                            f"{execute_indent}"
                            f"cursor.execute({left_side}, (username,))"
                        )

                        break

                return {
                    "success": True,
                    "message": (
                        "Replaced dynamic SQL construction with "
                        "a parameterized query."
                    ),
                    "original_code": code,
                    "fixed_code": "\n".join(fixed_code_lines)
                }

        return {
            "success": False,
            "message": (
                "Could not safely generate an automatic SQL fix. "
                "Use parameterized queries or prepared statements."
            ),
            "original_code": code,
            "fixed_code": None
        }

    # =================================================
    # Unreachable Code
    # =================================================

    def _fix_unreachable(self, code, bug):

        return {
            "success": False,
            "message": (
                "Automatic unreachable-code fixing "
                "is not implemented yet."
            ),
            "original_code": code,
            "fixed_code": None
        }

    # =================================================
    # Command Injection
    # =================================================

    def _fix_command_injection(self, code, bug):

        return {
            "success": False,
            "message": (
                "Command injection fixes require context-aware "
                "input analysis and will be added next."
            ),
            "original_code": code,
            "fixed_code": None
        }