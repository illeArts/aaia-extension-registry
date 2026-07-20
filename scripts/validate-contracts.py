#!/usr/bin/env python3
"""
AAIA Extension Registry — Contract Validator

Prüft Konsistenz zwischen:
  1. contracts/permission-contract.v0.7.2.json  — kanonische Permissions-Liste
  2. schemas/extension-entry.v0.7.2.schema.json — JSON Schema für Registry-Einträge
  3. registry/index.json                         — Registry-Einträge (wenn vorhanden)

Aufruf: python3 scripts/validate-contracts.py
Exit 0 = alles konsistent, Exit 1 = Abweichung gefunden.
"""
from __future__ import annotations
import json, sys, pathlib

ROOT = pathlib.Path(__file__).parent.parent

def load(path: str) -> dict:
    p = ROOT / path
    if not p.exists():
        print(f"FEHLER: {path} nicht gefunden")
        sys.exit(1)
    with p.open(encoding="utf-8") as f:
        return json.load(f)

def main() -> None:
    errors: list[str] = []

    contract = load("contracts/permission-contract.v0.7.2.json")
    schema   = load("schemas/extension-entry.v0.7.2.schema.json")

    # ── 1. ContractVersion ────────────────────────────────────────────────────
    contract_ver = contract.get("contractVersion")
    if contract_ver != "0.7.2":
        errors.append(f"contract.contractVersion = {contract_ver!r}, erwartet '0.7.2'")

    # ── 2. SDK-Mindestversion ─────────────────────────────────────────────────
    min_sdk = contract.get("minimumSdkVersion")
    if min_sdk != "2.2.1":
        errors.append(f"contract.minimumSdkVersion = {min_sdk!r}, erwartet '2.2.1'")

    # ── 3. unknownPermissionPolicy ────────────────────────────────────────────
    policy = contract.get("unknownPermissionPolicy")
    if policy != "deny":
        errors.append(f"contract.unknownPermissionPolicy = {policy!r}, erwartet 'deny'")

    # ── 4. Canonical permission IDs ───────────────────────────────────────────
    EXPECTED_IDS = {
        "duki.observe", "duki.analyze", "duki.work", "duki.communicate",
        "duki.admin", "duki.approve",
        "email.read", "email.reply-draft", "email.send",
    }
    contract_ids = set(contract.get("permissions", []))
    if contract_ids != EXPECTED_IDS:
        missing = EXPECTED_IDS - contract_ids
        extra   = contract_ids - EXPECTED_IDS
        if missing:
            errors.append(f"contract fehlen IDs: {sorted(missing)}")
        if extra:
            errors.append(f"contract hat unbekannte IDs: {sorted(extra)}")

    # ── 5. Schema permission enum == contract permissions ─────────────────────
    props = schema.get("properties", {})
    perm_prop = props.get("permissions", {})
    schema_items = perm_prop.get("items", {})
    schema_ids = set(schema_items.get("enum", []))
    if schema_ids != contract_ids:
        missing = contract_ids - schema_ids
        extra   = schema_ids - contract_ids
        if missing:
            errors.append(f"Schema-Enum fehlen IDs: {sorted(missing)}")
        if extra:
            errors.append(f"Schema-Enum hat unbekannte IDs: {sorted(extra)}")

    # ── 6. Schema additionalProperties == false ───────────────────────────────
    if schema.get("additionalProperties") is not False:
        errors.append("schema.additionalProperties muss false sein")

    # ── 7. contractVersion in schema required ─────────────────────────────────
    required = schema.get("required", [])
    if "contractVersion" not in required:
        errors.append("schema.required muss 'contractVersion' enthalten")

    # ── 8. Extension kinds match ──────────────────────────────────────────────
    EXPECTED_KINDS = {"module", "plugin", "connector", "theme", "language-pack"}
    contract_kinds = set(contract.get("extensionKinds", []))
    schema_kind_enum = set(props.get("kind", {}).get("enum", []))
    if contract_kinds != EXPECTED_KINDS:
        errors.append(f"contract.extensionKinds {sorted(contract_kinds)} != erwartet {sorted(EXPECTED_KINDS)}")
    if schema_kind_enum != EXPECTED_KINDS:
        errors.append(f"schema.kind.enum {sorted(schema_kind_enum)} != erwartet {sorted(EXPECTED_KINDS)}")

    # ── 9. Validate registry index entries against schema (basic) ─────────────
    index_path = ROOT / "registry" / "index.json"
    if index_path.exists():
        with index_path.open(encoding="utf-8") as f:
            index = json.load(f)
        entries = index if isinstance(index, list) else index.get("entries", [])
        for entry in entries:
            eid = entry.get("id", "<no-id>")
            # Check permissions field only contains known IDs
            for pid in entry.get("permissions", []):
                if pid not in contract_ids:
                    errors.append(f"registry entry '{eid}': unbekannte permission '{pid}'")
            # Check kind is valid
            if "kind" in entry and entry["kind"] not in EXPECTED_KINDS:
                errors.append(f"registry entry '{eid}': unbekannte kind '{entry['kind']}'")

    # ── Report ────────────────────────────────────────────────────────────────
    if errors:
        print(f"FEHLGESCHLAGEN — {len(errors)} Fehler:")
        for e in errors:
            print(f"  ✗ {e}")
        sys.exit(1)
    else:
        print(f"OK — permission-contract.v0.7.2.json und extension-entry.v0.7.2.schema.json konsistent")
        print(f"     {len(contract_ids)} Permissions, {len(contract_kinds)} Kinds, SDK >= {min_sdk}")

if __name__ == "__main__":
    main()
