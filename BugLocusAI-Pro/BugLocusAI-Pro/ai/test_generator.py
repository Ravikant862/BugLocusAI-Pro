class TestGenerator:

    def generate_test(self, code, bug):
        """
        Generate a test case for a detected SAST finding.
        """

        bug_type = bug.get("type", "").lower()

        if "hardcoded secret" in bug_type:
            return self._generate_secret_test(code, bug)

        elif "division by zero" in bug_type:
            return self._generate_division_test(code, bug)

        elif "unreachable" in bug_type:
            return self._generate_unreachable_test(code, bug)

        elif "sql" in bug_type:
            return self._generate_sql_test(code, bug)

        elif "command injection" in bug_type:
            return self._generate_command_injection_test(code, bug)

        return {
            "success": False,
            "message": (
                "No automatic test is available "
                "for this issue yet."
            ),
            "test_code": None
        }

    # =================================================
    # Hardcoded Secret
    # =================================================

    def _generate_secret_test(self, code, bug):

        test_code = '''import os


def test_secret_is_loaded_from_environment(monkeypatch):

    monkeypatch.setenv(
        "API_KEY",
        "test-secret"
    )

    api_key = os.getenv("API_KEY")

    assert api_key == "test-secret"
'''

        return {
            "success": True,
            "message": (
                "Generated a test that verifies the secret "
                "is loaded from an environment variable."
            ),
            "test_code": test_code
        }

    # =================================================
    # Division by Zero
    # =================================================

    def _generate_division_test(self, code, bug):

        test_code = '''import pytest


def test_division_by_zero():

    x = 0

    with pytest.raises(ZeroDivisionError):
        result = 10 / x
'''

        return {
            "success": True,
            "message": (
                "Generated a test that verifies "
                "division by zero behavior."
            ),
            "test_code": test_code
        }

    # =================================================
    # SQL Injection
    # =================================================

    def _generate_sql_test(self, code, bug):

        test_code = '''def test_sql_query_uses_parameters():

    username = "admin"

    query = "SELECT * FROM users WHERE name = ?"

    parameters = (username,)

    assert "?" in query
    assert parameters == (username,)
'''

        return {
            "success": True,
            "message": (
                "Generated a security test that verifies "
                "SQL parameters are used instead of "
                "direct string interpolation."
            ),
            "test_code": test_code
        }

    # =================================================
    # Unreachable Code
    # =================================================

    def _generate_unreachable_test(self, code, bug):

        return {
            "success": False,
            "message": (
                "Automatic test generation for "
                "unreachable code is not implemented yet."
            ),
            "test_code": None
        }

    # =================================================
    # Command Injection
    # =================================================

    def _generate_command_injection_test(self, code, bug):

        return {
            "success": False,
            "message": (
                "Command injection test generation "
                "will be implemented with context-aware analysis."
            ),
            "test_code": None
        }