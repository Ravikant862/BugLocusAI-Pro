from analyzer.ast_parser import ASTParser
from analyzer.bug_detector import detect_bugs
from analyzer.dataflow import analyze_dataflow
from analyzer.reachability import analyze_reachability

from ai.classifier import BugClassifier


class SASTService:

    def __init__(self):
        self.parser = ASTParser()
        self.classifier = BugClassifier()

    def analyze(self, code):

        # Step 1: Parse source code
        result = self.parser.parse(code)

        if not result["success"]:
            return {
                "success": False,
                "error": result["error"],
                "line": result["line"],
                "bugs": []
            }

        tree = result["tree"]

        # Step 2: AST analysis
        ast_bugs = detect_bugs(tree)

        # Step 3: Data flow analysis
        dataflow_bugs = analyze_dataflow(tree)

        # Step 4: Reachability analysis
        reachability_bugs = analyze_reachability(tree)

        # Step 5: Combine all findings
        bugs = (
            ast_bugs
            + dataflow_bugs
            + reachability_bugs
        )

        # Step 6: Remove duplicate findings
        unique_bugs = []

        seen = set()

        for bug in bugs:

            key = (
                bug.get("type"),
                bug.get("line"),
                bug.get("message")
            )

            if key not in seen:

                seen.add(key)
                unique_bugs.append(bug)

        # Step 7: AI Classification
        classified_bugs = []

        for bug in unique_bugs:

            classified_bug = self.classifier.classify(bug)

            classified_bugs.append(classified_bug)

        # Step 8: Return final findings
        return {
            "success": True,
            "bugs": classified_bugs
        }