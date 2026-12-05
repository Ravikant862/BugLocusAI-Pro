class BugClassifier:

    def classify(self, bug):
        """
        Classify a SAST finding into
        category, severity and explanation.
        """

        bug_type = bug.get("type", "").lower()

        # ---------------------------------
        # Hardcoded Secret
        # ---------------------------------
        if "hardcoded secret" in bug_type:
            category = "Security"
            severity = "HIGH"
            explanation = (
                "A sensitive value appears to be hardcoded in the source code. "
                "Hardcoded credentials or secrets can be exposed through "
                "source code, repositories, logs, or application packages. "
                "Use environment variables or a secure secret manager instead."
            )

        # ---------------------------------
        # SQL Injection
        # ---------------------------------
        elif "sql" in bug_type:
            category = "Security"
            severity = "CRITICAL"
            explanation = (
                "This issue may allow an attacker to manipulate database "
                "queries by injecting malicious input. Use parameterized "
                "queries or prepared statements instead of building SQL "
                "queries with untrusted input."
            )

        # ---------------------------------
        # Command Injection
        # ---------------------------------
        elif "command injection" in bug_type:
            category = "Security"
            severity = "CRITICAL"
            explanation = (
                "Untrusted input may be executed as an operating-system "
                "command. Validate user input and avoid constructing shell "
                "commands from untrusted data."
            )

        # ---------------------------------
        # Division by Zero
        # ---------------------------------
        elif "division by zero" in bug_type:
            category = "Runtime Error"
            severity = "HIGH"
            explanation = (
                "The program may attempt to divide a number by zero, "
                "which can cause a runtime exception. Validate the divisor "
                "before performing the division."
            )

        # ---------------------------------
        # Unreachable Code
        # ---------------------------------
        elif "unreachable" in bug_type:
            category = "Code Quality"
            severity = "MEDIUM"
            explanation = (
                "This code cannot be executed because the control flow "
                "exits the block before reaching it. Remove the unreachable "
                "code or review the control-flow logic."
            )

        # ---------------------------------
        # Unknown Finding
        # ---------------------------------
        else:
            category = "General"
            severity = bug.get("severity", "MEDIUM")
            explanation = (
                "A potential issue was detected by static analysis. "
                "Review the affected code and determine whether remediation "
                "is required."
            )

        return {
            **bug,
            "category": category,
            "severity": severity,
            "explanation": explanation
        }