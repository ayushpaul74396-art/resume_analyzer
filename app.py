"""Smart Resume Analyzer with AI-Based Feedback — Flask Application."""

import json
import os
import secrets
import tempfile
from flask import (
    Flask,
    Response,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)
from werkzeug.utils import secure_filename

from analyzer import analyze_resume_text, get_nlp_status
from analyzer.nlp_matcher import load_roles
from analyzer.parser import allowed_file, extract_text
from database import (
    delete_analysis,
    get_analysis,
    init_db,
    list_analyses,
    save_analysis,
)

MAX_JD_CHARS = 20000

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB limit

init_db()


@app.errorhandler(413)
def file_too_large(_err):
    flash("File is too large. Please upload a PDF, DOCX, or TXT file under 5 MB.", "error")
    return redirect(url_for("index"))


@app.route("/", methods=["GET"])
def index():
    roles = load_roles()
    recent = list_analyses(limit=5)
    return render_template(
        "index.html",
        roles=roles,
        recent=recent,
        nlp_backend=get_nlp_status(),
    )


@app.route("/analyze", methods=["POST"])
def analyze():
    target_role = request.form.get("target_role", "AI / ML Engineer").strip()
    custom_jd = request.form.get("custom_jd", "").strip()
    pasted_text = request.form.get("resume_text", "").strip()
    uploaded_file = request.files.get("resume_file")

    if len(custom_jd) > MAX_JD_CHARS:
        flash("Custom Job Description is too long. Please keep it under 20,000 characters.", "error")
        return redirect(url_for("index"))

    text = ""
    display_name = "pasted_resume.txt"

    try:
        if uploaded_file and uploaded_file.filename:
            orig_name = uploaded_file.filename
            if not allowed_file(orig_name):
                flash("Unsupported format. Please upload a PDF, DOCX, or TXT resume.", "error")
                return redirect(url_for("index"))

            orig_ext = os.path.splitext(orig_name)[1].lower()
            safe_name = secure_filename(orig_name)
            if not safe_name or os.path.splitext(safe_name)[1].lower() != orig_ext:
                safe_name = f"resume{orig_ext}"
            display_name = safe_name

            tmp_path = None
            try:
                with tempfile.NamedTemporaryFile(delete=False, suffix=orig_ext) as tmp:
                    tmp_path = tmp.name
                    uploaded_file.save(tmp)
                text = extract_text(tmp_path)
            finally:
                if tmp_path and os.path.exists(tmp_path):
                    os.remove(tmp_path)

        elif pasted_text:
            text = pasted_text
            display_name = "pasted_resume.txt"
        else:
            flash("Please upload a resume file (PDF/DOCX/TXT) or paste your resume text.", "error")
            return redirect(url_for("index"))

        if len(text.split()) < 25:
            flash("Resume text looks too short (under 25 words). Please provide a complete resume.", "error")
            return redirect(url_for("index"))

        result = analyze_resume_text(
            text=text,
            target_role=target_role,
            filename=display_name,
            custom_jd=custom_jd if custom_jd else None,
        )
        analysis_id = save_analysis(result)
        return redirect(url_for("dashboard", analysis_id=analysis_id))

    except ValueError as exc:
        app.logger.warning("Validation error during analysis: %s", exc)
        flash(str(exc), "error")
        return redirect(url_for("index"))
    except Exception:
        app.logger.exception("Resume analysis failed for %s", display_name)
        flash(
            "Could not analyze this resume. Please make sure it is a valid text-based PDF, DOCX, or TXT file.",
            "error",
        )
        return redirect(url_for("index"))


@app.route("/dashboard/<int:analysis_id>", methods=["GET"])
def dashboard(analysis_id: int):
    report = get_analysis(analysis_id)
    if not report:
        flash("Analysis report not found.", "error")
        return redirect(url_for("history"))
    return render_template("dashboard.html", report=report)


@app.route("/history", methods=["GET"])
def history():
    analyses = list_analyses(limit=50)
    return render_template("history.html", analyses=analyses)


@app.route("/delete/<int:analysis_id>", methods=["POST"])
def delete_report(analysis_id: int):
    if delete_analysis(analysis_id):
        flash("Analysis deleted.", "info")
    else:
        flash("Report not found.", "error")
    return redirect(url_for("history"))


@app.route("/report/<int:analysis_id>/download", methods=["GET"])
def download_report(analysis_id: int):
    report = get_analysis(analysis_id)
    if not report:
        return jsonify({"error": "Report not found"}), 404
    raw_base = os.path.splitext(report.get("filename", "resume"))[0]
    safe_base = secure_filename(raw_base) or "resume"
    payload = json.dumps(report, indent=2)
    return Response(
        payload,
        mimetype="application/json",
        headers={
            "Content-Disposition": f'attachment; filename="{safe_base}_analysis_report.json"'
        },
    )


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "nlp_backend": get_nlp_status()})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    host = os.environ.get("HOST", "127.0.0.1")
    app.run(host=host, port=port, debug=False)