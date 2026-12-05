from flask import Blueprint, render_template, redirect, url_for, session, abort

from services.history_service import get_user_stats, get_recent_scans, get_scan

dashboard_bp = Blueprint("dashboard", __name__)


def _require_login():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    return None


@dashboard_bp.route("/dashboard")
def dashboard():
    guard = _require_login()
    if guard:
        return guard

    stats = get_user_stats(session["user_id"])
    recent = get_recent_scans(session["user_id"])
    return render_template(
        "dashboard.html",
        user=session.get("user"),
        stats=stats,
        recent=recent
    )


@dashboard_bp.route("/history/<int:scan_id>")
def scan_detail(scan_id):
    guard = _require_login()
    if guard:
        return guard

    scan = get_scan(session["user_id"], scan_id)
    if not scan:
        abort(404)
    return render_template("scan_detail.html", user=session.get("user"), scan=scan)
