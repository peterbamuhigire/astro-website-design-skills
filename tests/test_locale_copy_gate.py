import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
GATE = ROOT / "scripts" / "validate-locale-copy.py"
FIXTURES = ROOT / "fixtures" / "website-multilingual"


def render_html(tag, body=""):
    return f'<html lang="{tag}"><body>{body}</body></html>'.encode("utf-8")


def run_gate(tmp_path, tag, manifest=None, *, prefix=None, body=""):
    dist = tmp_path / "dist"
    manifest_path = tmp_path / "locale-copy.json"
    directory = dist / (tag if prefix is None else prefix)
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "index.html").write_bytes(render_html(tag, body))
    if manifest is not None:
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(GATE), str(dist), "--manifest", str(manifest_path)],
        capture_output=True, text=True, check=False,
    )


def sample_record(tag, route):
    return {
        "page": f"{tag}/index.html", "locale": tag, "route": route,
        "rendered_sha256": hashlib.sha256(render_html(tag)).hexdigest(),
        "brief": {
            "market": "Synthetic market", "reader": "Shop customer", "purpose": "Request a repair",
            "register": "Plain and respectful", "source_revision": "fixture-1",
        },
        "target_only_reread": True,
        "items": [{
            "id": "date-option", "kind": "form",
            "source": "Pick another day after {date}.", "target": "{date}",
        }],
    }


def synthetic_review(record):
    payload = json.dumps(record, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    record["review"] = {
        "status": "approved", "reviewer": "Synthetic test reviewer", "market": "Synthetic market",
        "sector": "Repair services", "date": "2025-01-02",
        "sha256": hashlib.sha256(payload.encode("utf-8")).hexdigest(),
    }


@pytest.mark.parametrize(("tag", "route"), [
    ("fr-RW", "french-native-copy"), ("sw-TZ", "swahili-native-copy"),
    ("lg-UG", "language-standards/luganda-native-copy"),
])
def test_release_requires_native_route_and_current_review(tmp_path, tag, route):
    record = sample_record(tag, route)
    synthetic_review(record)
    manifest = {"version": 1, "pages": [record]}
    assert run_gate(tmp_path, tag, manifest).returncode == 0
    record["items"][0]["target"] += " changed"
    result = run_gate(tmp_path, tag, manifest)
    assert result.returncode == 1
    assert "missing or stale" in result.stderr


def test_rendered_copy_cannot_change_after_native_review(tmp_path):
    tag = "fr-RW"
    record = sample_record(tag, "french-native-copy")
    original_copy = "Choisissez une date."
    revised_copy = "Votre réparation est confirmée."
    record["rendered_sha256"] = hashlib.sha256(render_html(tag, original_copy)).hexdigest()
    synthetic_review(record)
    manifest = {"version": 1, "pages": [record]}
    assert run_gate(tmp_path, tag, manifest, body=original_copy).returncode == 0

    result = run_gate(tmp_path, tag, body=revised_copy)
    assert result.returncode == 1
    assert "rendered HTML does not match" in result.stderr

    record["rendered_sha256"] = hashlib.sha256(render_html(tag, revised_copy)).hexdigest()
    result = run_gate(tmp_path, tag, manifest, body=revised_copy)
    assert result.returncode == 1
    assert "missing or stale" in result.stderr


def test_review_without_rendered_digest_is_incomplete(tmp_path):
    record = sample_record("lg", "language-standards/luganda-native-copy")
    del record["rendered_sha256"]
    synthetic_review(record)
    result = run_gate(tmp_path, "lg", {"version": 1, "pages": [record]})
    assert result.returncode == 1
    assert "rendered HTML does not match" in result.stderr


@pytest.mark.parametrize("kind", ["form", "metadata", "cta", "consent", "navigation", "state"])
def test_a_review_does_not_override_placeholder_loss(tmp_path, kind):
    record = sample_record("fr", "french-native-copy")
    record["items"][0].update(kind=kind, target="Sans date.")
    synthetic_review(record)
    result = run_gate(tmp_path, "fr", {"version": 1, "pages": [record]})
    assert result.returncode == 1
    assert "date-option: placeholders differ" in result.stderr


def test_missing_evidence_blocks_luganda_but_not_english_only_build(tmp_path):
    assert run_gate(tmp_path / "en", "en-UG").returncode == 0
    assert "no matching locale copy record" in run_gate(tmp_path / "lg", "lg-UG").stderr
    assert "page language does not match" in run_gate(tmp_path / "mismatch", "en", prefix="lg").stderr


def test_draft_without_route_brief_or_native_review_is_blocked(tmp_path):
    record = sample_record("sw", "raw-copy")
    del record["brief"]["register"]
    record["target_only_reread"] = False
    result = run_gate(tmp_path, "sw", {"version": 1, "pages": [record]})
    assert result.returncode == 1
    assert "complete the translation brief" in result.stderr
    assert "activate the required native-copy route" in result.stderr
    assert "record the target-only reread" in result.stderr
    assert "missing or stale" in result.stderr


def test_hidden_metadata_soft_hyphen_blocks_release(tmp_path):
    record = sample_record("lg", "language-standards/luganda-native-copy")
    record["items"][0].update(kind="metadata", target="Kalo\u00ad Works {date}")
    synthetic_review(record)
    result = run_gate(tmp_path, "lg", {"version": 1, "pages": [record]})
    assert result.returncode == 1
    assert "hidden soft hyphen in metadata" in result.stderr


def test_fixture_approves_no_native_copy(tmp_path):
    fixture = json.loads((FIXTURES / "native-review.json").read_text(encoding="utf-8"))
    assert {review["locale"] for review in fixture["reviews"]} == {"fr", "sw", "lg"}
    assert all(review["status"] == "NOT_ASSESSED" and not review["approved"] for review in fixture["reviews"])
    result = run_gate(tmp_path, "fr", fixture)
    assert result.returncode == 1
    assert "fixture-only evidence" in result.stderr
