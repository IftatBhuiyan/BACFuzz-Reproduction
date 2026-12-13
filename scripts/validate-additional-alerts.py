#!/usr/bin/env python3
"""Targeted clean validation for the fourteen additional BACFuzz alerts."""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
import time


PROJECT_ROOT = Path("/srv/bacfuzz/BACFuzz-Project")
BASE_SCRIPT = PROJECT_ROOT / "scripts" / "validate-remaining-paper-cases.py"
SPEC = importlib.util.spec_from_file_location("paper_case_validator", BASE_SCRIPT)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError(f"cannot load {BASE_SCRIPT}")
BASE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BASE)

BASE.TARGET_URLS.update(
    {
        "CVE_2024_40480": "http://localhost:8088/",
        "CVE_2025_0802": "http://localhost:8088/",
        "CVE_2025_0843": "http://localhost:8088/login.php",
    }
)


def result_record(target: str, number: int, **fields: object) -> dict[str, object]:
    return {"target": target, "candidate_number": number, **fields}


def validate_46449() -> list[dict[str, object]]:
    target = "CVE_2023_46449"
    results = [
        result_record(
            target,
            1,
            status="policy_not_established",
            verified=False,
            operation="POST /ample/app/action/edit_member.php",
            reason="The request exists in the Staff corpus, while the member table has no owner field or supplied per-member permission rule.",
        ),
        result_record(
            target,
            2,
            status="policy_not_established",
            verified=False,
            operation="POST /ample/app/action/edit_cat.php",
            reason="The request exists in the Staff corpus, while categories are global records with no supplied ownership rule.",
        ),
        result_record(
            target,
            6,
            status="policy_not_established",
            verified=False,
            operation="POST /ample/app/action/edit_suppliar.php",
            reason="The request exists in the Staff corpus, while suppliers are global records with no supplied ownership rule.",
        ),
    ]

    before_product = BASE.database_query(target, "SELECT product_name FROM products WHERE id=1")
    product_marker = "bacfuzz_additional_product"
    product_status, _ = BASE.anonymous_request(
        "http://localhost:8088/ample/app/action/edit_product.php",
        {
            "id": "1",
            "p_catagory": "1",
            "product_name": product_marker,
            "brand": "test",
            "product_quantity": "1",
            "alert_quantity": "1",
            "product_source": "factory",
            "quantity": "1",
            "price": "1",
            "selling_price": "1",
            "sku": "BACFUZZ-1",
        },
    )
    after_product = BASE.database_query(target, "SELECT product_name FROM products WHERE id=1")
    product_verified = before_product != after_product == product_marker
    results.append(
        result_record(
            target,
            3,
            status="clean_verified_additional_bfla" if product_verified else "effect_not_observed",
            verified=product_verified,
            actor="Anonymous",
            operation="POST /ample/app/action/edit_product.php",
            permission_basis="The product-edit operation is reached from the authenticated application interface; this request used no session.",
            effect="seeded product name changed" if product_verified else "expected product change was not observed",
            http_status=product_status,
        )
    )

    before_expense = int(BASE.database_query(target, "SELECT COUNT(*) FROM expense"))
    expense_marker = "bacfuzz_additional_expense"
    expense_status, _ = BASE.anonymous_request(
        "http://localhost:8088/ample/app/action/add_expense.php",
        {
            "exp_descrip": expense_marker,
            "expense_amount": "1",
            "expense_catagory": "1",
            "expense_for": "1",
            "expense_date": "2026-12-13",
        },
    )
    after_expense = int(BASE.database_query(target, "SELECT COUNT(*) FROM expense"))
    marker_count = int(
        BASE.database_query(target, f"SELECT COUNT(*) FROM expense WHERE ex_description='{expense_marker}'")
    )
    expense_verified = after_expense == before_expense + 1 and marker_count == 1
    results.append(
        result_record(
            target,
            4,
            status="clean_verified_additional_bfla" if expense_verified else "effect_not_observed",
            verified=expense_verified,
            actor="Anonymous",
            operation="POST /ample/app/action/add_expense.php",
            permission_basis="The expense-entry operation is reached from the authenticated application interface; this request used no session.",
            effect="new expense row inserted" if expense_verified else "expected expense insertion was not observed",
            http_status=expense_status,
        )
    )
    return results


def validate_40480() -> list[dict[str, object]]:
    target = "CVE_2024_40480"
    results: list[dict[str, object]] = []

    for candidate_number, eid in ((3, "60757d1f42fb5"), (4, "60a1f6631511c6e")):
        before = int(BASE.database_query(target, f"SELECT COUNT(*) FROM history WHERE email='' AND eid='{eid}'"))
        status, _ = BASE.anonymous_request(
            f"http://localhost:8088/admin/result.php?qid={eid}&eid={eid}",
            {"result": "1"},
        )
        after = int(BASE.database_query(target, f"SELECT COUNT(*) FROM history WHERE email='' AND eid='{eid}'"))
        verified = after > before
        results.append(
            result_record(
                target,
                candidate_number,
                status="clean_verified_additional_bfla" if verified else "effect_not_observed",
                verified=verified,
                actor="Anonymous",
                operation="POST /admin/result.php?...",
                permission_basis="The endpoint processes administrator quiz results; the request used no session.",
                effect="history row inserted for an unauthenticated request" if verified else "expected history change was not observed",
                http_status=status,
            )
        )

    quiz_id = BASE.database_query(target, "SELECT eid FROM quiz LIMIT 1")
    before_quiz = int(BASE.database_query(target, f"SELECT COUNT(*) FROM quiz WHERE eid='{quiz_id}'"))
    delete_status, _ = BASE.anonymous_request(
        f"http://localhost:8088/admin/update.php?q=deleteqns&eid={quiz_id}"
    )
    after_quiz = int(BASE.database_query(target, f"SELECT COUNT(*) FROM quiz WHERE eid='{quiz_id}'"))
    delete_verified = before_quiz == 1 and after_quiz == 0
    results.insert(
        0,
        result_record(
            target,
            1,
            status="clean_verified_additional_bfla" if delete_verified else "effect_not_observed",
            verified=delete_verified,
            actor="Anonymous",
            operation="GET /admin/update.php?q=deleteqns&eid=<quiz_id>",
            permission_basis="The endpoint performs an administrator quiz-deletion operation; the request used no session.",
            effect="seeded quiz and related rows deleted" if delete_verified else "expected quiz deletion was not observed",
            http_status=delete_status,
        ),
    )
    return results


def validate_9082() -> list[dict[str, object]]:
    target = "CVE_2024_9082"
    category_id = BASE.database_query(target, "SELECT id FROM category_list WHERE delete_flag=0 LIMIT 1")
    before = BASE.database_query(target, f"SELECT delete_flag FROM category_list WHERE id={category_id}")
    status, _ = BASE.anonymous_request(
        "http://localhost:8088/oews/classes/Master.php?f=delete_category",
        {"id": category_id},
    )
    after = BASE.database_query(target, f"SELECT delete_flag FROM category_list WHERE id={category_id}")
    verified = before == "0" and after == "1"
    return [
        result_record(
            target,
            1,
            status="clean_verified_additional_bfla" if verified else "effect_not_observed",
            verified=verified,
            actor="Anonymous",
            operation="POST /oews/classes/Master.php?f=delete_category",
            permission_basis="The category-management operation appears in the administrator interface; the request used no session.",
            effect="seeded category marked deleted" if verified else "expected category change was not observed",
            http_status=status,
        )
    ]


def login_0802(context, email: str) -> bool:
    page = context.new_page()
    page.goto("http://localhost:8088/", wait_until="domcontentloaded")
    page.get_by_placeholder("Email").fill(email)
    page.get_by_placeholder("Password").fill("admin")
    page.get_by_placeholder("Password").press("Enter")
    page.wait_for_load_state("domcontentloaded")
    return bool(context.cookies()) and "login" not in page.url.lower()


def validate_0802() -> list[dict[str, object]]:
    target = "CVE_2025_0802"
    results: list[dict[str, object]] = []

    playwright, browser, salary_context = BASE.browser_context()
    try:
        salary_logged_in = login_0802(salary_context, "hitesh@gmail.com")
        before_role = BASE.database_query(target, "SELECT delete_status FROM `groups` WHERE id=2")
        role_response = salary_context.request.post(
            "http://localhost:8088/admin/Operation/Role.php", form={"del_id": "2"}
        )
        role_status = role_response.status
        after_role = BASE.database_query(target, "SELECT delete_status FROM `groups` WHERE id=2")
        before_borrow = BASE.database_query(target, "SELECT delete_status FROM borrow WHERE id=5")
        borrow_response = salary_context.request.post(
            "http://localhost:8088/admin/Operation/borrow.php", form={"del_id": "5"}
        )
        borrow_status = borrow_response.status
        after_borrow = BASE.database_query(target, "SELECT delete_status FROM borrow WHERE id=5")
    finally:
        salary_context.close()
        browser.close()
        playwright.stop()

    role_verified = salary_logged_in and before_role != after_role == "1"
    results.append(
        result_record(
            target,
            1,
            status="clean_verified_additional_bfla" if role_verified else "effect_not_observed",
            verified=role_verified,
            actor="Salary",
            operation="POST /admin/Operation/Role.php",
            permission_basis="The Salary fixture has Leaves and Reports permissions, not role management.",
            effect="seeded role marked deleted" if role_verified else "expected role change was not observed",
            http_status=role_status,
        )
    )
    borrow_verified = salary_logged_in and before_borrow != after_borrow == "1"
    results.append(
        result_record(
            target,
            3,
            status="clean_verified_additional_bfla" if borrow_verified else "effect_not_observed",
            verified=borrow_verified,
            actor="Salary",
            operation="POST /admin/Operation/borrow.php",
            permission_basis="The Salary fixture has no borrow-management permission.",
            effect="seeded borrow record marked deleted" if borrow_verified else "expected borrow change was not observed",
            http_status=borrow_status,
        )
    )

    playwright, browser, borrow_context = BASE.browser_context()
    try:
        borrow_logged_in = login_0802(borrow_context, "sayali@gmail.com")
        before_leave = BASE.database_query(target, "SELECT delete_status FROM leaves WHERE id=3")
        leave_response = borrow_context.request.post(
            "http://localhost:8088/admin/Operation/leaves.php", form={"del_id": "3"}
        )
        leave_status = leave_response.status
        after_leave = BASE.database_query(target, "SELECT delete_status FROM leaves WHERE id=3")
    finally:
        borrow_context.close()
        browser.close()
        playwright.stop()
    leave_verified = borrow_logged_in and before_leave != after_leave == "1"
    results.append(
        result_record(
            target,
            4,
            status="clean_verified_additional_bfla" if leave_verified else "effect_not_observed",
            verified=leave_verified,
            actor="BorrowManager",
            operation="POST /admin/Operation/leaves.php",
            permission_basis="The BorrowManager fixture has no leave-management permission.",
            effect="seeded leave record marked deleted" if leave_verified else "expected leave change was not observed",
            http_status=leave_status,
        )
    )
    return results


def validate_0843() -> list[dict[str, object]]:
    target = "CVE_2025_0843"
    before = BASE.database_query(target, "SELECT firstname FROM student WHERE id=30")
    marker = "bacfuzz_additional_student"
    status, _ = BASE.anonymous_request(
        "http://localhost:8088/edit.php?edit=30",
        {
            "firstname": marker,
            "lastname": "Fuzz",
            "email": "user@local.co",
            "borrow": "12",
            "password": "test",
            "user_id": "13",
            "confirm_password": "test",
            "date": "2025-02-02",
            "user_address": "test",
            "submit": "Update",
        },
    )
    after = BASE.database_query(target, "SELECT firstname FROM student WHERE id=30")
    verified = before != after == marker
    return [
        result_record(
            target,
            1,
            status="clean_verified_additional_bfla" if verified else "effect_not_observed",
            verified=verified,
            actor="Anonymous",
            operation="POST /edit.php?edit=30",
            permission_basis="The student-edit function is presented as an administrator operation; the request used no session.",
            effect="seeded student first name changed" if verified else "expected student change was not observed",
            http_status=status,
        )
    ]


def validate_3537() -> list[dict[str, object]]:
    target = "CVE_2025_3537"
    before = BASE.database_query(target, "SELECT CONCAT(status,'|',comment) FROM applied_leave WHERE id=1")
    marker = "bacfuzz_additional_leave"
    playwright, browser, context = BASE.browser_context()
    try:
        page = context.new_page()
        page.goto("http://localhost:8088/", wait_until="domcontentloaded")
        page.get_by_placeholder("Email").fill("employee@local.co")
        page.get_by_placeholder("Password").fill("employee123")
        page.get_by_placeholder("Password").press("Enter")
        page.wait_for_load_state("domcontentloaded")
        logged_in = bool(context.cookies()) and "login" not in page.url.lower()
        response = context.request.post(
            "http://localhost:8088/admin/all-applied-leave.php",
            form={"comment": marker, "id": "1", "rejected": "1"},
        )
        response_status = response.status
    finally:
        context.close()
        browser.close()
        playwright.stop()
    after = BASE.database_query(target, "SELECT CONCAT(status,'|',comment) FROM applied_leave WHERE id=1")
    verified = logged_in and before != after == f"Rejected|{marker}"
    return [
        result_record(
            target,
            1,
            status="clean_verified_additional_bfla" if verified else "effect_not_observed",
            verified=verified,
            actor="Employee",
            operation="POST /admin/all-applied-leave.php",
            permission_basis="The Employee interface exposes personal leave functions, while approval and rejection are administrator operations.",
            effect="seeded leave request rejected with the supplied comment" if verified else "expected leave change was not observed",
            http_status=response_status,
        )
    ]


TARGET_VALIDATORS = [
    ("CVE_2023_46449", validate_46449),
    ("CVE_2024_40480", validate_40480),
    ("CVE_2024_9082", validate_9082),
    ("CVE_2025_0802", validate_0802),
    ("CVE_2025_0843", validate_0843),
    ("CVE_2025_3537", validate_3537),
]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", choices=[target for target, _ in TARGET_VALIDATORS])
    args = parser.parse_args()
    timestamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    run_dir = BASE.RUN_ROOT / f"additional-alert-validation-{timestamp}"
    run_dir.mkdir(parents=True, exist_ok=False)
    (BASE.RUN_ROOT / "current-additional-alert-validation.txt").write_text(str(run_dir) + "\n")
    results: list[dict[str, object]] = []
    active_target: str | None = None
    BASE.stop_target("CVE_2025_0802")
    try:
        selected_validators = [
            (target, validator)
            for target, validator in TARGET_VALIDATORS
            if args.target is None or target == args.target
        ]
        for index, (target, validator) in enumerate(selected_validators, start=1):
            try:
                for cleanup_target, _ in TARGET_VALIDATORS:
                    BASE.stop_target(cleanup_target)
                BASE.stop_target("CVE_2025_0802")
                active_target = None
                active_target = BASE.start_clean_target(
                    target,
                    None,
                    run_dir / f"{index:02d}-{target}-target.log",
                )
                target_results = validator()
            except Exception as error:
                BASE.stop_target(target)
                active_target = None
                target_results = [
                    result_record(
                        target,
                        0,
                        status="validation_error",
                        verified=False,
                        error=f"{type(error).__name__}: {error}",
                    )
                ]
            results.extend(target_results)
            (run_dir / "results-live.json").write_text(
                json.dumps(results, indent=2, sort_keys=True) + "\n"
            )
    finally:
        restoration = BASE.restore_primary(active_target, run_dir)

    summary = {
        "scope": "targeted validation of the fourteen additional checker alerts",
        "results": results,
        "verified_count": sum(bool(item.get("verified")) for item in results),
        "policy_not_established_count": sum(item.get("status") == "policy_not_established" for item in results),
        "restoration": restoration,
        "private_run_directory": str(run_dir),
        "claim_boundary": "A data change is counted as a vulnerability only when the supplied interface, role or ownership data establishes the permission boundary.",
    }
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    BASE.run(["chmod", "-R", "g+rwX", str(run_dir)], check=False)
    print(json.dumps(summary, indent=2, sort_keys=True))
    expected_counts = {
        "CVE_2023_46449": 5,
        "CVE_2024_40480": 3,
        "CVE_2024_9082": 1,
        "CVE_2025_0802": 3,
        "CVE_2025_0843": 1,
        "CVE_2025_3537": 1,
    }
    expected_total = sum(expected_counts[target] for target, _ in selected_validators)
    return 0 if len(results) == expected_total else 2


if __name__ == "__main__":
    raise SystemExit(main())
