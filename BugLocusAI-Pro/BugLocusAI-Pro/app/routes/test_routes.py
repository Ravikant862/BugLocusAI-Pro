from flask import Blueprint, request, jsonify

from ai.test_generator import TestGenerator


test_bp = Blueprint("test", __name__)

test_generator = TestGenerator()


@test_bp.route("/test", methods=["POST"])
def generate_test():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Request body is required"
        }), 400

    code = data.get("code")
    bug = data.get("bug")

    if not isinstance(code, str) or not code.strip():
        return jsonify({
            "success": False,
            "message": "Code is required"
        }), 400

    if not isinstance(bug, dict) or not bug:
        return jsonify({
            "success": False,
            "message": "Bug information is required"
        }), 400

    result = test_generator.generate_test(
        code,
        bug
    )

    return jsonify(result)
