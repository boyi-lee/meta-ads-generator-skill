# Verification Backends

A verifier receives the generated image, selected Product Identity, approved asset manifest and discriminating-attribute checklist. It returns JSON conforming to `contracts/verification_report.schema.json`.

It must explicitly report matched identity, competing candidate, confidence, critical mismatches, every checked attribute, repairability and targeted instructions. A single similarity score is invalid. If the verifier is unavailable or references are insufficient, return `manual_review` or block according to configuration.
