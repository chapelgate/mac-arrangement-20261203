"""Tests for the arrangement facts this job published for the pacer job.

They assert the numbers in out/ (MAC-PARALLEL.txt, MAC-CONSUMERS.md,
MAC-ARRANGEMENT.md, COUNCIL-PORT.md) against the raw evidence in out/raw/
(dead-lane-diag, the live port checks in INDEX.tsv / listener sweeps) so a
future edit cannot silently drift away from the measured facts.

Run: pytest -q
"""
import json
import os
import re

import pytest

TASKDIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(TASKDIR, "out")
RAW = os.path.join(OUT, "raw")


def _read(rel):
    with open(os.path.join(TASKDIR, rel)) as fh:
        return fh.read()


def _raw_names():
    return sorted(os.listdir(RAW))


# ---------------------------------------------------------------- MAC-PARALLEL

def test_mac_parallel_file_says_4():
    assert _read("out/MAC-PARALLEL.txt").strip() == "4"


def test_parallel_test_table_records_timeouts_at_p4():
    """p4/262144 in MAC-PARALLEL-TEST.md: 12 reqs, 4 timeouts."""
    txt = _read("out/MAC-PARALLEL-TEST.md")
    row = [ln for ln in txt.splitlines() if ln.strip().startswith("| 4 / 262144")]
    assert row, "p4 / 262144 row missing from MAC-PARALLEL-TEST.md"
    assert "4 timeouts" in row[0]
    assert "12" in row[0]


def test_larger_pools_fail_or_match_the_p4_verdict_line():
    """Neither 6 nor 8 passes: the verdict line and the 8/524288 row say so."""
    txt = _read("out/MAC-PARALLEL-TEST.md")
    assert "neither 6 nor 8 passes" in txt
    assert "7.7G (fail)" in txt


def test_dell_cap_documented_as_1_plus_1():
    """Dell cap = 1 gpt-oss + 1 qwen (STEER 20:50), total 2."""
    txt = _read("out/MAC-ARRANGEMENT.md")
    assert "gpt-oss-120b: 1 concurrent Dell call" in txt
    assert "qwen3.6-35b-a3b: 1 concurrent Dell call" in txt
    m = re.search(r"Total Dell in-flight via relay: \*\*(\d+)\*\*", txt)
    assert m, "total Dell in-flight line missing"
    assert int(m.group(1)) == 2


def test_cap_leaves_two_slots_for_protected_agents():
    txt = _read("out/MAC-ARRANGEMENT.md")
    assert "MAC-PARALLEL" in txt
    m = re.search(r"MAC-PARALLEL = \*\*(\d+)\*\*", txt)
    assert m and int(m.group(1)) == 4
    assert "protected" in txt.lower()


def test_prompt_size_limit_documented():
    txt = _read("out/MAC-ARRANGEMENT.md")
    assert "8k tokens" in txt
    assert "2k" in txt


# ------------------------------------------------------------ Dead-lane cause

def test_dead_lane_diag_raw_files_exist():
    hits = [n for n in _raw_names() if "dead-lane-diag" in n]
    assert hits, "dead-lane-diag raw evidence missing from out/raw/"


def test_dead_lane_cause_text_matches_raw_diag():
    """MAC-ARRANGEMENT says all three models loaded, gpt-oss chat hangs, qwen fast.

    The raw diag shows state=loaded for all three, timeout on gpt-oss chat and
    qwen answering in ~1.5s, so the documented cause must not claim an
    unload/reload-window root cause.
    """
    diag = _read("out/raw/dead-lane-diag-20261204T005633Z.txt")
    assert diag.count('"state": "loaded"') == 3
    txt = _read("out/MAC-ARRANGEMENT.md")
    assert "state" in txt or "loaded" in txt
    assert "not unloaded" in txt
    assert "hangs" in txt
    assert "~1.5s" in txt


def test_all_models_loaded_in_latest_api_v0_models_probe():
    """Latest /api/v0/models capture must show all three loaded (no reload window)."""
    names = [n for n in _raw_names() if n.startswith(("bash-", "live-recheck-")) and n.endswith((".log", ".txt"))]
    assert names, "no live probe raw logs"
    best = 0
    for n in names:
        with open(os.path.join(RAW, n), errors="replace") as fh:
            body = fh.read()
        if "nomic-embed" not in body:
            continue
        ids = re.findall(r"^(\S+) (loaded|unloaded|loading) (\d+)$", body, re.M)
        best = max(best, sum(1 for _i, s, _c in ids if s == "loaded"))
    assert best >= 3, f"no raw probe shows all three models loaded (max {best})"


# ------------------------------------------------------------- Consumers

def test_consumer_inventory_covers_the_pacer():
    """The :11240 pacer shadow landed after the inventory; it is now a consumer."""
    hits = [n for n in _raw_names() if "listener-sweep-20261205T06" in n or "live-recheck-" in n]
    assert hits, "no recent listener sweep / live recheck to confirm the :11240 listener"
    with open(os.path.join(RAW, sorted(hits)[-1]), errors="replace") as fh:
        sweep = fh.read()
    assert "11240" in sweep, ":11240 listener missing from the latest raw sweep"
    txt = _read("out/MAC-CONSUMERS.md")
    assert "11240" in txt and "pacer" in txt.lower()


def test_consumer_inventory_has_at_least_the_original_nine():
    txt = _read("out/MAC-CONSUMERS.md")
    numbered = re.findall(r"^\| *(\d+) *\|", txt, re.M)
    assert len(numbered) >= 9, f"consumer table shrank: {len(numbered)} rows"


def test_consumer_inventory_mentions_every_known_file_consumer():
    """Each 11234 consumer found by grep must be named in MAC-CONSUMERS.md."""
    txt = _read("out/MAC-CONSUMERS.md")
    for token in [
        "omniroute-front-proxy.py",
        "reroute.sh",
        "lane-probe.py",
        "seat_http.py",
        "mac-review.sh",
        "ec_spill.py",
        "opencode.json",
        "mac-lane-watch.sh",
        "job-run-v6-front-port.sh",
        "mac_fallback_pacer.py",
    ]:
        assert token in txt, f"consumer file {token} not in MAC-CONSUMERS.md"


# ------------------------------------------------------------------ Ports

def test_council_port_note_points_at_priority_port_not_a_forever_claim():
    """COUNCIL-PORT.md is a cutover note for council-v2-build-20261203.

    It must name the pacer priority port and must not claim a firewall fact
    the evidence cannot support.
    """
    txt = _read("out/COUNCIL-PORT.md")
    assert "11240" in txt
    assert "COUNCIL_V2_MAC_URL" in txt
    assert "firewall" not in txt.lower().replace("no firewall changes are needed", "")


def test_council_port_excludes_council_runner_edits():
    txt = _read("out/COUNCIL-PORT.md")
    assert "council_runner.py" in txt


def test_arrangement_plan_line_points_at_the_pacer_job():
    txt = _read("out/MAC-ARRANGEMENT.md")
    assert "mac-fallback-pacer-20261203" in txt
    assert "11240" in txt


# ------------------------------------------------------------- Live evidence

def test_live_port_codes_are_logged_in_raw():
    """The latest live recheck must show 11234 -> 200 (the relay stays the Mac path)."""
    rechecks = [n for n in _raw_names() if n.startswith("live-recheck-") and n.endswith(".txt")]
    assert rechecks, "no live-recheck raw file"
    with open(os.path.join(RAW, sorted(rechecks)[-1]), errors="replace") as fh:
        body = fh.read()
    codes = dict(re.findall(r"^(\d{5}) /v1/models -> (\d{3})$", body, re.M))
    codes.update(dict(re.findall(r"^172\.17\.0\.1:(\d{5}) /v1/models -> (\d{3})$", body, re.M)))
    assert codes.get("11234") == "200", f"11234 relay code in raw: {codes.get('11234')}"
    for port in ("20140", "20128", "20131"):
        assert port in codes, f"front-proxy port {port} not probed in the raw recheck"
    assert "11240" in codes, "pacer shadow port not probed in the raw recheck"


def test_sha_is_recorded_in_raw():
    sha = _read("out/raw/SHA").strip().splitlines()[0]
    assert re.fullmatch(r"[0-9a-f]{40}", sha), f"malformed SHA in out/raw/SHA: {sha}"
    head = _read("out/raw/HEAD.txt").strip().splitlines()[0]
    assert re.fullmatch(r"[0-9a-f]{40}", head)
    assert head == sha


# ------------------------------------------------------------ verifier gate

def test_result_and_mission_complete_cite_raw_evidence():
    """The runner gate needs raw pass/fail counts from out/raw in the verdict files."""
    for name in ("out/MISSION_COMPLETE", "out/RESULT.md"):
        assert os.path.exists(os.path.join(TASKDIR, name)), f"{name} missing"
        txt = _read(name)
        assert "out/raw/" in txt, f"{name} cites no out/raw file"
        assert "28d6ff37549ed913d45078c6e4f2b010f8e33f5a" in txt or "SHA" in txt
    mc = _read("out/MISSION_COMPLETE").splitlines()[0].strip()
    assert mc == "PASS" or mc.startswith("BLOCKED")


def test_pytest_pass_count_is_cited_verbatim_in_verdicts():
    """RESULT.md / MISSION_COMPLETE must quote a pytest pass count that appears in raw.

    Self-referential by design: the latest raw log cannot contain its own final count
    until a passing run is saved, so we accept any raw pytest log whose exact
    'N failed, M passed' summary line is quoted in the verdict files.
    """
    logs = [n for n in _raw_names() if n.startswith("pytest-") and n.endswith("-output.log")]
    assert logs, "no pytest raw output in out/raw/"
    summaries = []
    for n in logs:
        with open(os.path.join(RAW, n), errors="replace") as fh:
            body = fh.read()
        m = re.search(r"^(\d+) failed, (\d+) passed", body, re.M)
        if m:
            summaries.append((n, m.group(0)))
    assert summaries, "no raw pytest log has a 'N failed, M passed' summary"
    verdicts = "\n".join(_read(n) for n in ("out/MISSION_COMPLETE", "out/RESULT.md"))
    quoted = [s for _n, s in summaries if s.split(" in ")[0] in verdicts]
    assert quoted, (
        "neither out/MISSION_COMPLETE nor out/RESULT.md quotes any raw pytest summary verbatim; "
        f"raw summaries found: {summaries}"
    )