#!/usr/bin/env python3
"""Check the translation evidence required by a static website release."""

import argparse
from collections import Counter
from datetime import date
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys


ROUTES = {
    "fr": "french-native-copy",
    "sw": "swahili-native-copy",
    "lg": "language-standards/luganda-native-copy",
}
PLACEHOLDER = re.compile(r"\{[A-Za-z_][A-Za-z0-9_]*\}")
BRIEF_FIELDS = ("market", "reader", "purpose", "register", "source_revision")
ITEM_TYPES = {"copy", "cta", "form", "consent", "metadata", "navigation", "state", "testimonial"}


class PageLanguage(HTMLParser):
    value = ""

    def handle_starttag(self, tag, attrs):
        if tag == "html":
            self.value = dict(attrs).get("lang") or ""


def language(tag):
    return tag.partition("-")[0].lower()


def valid_review(record, brief, review):
    if not isinstance(review, dict):
        return False
    digest = hashlib.sha256(
        json.dumps({key: value for key, value in record.items() if key != "review"},
                   sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    reviewer = review.get("reviewer")
    sector = review.get("sector")
    try:
        reviewed_on = date.fromisoformat(review["date"])
    except (KeyError, TypeError, ValueError):
        return False
    return (
        review.get("status") == "approved"
        and isinstance(reviewer, str) and bool(reviewer.strip())
        and reviewer.strip() not in {"REQUIRED_FOR_BENCHMARK", "NOT_ASSESSED"}
        and isinstance(brief, dict) and review.get("market") == brief.get("market")
        and isinstance(sector, str) and bool(sector.strip())
        and reviewed_on <= date.today()
        and review.get("sha256") == digest
    )


def check_record(record, tag):
    findings = []
    brief = record.get("brief")
    if not isinstance(brief, dict) or any(
        not isinstance(brief.get(key), str) or not brief[key].strip() for key in BRIEF_FIELDS
    ):
        findings.append("complete the translation brief")
    if record.get("route") != ROUTES[language(tag)]:
        findings.append("activate the required native-copy route")
    if record.get("target_only_reread") is not True:
        findings.append("record the target-only reread")
    items = record.get("items")
    if not isinstance(items, list) or not items:
        return [*findings, "provide an inventory of reviewed copy"]

    seen = set()
    for item in items:
        if not isinstance(item, dict):
            findings.append("each copy item must be an object")
            continue
        item_id, kind, source, target = (item.get(key) for key in ("id", "kind", "source", "target"))
        if not isinstance(item_id, str) or not item_id.strip() or item_id in seen:
            findings.append("copy items require distinct IDs")
            continue
        seen.add(item_id)
        if not isinstance(kind, str) or kind not in ITEM_TYPES:
            findings.append(f"{item_id}: unknown copy type")
        if not all(isinstance(value, str) and value.strip() for value in (source, target)):
            findings.append(f"{item_id}: source and target are required")
        elif Counter(PLACEHOLDER.findall(source)) != Counter(PLACEHOLDER.findall(target)):
            findings.append(f"{item_id}: placeholders differ")
        if isinstance(target, str) and kind == "metadata" and "\u00ad" in target:
            findings.append(f"{item_id}: hidden soft hyphen in metadata")
    if not valid_review(record, brief, record.get("review")):
        findings.append("named native review for the current copy is missing or stale")
    return findings


def validate(manifest, dist):
    findings = []
    if manifest.get("version") != 1 or manifest.get("status") == "fixture-only":
        return ["invalid release evidence version or fixture-only evidence"]
    pages = manifest.get("pages")
    if not isinstance(pages, list):
        return ["pages must be a list"]
    records = {}
    for record in pages:
        if not isinstance(record, dict) or not isinstance(record.get("page"), str):
            findings.append("each review record needs a rendered page path")
            continue
        page = record["page"]
        if page in records:
            findings.append(f"{page}: duplicate review record")
        records[page] = record

    for file in sorted(dist.rglob("*.html")):
        page = file.relative_to(dist).as_posix()
        rendered = file.read_bytes()
        parser = PageLanguage()
        parser.feed(rendered.decode("utf-8"))
        tag = parser.value
        record = records.pop(page, None)
        prefix = page.split("/", 1)[0] if "/" in page else ""
        if language(tag) not in ROUTES:
            if record is not None or language(prefix) in ROUTES:
                findings.append(f"{page}: page language does not match a supported locale")
            continue
        if language(prefix) in ROUTES and language(prefix) != language(tag):
            findings.append(f"{page}: route prefix and page language disagree")
        if record is None or record.get("locale") != tag:
            findings.append(f"{page}: no matching locale copy record for {tag}")
            continue
        if record.get("rendered_sha256") != hashlib.sha256(rendered).hexdigest():
            findings.append(f"{page}: rendered HTML does not match the review record")
        findings.extend(f"{page}: {finding}" for finding in check_record(record, tag))
    findings.extend(f"{page}: review has no rendered page" for page in sorted(records))
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dist", type=Path)
    parser.add_argument("--manifest", type=Path)
    args = parser.parse_args()
    if not args.dist.is_dir() or not next(args.dist.rglob("*.html"), None):
        parser.error("rendered HTML directory required")
    try:
        if args.manifest is None or not args.manifest.is_file():
            manifest = {"version": 1, "pages": []}
        else:
            manifest = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
        findings = validate(manifest, args.dist) if isinstance(manifest, dict) else ["manifest must be an object"]
    except (OSError, ValueError) as error:
        print(f"locale-copy: {error}", file=sys.stderr)
        return 1
    for finding in findings:
        print(f"locale-copy: {finding}", file=sys.stderr)
    if findings:
        return 1
    print("locale-copy: PASS (review evidence and rendered HTML)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
