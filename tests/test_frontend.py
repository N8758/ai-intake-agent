from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_three_frontend_files_exist():
    frontend = PROJECT_ROOT / "frontend"
    for name in ("index.html", "style.css", "script.js"):
        assert (frontend / name).is_file()


def test_frontend_contains_no_credentials():
    frontend = PROJECT_ROOT / "frontend"
    content = "\n".join(
        (frontend / name).read_text(encoding="utf-8")
        for name in ("index.html", "style.css", "script.js")
    )
    lowered = content.lower()
    assert "gsk_" not in lowered
    assert "supabase.co" not in lowered
    assert "database_url" not in lowered


def test_frontend_reuses_existing_pdf_and_history_routes():
    script = (PROJECT_ROOT / "frontend" / "script.js").read_text(
        encoding="utf-8"
    )
    assert "/pipeline/upload-pdf" in script
    assert "/documents" in script
    assert "/jobs/" in script


def test_frontend_has_sanitized_provider_error_handling():
    script = (PROJECT_ROOT / "frontend" / "script.js").read_text(
        encoding="utf-8"
    )
    html = (PROJECT_ROOT / "frontend" / "index.html").read_text(
        encoding="utf-8"
    )
    assert "resource_exhausted" in script
    assert "AI Providers" in html
    assert "Agent Pipeline" in html


def test_activity_error_sanitizer():
    from app.api.logs import sanitize_log_message

    sanitized = sanitize_log_message(
        "429 RESOURCE_EXHAUSTED API_KEY=gsk_secret"
    )
    assert "429" not in sanitized
    assert "gsk_" not in sanitized
