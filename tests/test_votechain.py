"""Automated tests for AZERO VoteChain – Vote for One."""

from __future__ import annotations

import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from crypto.votechain_crypto import verify_audit_chain
from db.mongo_store import VoteChainStore
from server import VoteChainHTTPServer


class TestVoteChainStore(unittest.TestCase):
    """Verify cryptographic separation, lifecycle rules, duplicate blocking, and audit integrity."""

    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp_dir.name) / "test_votechain.json"
        self.store = VoteChainStore(data_file=self.db_path)

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def test_seed_state_passes_full_integrity_audit(self) -> None:
        explorer = self.store.get_explorer_data()
        summary = explorer["audit_summary"]
        self.assertTrue(summary["overall_passed"])
        self.assertEqual(summary["total_commitments"], 26)
        self.assertEqual(summary["total_tallied"], 26)
        for check in summary["checks"]:
            self.assertTrue(check["passed"], f"Check failed: {check['id']}")

    def test_full_voter_journey_and_identity_separation(self) -> None:
        code, verify_res = self.store.verify_voter_eligibility(
            {
                "voter_id": "IND-2026-8841",
                "full_name": "Aarav Sharma",
                "dob": "1994-05-14",
                "ocr_verified": True,
                "liveness_verified": True,
                "gps_verified": True,
            }
        )
        self.assertEqual(code, 200)
        self.assertTrue(verify_res["verified"])

        code, cred_res = self.store.issue_anonymous_credential({"voter_id": "IND-2026-8841"})
        self.assertEqual(code, 201)
        nullifier = cred_res["nullifier_hash"]
        self.assertTrue(nullifier)

        # Ensure voter registry has no credential token or nullifier stored
        voters = self.store.list_voters()
        aarav = next(v for v in voters if v["voter_id"] == "IND-2026-8841")
        self.assertTrue(aarav["credential_issued"])
        self.assertNotIn("nullifier_hash", aarav)
        self.assertNotIn("credential_token", aarav)

        # Cast masked ballot
        code, ballot_res = self.store.cast_masked_ballot(
            {"nullifier_hash": nullifier, "choice_id": "cand_edu_commons"}
        )
        self.assertEqual(code, 201)
        receipt = ballot_res["receipt"]
        self.assertIn("commitment_hash", receipt)

        # Verify receipt in explorer
        verify_receipt = self.store.verify_receipt(receipt["commitment_hash"])
        self.assertTrue(verify_receipt["found"])
        self.assertTrue(verify_receipt["verified"])

        # Duplicate ballot with same nullifier must fail with 409 and log attempt
        dup_code, dup_res = self.store.cast_masked_ballot(
            {"nullifier_hash": nullifier, "choice_id": "cand_civic_open"}
        )
        self.assertEqual(dup_code, 409)
        self.assertTrue(dup_res["duplicate_rejected"])

        # Duplicate credential claim for same voter must fail with 409
        reclaim_code, reclaim_res = self.store.issue_anonymous_credential(
            {"voter_id": "IND-2026-8841"}
        )
        self.assertEqual(reclaim_code, 409)
        self.assertTrue(reclaim_res["duplicate_rejected"])

        # Audit remains completely valid after rejections
        explorer = self.store.get_explorer_data()
        self.assertTrue(explorer["audit_summary"]["overall_passed"])
        self.assertEqual(explorer["audit_summary"]["total_commitments"], 27)

    def test_election_lifecycle_states_gate_voting(self) -> None:
        self.store.verify_voter_eligibility(
            {
                "voter_id": "IND-2026-4419",
                "full_name": "Ananya Chatterjee",
                "dob": "1991-11-22",
                "ocr_verified": True,
                "liveness_verified": True,
                "gps_verified": True,
            }
        )
        code, cred_res = self.store.issue_anonymous_credential({"voter_id": "IND-2026-4419"})
        self.assertEqual(code, 201)

        state_code, _ = self.store.set_election_state("paused")
        self.assertEqual(state_code, 200)

        paused_code, _ = self.store.cast_masked_ballot(
            {"nullifier_hash": cred_res["nullifier_hash"], "choice_id": "cand_nota"}
        )
        self.assertEqual(paused_code, 409)

        self.store.set_election_state("concluded")
        concluded_code, _ = self.store.cast_masked_ballot(
            {"nullifier_hash": cred_res["nullifier_hash"], "choice_id": "cand_nota"}
        )
        self.assertEqual(concluded_code, 409)

        self.store.set_election_state("active")
        ok_code, _ = self.store.cast_masked_ballot(
            {"nullifier_hash": cred_res["nullifier_hash"], "choice_id": "cand_nota"}
        )
        self.assertEqual(ok_code, 201)

    def test_tamper_detection_and_chain_verification(self) -> None:
        tamper_result = self.store.simulate_tamper_detection()
        self.assertTrue(tamper_result["simulated"])
        self.assertTrue(tamper_result["tamper_detected"])

        # Persisted store must remain uncorrupted
        explorer = self.store.get_explorer_data()
        self.assertTrue(explorer["audit_summary"]["overall_passed"])

        # Direct chain tamper test
        chain = list(reversed(explorer["audit_chain"]))
        chain[1]["payload"]["identity_linked"] = True
        chain_check = verify_audit_chain(chain)
        self.assertFalse(chain_check["valid"])
        self.assertEqual(chain_check["broken_at_index"], 1)

    def test_seat_results_margins_tie_break_and_concluded_status(self) -> None:
        initial = self.store.get_seat_results()
        self.assertEqual(initial["total_seats"], 5)
        self.assertEqual(initial["total_votes_cast"], 26)

        hyd = next(s for s in initial["seats"] if s["seat_code"] == "TS-HYD-02")
        self.assertEqual(hyd["seat_status"], "tied")
        self.assertEqual(hyd["lead_margin"], 0)

        # Cast Karthik Reddy's vote in TS-HYD-02 to break the 2 vs 2 tie live
        self.store.verify_voter_eligibility(
            {
                "voter_id": "IND-2026-7732",
                "full_name": "Karthik Reddy",
                "dob": "1989-08-03",
                "ocr_verified": True,
                "liveness_verified": True,
                "gps_verified": True,
            }
        )
        _, cred = self.store.issue_anonymous_credential({"voter_id": "IND-2026-7732"})
        self.store.cast_masked_ballot(
            {"nullifier_hash": cred["nullifier_hash"], "choice_id": "cand_edu_commons"}
        )

        after = self.store.get_seat_results()
        self.assertEqual(after["total_votes_cast"], 27)
        hyd_after = next(s for s in after["seats"] if s["seat_code"] == "TS-HYD-02")
        self.assertEqual(hyd_after["seat_status"], "winning")
        self.assertEqual(hyd_after["lead_margin"], 1)

        pranav = next(c for c in hyd_after["candidates"] if c["id"] == "cand_edu_commons")
        srinivas = next(c for c in hyd_after["candidates"] if c["id"] == "cand_civic_open")
        self.assertEqual(pranav["status"], "winning")
        self.assertEqual(pranav["margin"], 1)
        self.assertEqual(pranav["trend"], "exceeding")
        self.assertEqual(srinivas["status"], "losing")
        self.assertEqual(srinivas["margin"], -1)
        self.assertEqual(srinivas["trend"], "decreasing")

        # Concluding election transitions winning/losing to won/lost
        self.store.set_election_state("concluded")
        final_res = self.store.get_seat_results()
        hyd_final = next(s for s in final_res["seats"] if s["seat_code"] == "TS-HYD-02")
        self.assertEqual(hyd_final["seat_status"], "won")
        pranav_f = next(c for c in hyd_final["candidates"] if c["id"] == "cand_edu_commons")
        srinivas_f = next(c for c in hyd_final["candidates"] if c["id"] == "cand_civic_open")
        self.assertEqual(pranav_f["status"], "won")
        self.assertEqual(srinivas_f["status"], "lost")


class TestVoteChainHTTPAPI(unittest.TestCase):
    """Verify HTTP server endpoints end-to-end."""

    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        store = VoteChainStore(data_file=Path(self.tmp_dir.name) / "api_db.json")
        self.server = VoteChainHTTPServer(("127.0.0.1", 0), store)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.tmp_dir.cleanup()

    def _request(
        self,
        path: str,
        method: str = "GET",
        payload: dict | None = None,
        token: str | None = None,
    ):
        url = f"http://127.0.0.1:{self.port}{path}"
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        headers = {"Content-Type": "application/json"} if data is not None else {}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            return err.code, json.loads(err.read().decode("utf-8"))

    def test_admin_mobile_otp_gate_and_protected_endpoints(self) -> None:
        # Unauthenticated admin requests must be rejected with 401
        for path, method, body in (
            ("/api/admin/duplicates", "GET", None),
            ("/api/admin/state", "POST", {"state": "paused"}),
            ("/api/admin/reset", "POST", {}),
            (
                "/api/voters/register",
                "POST",
                {
                    "voter_id": "IND-2026-9901",
                    "full_name": "Vikram Sen",
                    "dob": "1992-03-11",
                },
            ),
        ):
            code, err = self._request(path, method=method, payload=body)
            self.assertEqual(code, 401, f"Expected 401 for {path}")
            self.assertTrue(err.get("auth_required"))

        # Unregistered mobile must be blocked without issuing an OTP
        unreg_code, unreg_res = self._request(
            "/api/admin/auth/request-otp",
            method="POST",
            payload={"mobile_number": "+919999900000"},
        )
        self.assertEqual(unreg_code, 404)
        self.assertFalse(unreg_res["registered"])

        # Registered mobile (testing 10-digit normalization) receives OTP
        otp_req_code, otp_req = self._request(
            "/api/admin/auth/request-otp",
            method="POST",
            payload={"mobile_number": "9876543210"},
        )
        self.assertEqual(otp_req_code, 200)
        self.assertTrue(otp_req["registered"])
        self.assertTrue(otp_req["otp_sent"])
        challenge_id = otp_req["challenge_id"]
        otp_code = otp_req["demo_otp_preview"]
        self.assertEqual(len(otp_code), 6)

        # Wrong OTP must fail with 401
        bad_otp = "000000" if otp_code != "000000" else "111111"
        bad_code, bad_res = self._request(
            "/api/admin/auth/verify-otp",
            method="POST",
            payload={
                "mobile_number": "+919876543210",
                "challenge_id": challenge_id,
                "otp_code": bad_otp,
            },
        )
        self.assertEqual(bad_code, 401)
        self.assertEqual(bad_res["attempts_remaining"], 4)

        # Valid OTP authenticates and grants admin session token
        ok_code, auth_res = self._request(
            "/api/admin/auth/verify-otp",
            method="POST",
            payload={
                "mobile_number": "+919876543210",
                "challenge_id": challenge_id,
                "otp_code": otp_code,
            },
        )
        self.assertEqual(ok_code, 200)
        self.assertTrue(auth_res["authenticated"])
        token = auth_res["session_token"]

        # Protected endpoints succeed with Bearer token
        reg_code, reg = self._request(
            "/api/voters/register",
            method="POST",
            payload={
                "voter_id": "IND-2026-9901",
                "full_name": "Vikram Sen",
                "dob": "1992-03-11",
                "constituency": "Kolkata North",
                "constituency_code": "WB-KOL-01",
            },
            token=token,
        )
        self.assertEqual(reg_code, 201)
        self.assertEqual(reg["voter"]["voter_id"], "IND-2026-9901")

        dup_code, dup_res = self._request("/api/admin/duplicates", token=token)
        self.assertEqual(dup_code, 200)
        self.assertIsInstance(dup_res["duplicates"], list)

        # Cross-sector check: Admin token cannot access Auditor Explorer endpoints
        cross_code, _ = self._request("/api/explorer", token=token)
        self.assertEqual(cross_code, 401)

        # Logout revokes session token
        out_code, out_res = self._request(
            "/api/admin/auth/logout", method="POST", payload={}, token=token
        )
        self.assertEqual(out_code, 200)
        self.assertTrue(out_res["revoked"])

        after_out_code, _ = self._request("/api/admin/duplicates", token=token)
        self.assertEqual(after_out_code, 401)

    def _login_sector_via_otp(self, sector: str, mobile: str) -> str:
        req_code, req = self._request(
            f"/api/{sector}/auth/request-otp",
            method="POST",
            payload={"mobile_number": mobile},
        )
        self.assertEqual(req_code, 200)
        ver_code, ver = self._request(
            f"/api/{sector}/auth/verify-otp",
            method="POST",
            payload={
                "mobile_number": mobile,
                "challenge_id": req["challenge_id"],
                "otp_code": req["demo_otp_preview"],
            },
        )
        self.assertEqual(ver_code, 200)
        return ver["session_token"]

    def test_auditor_mobile_otp_gate_and_explorer_endpoints(self) -> None:
        # Unauthenticated explorer endpoints must return 401
        for path, method, body in (
            ("/api/explorer", "GET", None),
            ("/api/explorer/verify?commitment=abc", "GET", None),
            ("/api/explorer/audit", "POST", {}),
            ("/api/explorer/simulate-tamper", "POST", {}),
        ):
            code, err = self._request(path, method=method, payload=body)
            self.assertEqual(code, 401, f"Expected 401 for {path}")
            self.assertTrue(err.get("auth_required"))
            self.assertEqual(err.get("sector"), "auditor")

        # Unregistered mobile must fail with 404 and not issue OTP
        unreg_code, unreg_res = self._request(
            "/api/auditor/auth/request-otp",
            method="POST",
            payload={"mobile_number": "+919999900000"},
        )
        self.assertEqual(unreg_code, 404)
        self.assertFalse(unreg_res["registered"])

        # Admin mobile must NOT authenticate in Auditor sector
        admin_mob_code, _ = self._request(
            "/api/auditor/auth/request-otp",
            method="POST",
            payload={"mobile_number": "+919876543210"},
        )
        self.assertEqual(admin_mob_code, 404)

        # Registered auditor mobile (+919820112233) succeeds via OTP
        auditor_token = self._login_sector_via_otp("auditor", "9820112233")

        # Auditor token cannot access Admin endpoints
        cross_admin_code, _ = self._request("/api/admin/duplicates", token=auditor_token)
        self.assertEqual(cross_admin_code, 401)

        # Explorer endpoints succeed with Auditor token
        exp_code, exp_res = self._request("/api/explorer", token=auditor_token)
        self.assertEqual(exp_code, 200)
        self.assertTrue(exp_res["audit_summary"]["overall_passed"])

        tamper_code, tamper_res = self._request(
            "/api/explorer/simulate-tamper", method="POST", payload={}, token=auditor_token
        )
        self.assertEqual(tamper_code, 200)
        self.assertTrue(tamper_res["tamper_detected"])

        # Logout revokes auditor session
        out_code, out_res = self._request(
            "/api/auditor/auth/logout", method="POST", payload={}, token=auditor_token
        )
        self.assertEqual(out_code, 200)
        self.assertTrue(out_res["revoked"])
        after_code, _ = self._request("/api/explorer", token=auditor_token)
        self.assertEqual(after_code, 401)

    def test_overview_and_contract_endpoints(self) -> None:
        status, overview = self._request("/api/overview")
        self.assertEqual(status, 200)
        self.assertEqual(overview["election"]["state"], "active")
        self.assertTrue(overview["metrics"]["audit_passed"])

        status, contract = self._request("/api/architecture/contract")
        self.assertEqual(status, 200)
        self.assertIn("#[ink::contract]", contract["source"])

        status, directory = self._request("/api/admin/auth/directory")
        self.assertEqual(status, 200)
        self.assertGreaterEqual(len(directory["admins"]), 3)

        status, aud_dir = self._request("/api/auditor/auth/directory")
        self.assertEqual(status, 200)
        self.assertGreaterEqual(len(aud_dir["auditors"]), 3)

        status, seats_res = self._request("/api/results/seats")
        self.assertEqual(status, 200)
        self.assertEqual(seats_res["total_seats"], 5)
        self.assertEqual(seats_res["total_votes_cast"], 26)
        blr = next(s for s in seats_res["seats"] if s["seat_code"] == "KA-BLR-01")
        self.assertEqual(blr["seat_status"], "winning")
        self.assertEqual(blr["lead_margin"], 1)

        # GPS Telemetry endpoint is gated to Election Admin sector
        unauth_gps_code, unauth_gps_res = self._request("/api/telemetry/gps")
        self.assertEqual(unauth_gps_code, 401)
        self.assertTrue(unauth_gps_res.get("auth_required"))
        self.assertEqual(unauth_gps_res.get("sector"), "admin")

        admin_token = self._login_sector_via_otp("admin", "+919876543210")
        status, gps_tel = self._request("/api/telemetry/gps", token=admin_token)
        self.assertEqual(status, 200)
        self.assertEqual(gps_tel["total_votes_cast"], 26)
        self.assertEqual(gps_tel["total_fraud_attempts"], 4)
        self.assertEqual(gps_tel["most_fraud_area"]["seat_code"], "KA-BLR-01")
        self.assertEqual(len(gps_tel["areas"]), 5)

        # Out-of-zone GPS coordinate triggers 403 fraud log & updates admin GPS telemetry
        spoof_code, spoof_res = self._request(
            "/api/voter/verify",
            method="POST",
            payload={
                "voter_id": "IND-2026-4419",
                "full_name": "Ananya Chatterjee",
                "dob": "1991-11-22",
                "ocr_verified": True,
                "liveness_verified": True,
                "gps_verified": True,
                "geo_coords": {"lat": 34.0837, "lng": 74.7973},
            },
        )
        self.assertEqual(spoof_code, 403)
        self.assertTrue(spoof_res.get("fraud_flagged"))

        _, gps_after = self._request("/api/telemetry/gps", token=admin_token)
        self.assertEqual(gps_after["total_fraud_attempts"], 5)
        kol = next(a for a in gps_after["areas"] if a["seat_code"] == "WB-KOL-04")
        self.assertEqual(kol["duplicate_fraud_attempts"], 2)

    def test_static_assets_and_full_http_voting_flow(self) -> None:
        for asset_path, expected_mime in (
            ("/", "text/html"),
            ("/css/styles.css", "text/css"),
            ("/js/custom-config.js", "application/javascript"),
            ("/js/i18n.js", "application/javascript"),
            ("/js/customizer.js", "application/javascript"),
            ("/js/helpdesk.js", "application/javascript"),
            ("/js/app.js", "application/javascript"),
        ):
            with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{asset_path}", timeout=5) as r:
                self.assertEqual(r.status, 200)
                self.assertIn(expected_mime, r.headers.get("Content-Type", ""))

        # Complete HTTP verify -> credential -> ballot -> receipt verification -> duplicate test
        s1, v_res = self._request(
            "/api/voter/verify",
            method="POST",
            payload={
                "voter_id": "IND-2026-7732",
                "full_name": "Karthik Reddy",
                "dob": "1989-08-03",
                "ocr_verified": True,
                "liveness_verified": True,
                "gps_verified": True,
            },
        )
        self.assertEqual(s1, 200)
        self.assertTrue(v_res["verified"])

        s2, c_res = self._request(
            "/api/voter/credential",
            method="POST",
            payload={"voter_id": "IND-2026-7732"},
        )
        self.assertEqual(s2, 201)

        s3, b_res = self._request(
            "/api/voter/ballot",
            method="POST",
            payload={"nullifier_hash": c_res["nullifier_hash"], "choice_id": "cand_civic_open"},
        )
        self.assertEqual(s3, 201)
        commitment = b_res["receipt"]["commitment_hash"]

        s4, dup_res = self._request(
            "/api/voter/ballot",
            method="POST",
            payload={"nullifier_hash": c_res["nullifier_hash"], "choice_id": "cand_nota"},
        )
        self.assertEqual(s4, 409)
        self.assertTrue(dup_res["duplicate_rejected"])

        auditor_token = self._login_sector_via_otp("auditor", "+919820112233")
        s5, chk = self._request(
            f"/api/explorer/verify?commitment={commitment}", token=auditor_token
        )
        self.assertEqual(s5, 200)
        self.assertTrue(chk["verified"])

    def test_helpdesk_diagnose_all_voting_scenarios(self) -> None:
        # 1. Typo in Voter ID format triggers normalization hint
        c1, r1 = self._request(
            "/api/helpdesk/diagnose",
            method="POST",
            payload={"step": 1, "voter_id": "ind20268841"},
        )
        self.assertEqual(c1, 200)
        self.assertEqual(r1["issue_code"], "VOTER_ID_FORMAT")
        self.assertEqual(r1["diagnostics"]["formatted_voter_id_hint"], "IND-2026-8841")

        # 2. Unregistered Voter ID
        c2, r2 = self._request(
            "/api/helpdesk/diagnose",
            method="POST",
            payload={"step": 1, "voter_id": "IND-9999-0000"},
        )
        self.assertEqual(c2, 200)
        self.assertEqual(r2["issue_code"], "VOTER_NOT_FOUND")

        # 3. Document Name / DOB mismatch
        c3, r3 = self._request(
            "/api/helpdesk/diagnose",
            method="POST",
            payload={
                "step": 1,
                "voter_id": "IND-2026-8841",
                "full_name": "Wrong Name",
                "dob": "1994-05-14",
            },
        )
        self.assertEqual(c3, 200)
        self.assertEqual(r3["issue_code"], "DOCUMENT_MISMATCH")

        # 4. Out-of-zone GPS geofence mismatch
        c4, r4 = self._request(
            "/api/helpdesk/diagnose",
            method="POST",
            payload={
                "step": 1,
                "voter_id": "IND-2026-8841",
                "full_name": "Aarav Sharma",
                "dob": "1994-05-14",
                "ocr_verified": True,
                "liveness_verified": True,
                "gps_verified": True,
                "geo_coords": {"lat": 34.0837, "lng": 74.7973},
            },
        )
        self.assertEqual(c4, 200)
        self.assertEqual(r4["issue_code"], "GPS_GEOFENCE_MISMATCH")
        self.assertFalse(r4["diagnostics"]["gps_in_zone"])

        # 5. Missing Step 1 simulated checks
        c5, r5 = self._request(
            "/api/helpdesk/diagnose",
            method="POST",
            payload={
                "step": 1,
                "voter_id": "IND-2026-8841",
                "full_name": "Aarav Sharma",
                "dob": "1994-05-14",
                "ocr_verified": True,
                "liveness_verified": False,
                "gps_verified": False,
            },
        )
        self.assertEqual(c5, 200)
        self.assertEqual(r5["issue_code"], "INCOMPLETE_CHECKS")

        # 6. Camera liveness blocked query
        c6, r6 = self._request(
            "/api/helpdesk/diagnose",
            method="POST",
            payload={"step": 1, "query": "Camera permission blocked on my laptop"},
        )
        self.assertEqual(c6, 200)
        self.assertEqual(r6["issue_code"], "CAMERA_LIVENESS_BLOCKED")

        # 7. Already issued credential blocking duplicate claim
        c7, r7 = self._request(
            "/api/helpdesk/diagnose",
            method="POST",
            payload={
                "step": 2,
                "voter_id": "IND-2026-5520",
                "full_name": "Siddharth Rao",
                "dob": "1987-09-10",
                "ocr_verified": True,
                "liveness_verified": True,
                "gps_verified": True,
                "has_credential": False,
            },
        )
        self.assertEqual(c7, 200)
        self.assertEqual(r7["issue_code"], "CREDENTIAL_ALREADY_ISSUED")

        # 8. Healthy green state when all checks pass
        c8, r8 = self._request(
            "/api/helpdesk/diagnose",
            method="POST",
            payload={
                "step": 1,
                "voter_id": "IND-2026-8841",
                "full_name": "Aarav Sharma",
                "dob": "1994-05-14",
                "ocr_verified": True,
                "liveness_verified": True,
                "gps_verified": True,
            },
        )
        self.assertEqual(c8, 200)
        self.assertEqual(r8["issue_code"], "SYSTEM_HEALTHY")

        # 9. Double-vote nullifier rejection with active receipt still reports DOUBLE_VOTE_OR_NULLIFIER_SPENT
        c8b, r8b = self._request(
            "/api/helpdesk/diagnose",
            method="POST",
            payload={
                "step": 4,
                "voter_id": "IND-2026-8841",
                "has_credential": True,
                "has_receipt": True,
                "query": "double vote nullifier ballot rejected",
                "last_error": "DEFENSE VERIFIED — Duplicate Attempt Blocked (HTTP 409): Duplicate ballot rejected: anonymous credential nullifier has already been spent.",
            },
        )
        self.assertEqual(c8b, 200)
        self.assertEqual(r8b["issue_code"], "DOUBLE_VOTE_OR_NULLIFIER_SPENT")

        # 10. Admin pauses election -> Help Desk reports ELECTION_PAUSED
        admin_token = self._login_sector_via_otp("admin", "+919876543210")
        self._request(
            "/api/admin/state",
            method="POST",
            payload={"state": "paused"},
            token=admin_token,
        )
        c9, r9 = self._request(
            "/api/helpdesk/diagnose",
            method="POST",
            payload={"step": 2, "voter_id": "IND-2026-8841"},
        )
        self.assertEqual(c9, 200)
        self.assertEqual(r9["issue_code"], "ELECTION_PAUSED")

    def test_helpdesk_multilingual_translations_and_intent_matching(self) -> None:
        from db.helpdesk_i18n import HELPDESK_MESSAGES, SUPPORTED_HELPDESK_LANGS, localize_helpdesk_report

        # Every issue code across all 6 languages must format cleanly without template errors
        sample_params = {
            "voter_id": "IND-2026-8841",
            "hint": "IND-2026-8841",
            "distance": 120.5,
            "radius": 25.0,
            "zone": "Bengaluru Central (KA-BLR-01)",
            "missing_keys": ["ocr", "liveness", "gps"],
            "mismatch_keys": ["full_name", "dob"],
        }
        sample_actions = [{"id": "fix_voter_id_format", "kind": "primary"}]
        for lang in SUPPORTED_HELPDESK_LANGS:
            self.assertEqual(set(HELPDESK_MESSAGES[lang].keys()), set(HELPDESK_MESSAGES["en"].keys()))
            for code in HELPDESK_MESSAGES["en"]:
                rep = localize_helpdesk_report(lang, code, "warning", sample_actions, sample_params, {})
                self.assertEqual(rep["lang"], lang)
                self.assertTrue(rep["title"])
                self.assertTrue(rep["diagnosis"])
                self.assertGreaterEqual(len(rep["resolution_steps"]), 1)

        # Native-language HTTP diagnose queries resolve intents and return localized replies
        cases = (
            ("hi", "मेरा कैमरा अनुमति बंद है", "CAMERA_LIVENESS_BLOCKED"),
            ("bn", "রসিদ যাচাই করতে চাই", "RECEIPT_VERIFICATION"),
            ("te", "డబుల్ ఓటు బ్యాలెట్ తిరస్కరణ", "DOUBLE_VOTE_OR_NULLIFIER_SPENT"),
            ("ta", "ஜிபிஎஸ் தூரம் எல்லைக்கு வெளியே", "GPS_GEOFENCE_MISMATCH"),
            ("mr", "नाव किंवा जन्मतारीख जुळत नाही", "DOCUMENT_MISMATCH"),
        )
        for lang, query_text, expected_code in cases:
            code, res = self._request(
                "/api/helpdesk/diagnose",
                method="POST",
                payload={"lang": lang, "step": 1, "query": query_text},
            )
            self.assertEqual(code, 200)
            self.assertEqual(res["lang"], lang)
            self.assertEqual(res["issue_code"], expected_code)

    def test_vercel_serverless_store_fallback_and_handler(self) -> None:
        from http.server import BaseHTTPRequestHandler
        from api.index import handler as vercel_handler, resolve_vercel_request_path

        self.assertTrue(issubclass(vercel_handler, BaseHTTPRequestHandler))
        self.assertEqual(resolve_vercel_request_path("/api/index.py?__vpath=/"), "/")
        self.assertEqual(
            resolve_vercel_request_path("/api/index.py?__vpath=/api/overview"),
            "/api/overview",
        )
        self.assertEqual(
            resolve_vercel_request_path("/api/index.py?__vpath=/api/explorer/verify&commitment=abc123"),
            "/api/explorer/verify?commitment=abc123",
        )
        self.assertEqual(
            resolve_vercel_request_path("/api/index.py", {"x-vercel-original-url": "/js/app.js"}),
            "/js/app.js",
        )
        self.assertEqual(resolve_vercel_request_path("/api/overview"), "/api/overview")

        old_vercel = os.environ.get("VERCEL")
        os.environ["VERCEL"] = "1"
        try:
            serverless_store = VoteChainStore()
            self.assertEqual(serverless_store.data_file.name, "votechain_mongodb.json")
            self.assertTrue(serverless_store.data_file.exists())
            ov = serverless_store.get_overview()
            self.assertEqual(ov["election"]["state"], "active")
        finally:
            if old_vercel is None:
                os.environ.pop("VERCEL", None)
            else:
                os.environ["VERCEL"] = old_vercel

    def test_liveness_requires_two_eye_blinks_before_approval(self) -> None:
        base_payload = {
            "voter_id": "IND-2026-7732",
            "full_name": "Karthik Reddy",
            "dob": "1989-08-03",
            "ocr_verified": True,
            "liveness_verified": True,
            "gps_verified": True,
        }

        status_zero, data_zero = self._request(
            "/api/voter/verify",
            method="POST",
            payload={**base_payload, "liveness_verified": False, "liveness_blink_count": 0},
        )
        self.assertEqual(status_zero, 400)
        self.assertFalse(data_zero["verified"])
        self.assertIn("2 eye blinks", data_zero["error"])

        status_one, data_one = self._request(
            "/api/voter/verify",
            method="POST",
            payload={**base_payload, "liveness_blink_count": 1},
        )
        self.assertEqual(status_one, 400)
        self.assertFalse(data_one["verified"])
        self.assertEqual(data_one["checks"]["liveness_blink_count"], 1)
        self.assertIn("2 times", data_one["error"])

        status_two, data_two = self._request(
            "/api/voter/verify",
            method="POST",
            payload={**base_payload, "liveness_blink_count": 2},
        )
        self.assertEqual(status_two, 200)
        self.assertTrue(data_two["verified"])
        self.assertEqual(data_two["checks"]["liveness_blink_count"], 2)

    def test_stateless_otp_challenge_and_session_across_cold_instances(self) -> None:
        with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2, tempfile.TemporaryDirectory() as d3:
            store_a = VoteChainStore(data_file=Path(d1) / "a.json")
            store_b = VoteChainStore(data_file=Path(d2) / "b.json")
            store_c = VoteChainStore(data_file=Path(d3) / "c.json")

            req_code, req_data = store_a.request_sector_otp("admin", "+919876543210")
            self.assertEqual(req_code, 200)
            challenge_id = req_data["challenge_id"]
            otp_code = req_data["demo_otp_preview"]

            # Cold instance B has never seen request_sector_otp, yet verifies cleanly
            ver_code, ver_data = store_b.verify_sector_otp(
                "admin", "+919876543210", challenge_id, otp_code
            )
            self.assertEqual(ver_code, 200)
            self.assertTrue(ver_data["authenticated"])
            session_token = ver_data["session_token"]

            # Cold instance C has never seen verify_sector_otp, yet validates session cleanly
            officer = store_c.validate_sector_session("admin", session_token)
            self.assertIsNotNone(officer)
            self.assertEqual(officer["full_name"], ver_data["officer"]["full_name"])

            # Wrong OTP on cold instance still rejects with 401
            bad_code, _ = store_c.verify_sector_otp("admin", "+919876543210", challenge_id, "000000")
            self.assertEqual(bad_code, 401)

    def test_helpdesk_voting_only_guardrail_and_dotenv_gemini_loader(self) -> None:
        from unittest.mock import patch
        from db.gemini_helpdesk import get_configured_gemini_key, load_dotenv_file

        # 1. Off-topic / unrelated inputs are rejected in all modes
        _, off_en = self._request(
            "/api/helpdesk/diagnose",
            method="POST",
            payload={"lang": "en", "query": "give me a chocolate cake recipe", "step": 1},
        )
        self.assertEqual(off_en["issue_code"], "OUT_OF_SCOPE_VOTING_ONLY")
        self.assertEqual(off_en["severity"], "warning")
        self.assertEqual(off_en["auto_actions"], [])

        _, off_hi = self._request(
            "/api/helpdesk/diagnose",
            method="POST",
            payload={"lang": "hi", "query": "tell me tomorrow weather in mumbai", "step": 1},
        )
        self.assertEqual(off_hi["issue_code"], "OUT_OF_SCOPE_VOTING_ONLY")
        self.assertEqual(off_hi["lang"], "hi")

        # 2. .env loader ignores placeholder and reads real key cleanly
        with tempfile.TemporaryDirectory() as tmpdir:
            env_file = Path(tmpdir) / ".env"
            env_file.write_text('GEMINI_API_KEY="your_gemini_api_key_here"\n', encoding="utf-8")
            old_val = os.environ.pop("GEMINI_API_KEY", None)
            try:
                load_dotenv_file(env_file)
                self.assertEqual(get_configured_gemini_key(), "")
                os.environ.pop("GEMINI_API_KEY", None)
                env_file.write_text('GEMINI_API_KEY="AIzaTestKey12345"\n', encoding="utf-8")
                load_dotenv_file(env_file)
                self.assertEqual(os.environ.get("GEMINI_API_KEY"), "AIzaTestKey12345")
            finally:
                os.environ.pop("GEMINI_API_KEY", None)
                if old_val is not None:
                    os.environ["GEMINI_API_KEY"] = old_val

        # 3. Mocked Gemini response integration
        mocked_reply = {
            "in_scope": True,
            "severity": "info",
            "title": "2-Blink Camera Liveness Guide",
            "diagnosis": "Blink naturally twice inside the oval guide to capture your selfie.",
            "resolution_steps": ["Click Use Camera", "Blink 2 times cleanly"],
            "recommended_action_ids": ["use_sandbox_liveness"],
            "model": "gemini-2.5-flash",
        }
        with patch("db.mongo_store.query_gemini_voting_assistant", return_value=mocked_reply):
            status_g, data_g = self._request(
                "/api/helpdesk/diagnose",
                method="POST",
                payload={"lang": "en", "query": "how does 2 blink liveness work", "step": 1},
            )
            self.assertEqual(status_g, 200)
            self.assertEqual(data_g["issue_code"], "GEMINI_VOTING_ASSISTANT")
            self.assertEqual(data_g["ai_provider"], "gemini")
            self.assertEqual(data_g["auto_actions"][0]["id"], "use_sandbox_liveness")


if __name__ == "__main__":
    unittest.main()
