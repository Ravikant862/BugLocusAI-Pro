import ast
from flask import Blueprint, jsonify, request, session, send_file, render_template, redirect, url_for
from services.history_service import get_recent_scans, compare_scans, get_notifications, mark_notifications_read, get_scan, save_scan
from services.report_service import build_pdf
from services.project_service import scan_project
from services.sast_service import SASTService

advanced_bp=Blueprint("advanced", __name__)
service=SASTService()

def auth_json():
    return "user_id" in session

@advanced_bp.route("/api/project-scan", methods=["POST"])
def project_scan():
    if not auth_json(): return jsonify({"success":False,"message":"Authentication required."}),401
    f=request.files.get("project")
    if not f: return jsonify({"success":False,"message":"Upload a ZIP project first."}),400
    result=scan_project(f,service)
    if result.get("success"):
        # Keep project-level result in a compact history record.
        bugs=result["findings"]
        filename=f.filename or "project.zip"
        save_scan(session["user_id"], filename, "\n".join(b.get("file","") for b in bugs) or filename, bugs, result["score"])
    return jsonify(result), 200 if result.get("success") else 400

@advanced_bp.route("/api/compare")
def compare():
    if not auth_json(): return jsonify({"success":False,"message":"Authentication required."}),401
    try: older=int(request.args.get("older")); newer=int(request.args.get("newer"))
    except (TypeError,ValueError): return jsonify({"success":False,"message":"Select two scans."}),400
    result=compare_scans(session["user_id"],older,newer)
    return jsonify({"success":bool(result),"result":result,"message":"Scans must belong to your account." if not result else ""})

@advanced_bp.route("/api/notifications/read", methods=["POST"])
def notifications_read():
    if not auth_json(): return jsonify({"success":False}),401
    mark_notifications_read(session["user_id"]); return jsonify({"success":True})

@advanced_bp.route("/api/notifications")
def notifications():
    if not auth_json(): return jsonify({"success":False}),401
    items,unread=get_notifications(session["user_id"]); return jsonify({"success":True,"items":items,"unread":unread})

@advanced_bp.route("/report/<int:scan_id>.pdf")
def report(scan_id):
    if not auth_json(): return redirect(url_for("auth.login"))
    scan=get_scan(session["user_id"],scan_id)
    if not scan: return "Not found",404
    return send_file(build_pdf(scan), mimetype="application/pdf", as_attachment=True, download_name=f"buglocus-scan-{scan_id}.pdf")

@advanced_bp.route("/api/assistant", methods=["POST"])
def assistant():
    if not auth_json(): return jsonify({"success":False,"message":"Authentication required."}),401
    data=request.get_json(silent=True)
    if data is None: data={}
    if not isinstance(data, dict): return jsonify({"success":False,"message":"Request body must be a JSON object."}),400
    code=data.get("code",""); question=data.get("question","")
    if not isinstance(code, str): return jsonify({"success":False,"message":"Code must be a string."}),400
    if not isinstance(question, str): return jsonify({"success":False,"message":"Question must be a string."}),400
    question=question.lower()
    if not code.strip(): return jsonify({"success":False,"message":"Add code to the workbench first."}),400
    try: tree=ast.parse(code)
    except SyntaxError as e: return jsonify({"success":False,"message":f"The code has a syntax error on line {e.lineno}."}),400
    lines=len(code.splitlines()); funcs=sum(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) for n in ast.walk(tree)); loops=sum(isinstance(n,(ast.For,ast.While)) for n in ast.walk(tree));
    if any(k in question for k in ("security","vulnerab","safe")):
        answer="Focus on secrets, SQL/command injection, unsafe deserialization, shell execution, and input validation. BugLocus currently checks hardcoded secrets, SQL injection, command injection and runtime/control-flow issues."
    elif any(k in question for k in ("optimize","performance","fast","complexity")):
        answer=f"This file has {lines} lines, {funcs} function(s), and {loops} loop(s). Review nested loops, repeated database/network calls, and work that can be moved outside loops. For large inputs, nested loops are the first O(n²)-style pattern to inspect."
    elif any(k in question for k in ("refactor","clean","readable")):
        answer="Refactoring priorities: keep functions small, give variables intent-revealing names, remove duplication, isolate I/O from business logic, and replace magic values with named constants. Use the generated finding fixes as a safe first pass."
    else:
        answer=f"I inspected the Python AST: {lines} lines and {funcs} function(s). Ask me about security, performance, refactoring, tests, or a specific finding and I’ll focus the review."
    return jsonify({"success":True,"answer":answer})
