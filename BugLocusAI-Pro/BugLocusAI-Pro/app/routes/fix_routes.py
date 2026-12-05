from flask import Blueprint, request, jsonify

from ai.fix_generator import FixGenerator


fix_bp = Blueprint("fix", __name__)

fix_generator = FixGenerator()


@fix_bp.route("/fix", methods=["POST"])
def generate_fix():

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

    result = fix_generator.generate_fix(
        code,
        bug
    )

    return jsonify(result)
