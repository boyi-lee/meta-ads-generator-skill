#!/usr/bin/env python3
"""Offline, fail-closed gates for the Meta Ads creative workflow."""
from __future__ import annotations

import hashlib
import json
import mimetypes
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin

FINAL_STATUSES = {
    "approved", "approved_with_manual_check", "blocked_product_identity",
    "blocked_policy", "blocked_verification", "failed_generation",
    "failed_max_retries", "cancelled",
}
DNA_DIMENSIONS = ("funnel", "awareness", "primary_jtbd", "maslow", "persuasion",
                  "behavioural_principle", "proof_type", "message_angle", "visual_pattern", "cta_role")


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def funnel_resolution(goal: str, audience: str = "", offer_present: bool = False) -> dict:
    goal = goal.lower()
    if goal in {"purchase", "conversion", "sales"} and offer_present:
        stage, confidence = "BOFU", 0.8
    elif goal in {"purchase", "conversion", "sales", "lead", "demo"}:
        stage, confidence = "MOFU", 0.65
    else:
        stage, confidence = "TOFU", 0.6
    return {"funnel_stage": stage, "reason": f"goal={goal}; audience={audience or 'unspecified'}", "confidence": confidence, "requires_confirmation": True}


def product_identity_gate(identity: dict) -> tuple[bool, list[str]]:
    missing = [key for key in ("product_identity_id", "source_page_url", "canonical_product_url", "product_title") if not identity.get(key)]
    if identity.get("evidence_status") != "sufficient":
        missing.append("evidence_status must be sufficient")
    if not identity.get("reference_assets"):
        missing.append("approved reference_assets")
    return not missing, missing


def asset_manifest(path: Path, source_url: str, role: str, approved: bool = True) -> dict:
    data = path.read_bytes()
    return {"source_url": source_url, "local_path": str(path), "sha256": hashlib.sha256(data).hexdigest(),
            "perceptual_hash": None, "dimensions": image_dimensions(data), "mime_type": mimetypes.guess_type(path.name)[0],
            "role": role, "approved": approved, "captured_at": utc_now()}


def image_dimensions(data: bytes) -> list[int] | None:
    if data.startswith(b"\x89PNG\r\n\x1a\n") and len(data) >= 24:
        return [int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")]
    if data[:2] == b"\xff\xd8":
        cursor = 2
        while cursor + 9 < len(data):
            if data[cursor] != 0xFF: cursor += 1; continue
            marker = data[cursor + 1]; size = int.from_bytes(data[cursor + 2:cursor + 4], "big")
            if marker in range(0xC0, 0xC4):
                return [int.from_bytes(data[cursor + 7:cursor + 9], "big"), int.from_bytes(data[cursor + 5:cursor + 7], "big")]
            cursor += max(size + 2, 2)
    return None


def token_similarity(left: str, right: str) -> float:
    a, b = set(re.findall(r"[\w]+", left.lower())), set(re.findall(r"[\w]+", right.lower()))
    return len(a & b) / len(a | b) if a | b else 1.0


def compare_dna(left: dict, right: dict, threshold: float = 0.72, max_shared: int = 2) -> dict:
    shared = [field for field in DNA_DIMENSIONS if field != "primary_jtbd" and left.get(field) == right.get(field)]
    hook_similarity = token_similarity(left.get("hook", ""), right.get("hook", ""))
    reasons = []
    if left.get("primary_jtbd") == right.get("primary_jtbd"): reasons.append("duplicate_primary_jtbd")
    if hook_similarity >= threshold: reasons.append("duplicate_semantic_hook")
    if len(shared) > max_shared: reasons.append("too_many_shared_dimensions")
    if left.get("proof_type") == right.get("proof_type") and left.get("visual_pattern") == right.get("visual_pattern"):
        reasons.append("duplicate_proof_visual_pair")
    if left.get("maslow") == right.get("maslow") and left.get("persuasion") == right.get("persuasion"):
        reasons.append("duplicate_motivation_persuasion_pair")
    return {"duplicate": bool(reasons), "reasons": reasons, "shared_dimensions": shared, "hook_similarity": round(hook_similarity, 3)}


def deterministic_image_checks(path: Path, required_ratio: float = 4 / 5) -> dict:
    issues = []
    if not path.exists(): return {"pass": False, "issues": ["file_missing"]}
    data = path.read_bytes()
    dimensions = image_dimensions(data)
    if not dimensions: issues.append("unsupported_or_corrupt_image")
    else:
        ratio = dimensions[0] / dimensions[1]
        if abs(ratio - required_ratio) > 0.03: issues.append("unexpected_aspect_ratio")
    return {"pass": not issues, "issues": issues, "dimensions": dimensions, "mime_type": mimetypes.guess_type(path.name)[0]}


def classify_failure(report: dict) -> dict:
    critical = report.get("critical_mismatches", [])
    if any("claim" in item or "policy" in item for item in critical): return {"type": "policy_or_claim_issue", "action": "remove unsupported claim; do not regenerate until evidence exists"}
    if any("identity" in item or "product" in item for item in critical): return {"type": "reference_repairable", "action": "return to product identity selection and pin exact references"}
    return {"type": report.get("repairability", "non_repairable"), "action": "apply only the verifier's targeted repair instructions"}


def final_gate(brief: dict, identity: dict, generation: dict, report: dict, *, minimum_confidence: float = 0.85,
               backend_supports_reference: bool = True, manual_fallback: bool = True, attempt_count: int = 1, max_attempts: int = 3) -> dict:
    ok, identity_issues = product_identity_gate(identity)
    critical = list(report.get("critical_mismatches", []))
    if not brief.get("approved"): critical.append("unapproved_image_brief")
    if not generation.get("output_path"): critical.append("missing_generation_output")
    if not ok: return manifest("blocked_product_identity", False, True, critical + identity_issues)
    if critical: return manifest("blocked_policy" if any("claim" in x or "policy" in x for x in critical) else "blocked_verification", False, True, critical)
    if report.get("verdict") == "manual_review" or not backend_supports_reference:
        return manifest("approved_with_manual_check" if manual_fallback else "blocked_verification", False, True, [])
    if report.get("verdict") != "pass" or report.get("confidence", 0) < minimum_confidence:
        return manifest("failed_max_retries" if attempt_count >= max_attempts else "blocked_verification", False, True, [])
    return manifest("approved", True, False, [], generation.get("attempt_id"))


def manifest(status: str, live_ready: bool, manual_check_required: bool, critical_failures: list[str], attempt_id: str | None = None) -> dict:
    assert status in FINAL_STATUSES
    if status != "approved": live_ready = False
    return {"status": status, "live_ready": live_ready, "manual_check_required": manual_check_required,
            "critical_failures": critical_failures, "approved_attempt_id": attempt_id}


def discover_products(page_html: str, source_url: str) -> list[dict]:
    """Extract compact JSON-LD Product candidates; caller must still resolve identity."""
    candidates = []
    for raw in re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', page_html, re.S | re.I):
        try: payload = json.loads(raw.strip())
        except json.JSONDecodeError: continue
        values = payload if isinstance(payload, list) else payload.get("@graph", [payload])
        for value in values:
            if value.get("@type") not in ("Product", ["Product"]): continue
            images = value.get("image", []); images = [images] if isinstance(images, str) else images
            candidates.append({"product_identity_id": value.get("sku") or value.get("productID") or value.get("name", "").lower().replace(" ", "-"),
                               "source_page_url": source_url, "canonical_product_url": urljoin(source_url, value.get("url", source_url)),
                               "product_title": value.get("name"), "sku": value.get("sku"), "variant_id": None, "variant_options": {},
                               "distinguishing_attributes": [], "reference_assets": [{"source_url": urljoin(source_url, image), "role": "hero", "approved": False} for image in images],
                               "evidence_status": "ambiguous"})
    return candidates
