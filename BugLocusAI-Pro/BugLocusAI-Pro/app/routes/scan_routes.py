from flask import Blueprint, request, jsonify, session

from services.sast_service import SASTService
from services.history_service import save_scan


scan_bp = Blueprint("scan", __name__)

sast_service = SASTService()


@scan_bp.route("/", methods=["GET"])
def api_home():

    return jsonify({
        "success": True,
        "message": "BugLocus-AI API is running"
    })


@scan_bp.route("/scan", methods=["POST"])
def scan_code():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Request body is required"
        }), 400

    code = data.get("code")

    if not isinstance(code, str) or not code.strip():
        return jsonify({
            "success": False,
            "message": "Code is required"
        }), 400

    # Run SAST analysis
    filename = data.get("filename", "untitled.py")
    if not isinstance(filename, str):
        return jsonify({"success": False, "message": "Filename must be a string."}), 400

    result = sast_service.analyze(code)

    # Invalid Python code
    if not result["success"]:

        return jsonify({
            "success": False,
            "message": "Invalid Python code",
            "error": result["error"],
            "line": result["line"]
        }), 400

    bugs = result["bugs"]
    counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
    for bug in bugs:
        sev = str(bug.get("severity", "LOW")).upper()
        if sev in counts:
            counts[sev] += 1
    penalty = counts["CRITICAL"] * 25 + counts["HIGH"] * 12 + counts["MEDIUM"] * 6 + counts["LOW"] * 3
    score = max(0, 100 - penalty)

    scan_id = None
    if session.get("user_id"):
        scan_id = save_scan(
            session["user_id"],
            filename,
            code,
            bugs,
            score
        )

    return jsonify({
        "success": True,
        "message": "Code analysis completed",
        "scan_id": scan_id,
        "result": {
            "bugs": bugs,
            "score": score
        }
    })
