# MAC-ARRANGEMENT — final (out/MAC-PARALLEL-TEST.md + STEER newest-note-wins)
Date: 2026-12-04T00:58Z
Sources: out/MAC-PARALLEL-TEST.md (MAC-AGENT-TRAINER-DIRECT 19:55–20:45 GMT); STEER 20:50 + 22:59 + 23:34 + 23:40 + 23:41 (newest wins)

## Parallel value
- MAC-PARALLEL = **4** (kept). Neither 6 nor 8 passed.
- Pool 262144 shared; compute-bound ~15–23 tok/s aggregate whatever slot count.
- lmstudio-autoload.sh unchanged on Mac (already re-applies 262144/4).

## Dell cap (STEER 20:50 override of BRIEF parallel-2 formula)
- **gpt-oss-120b: 1 concurrent Dell call**
- **qwen3.6-35b-a3b: 1 concurrent Dell call**
- Total Dell in-flight via relay: **2** (not "parallel-2" on gpt-oss alone).
- Protected agents (OpenClaw / mac agent on 127.0.0.1:1234, local to the Mac) reserve the other Mac slots; never starved by Dell.

## Slot split
| slot | owner | notes |
|---|---|---|
| protected ×2 | Mac-local OpenClaw / CEO agent | local 1234; not via Dell relay |
| Dell gpt-oss ×1 | councils first, then mac-lane / other | priority queue at relay |
| Dell qwen ×1 | council seats preferred | STEER: council load on qwen |

## Prompt-size limit (mac lane)
- Input ≳ 8k tokens OR max_tokens > 2k → next Dell-side lane, not Mac.

## Reload windows / health
- Mac autoload re-apply windows: **:15 / :45** (per STEER).
- Health: `/v1/models` via relay must stay 200/401.
- `/api/v0/models`: nomic-embed loaded ctx 2048; qwen3.6-35b-a3b loaded ctx 262144; gpt-oss-120b loaded ctx 131072 (all three "loaded").

## Dead-lane cause (STEER 23:34, due 00:30)
LANES.tsv at ~23:24 shows **mac dead on 35s timeout** (`mac	dead	35100	TimeoutError`). Root cause found at 00:48–00:56:
- `/api/v0/models` reports all three models **loaded** (not unloaded — so the model is present).
- gpt-oss-120b `/v1/chat/completions` call **hangs** (HTTP=000, time=35s timeout) — the Mac is compute-bound / mid-generation on another call and does not answer within the probe deadline.
- qwen3.6-35b-a3b `/v1/chat/completions` answers in ~1.5s (fine).
- The protected OpenClaw agent's local health check on 127.0.0.1:1234 also got no answer within 300s at p4/p6/p8 because Dell traffic holds gpt-oss PROCESSINGPROMPT / qwen GENERATING.
- Conclusion: **Dell traffic alone starves the gpt-oss lane; the protected agent cannot get a Mac slot.** Cap needed (enforced at relay): 1 gpt-oss + 1 qwen Dell in-flight, councils first, everything else waits/falls back to Dell-side lanes. Fix is the priority relay (cap 1+1); beyond that the pacer build belongs to job mac-fallback-pacer-20261203.
- Ruled out by the same evidence: an unload/reload-window cause — `/api/v0/models` reports `state=loaded` for all three models at the probe time, and the model states are unchanged in the 07:13Z recheck (out/raw/live-recheck-20261205T071332Z.txt). The 35s hang is queueing/starvation of gpt-oss under Dell in-flight load, not a reload.

## Front-proxy change (BRIEF step 3)
- Take 11234 OUT of omniroute-front-proxy UPSTREAMS failover chain (or cap MAC_SPILL_MAX at 1).
- Restart only `omniroute-front-proxy.service`. Never touch omniroute / omniroute-b containers.
- Proof: 20128/20131 failover still works with status codes only (`-o /dev/null -w '%{http_code}'`).

## Consumer list — complete
- out/MAC-CONSUMERS.md (step 1, filled; 11 rows). Key consumers:
  1. omniroute-front-proxy spill (127.0.0.1:20140, also 0.0.0.0:20140 in 2026-12-05 sweeps) — `UPSTREAMS[2]` + `MAC_SPILL_MAX=4` spill to 11234 → must leave/cap.
  2. rate-reroute probe (reroute.sh) — 5-token probe to 11234 → probe class.
  3. zero-friction lane-probe.py — `MAC_URL` → probe class.
  4. council-v2 seats (seat_http.py `COUNCIL_V2_MAC_URL`, config/seats.yaml `macstudio/gpt-oss-120b`) → **council priority**.
  5. mac-review.sh (council 2nd family, slot1/slot2 locks) → **council priority**.
  6. ec_spill.py (estate-coding overflow to mac cap 2) → job class.
  7. opencode macstudio provider (`baseURL http://127.0.0.1:11234/v1`) → job class.
  8. mac-lane-watch.sh `/v1/models` health GET → probe class.
  9. roastroom council — estate free models only, not a 11234 consumer.
  10. mac-fallback-pacer shadow (new listener 0.0.0.0:11240, PID 1849500) → job/shadow class, counted never blocked.

## Test results
- Parallel stress: see MAC-PARALLEL-TEST.md (p4: 12 reqs, 4 timeouts, p50 28.5s; protected agent FAIL at p4/p6/p8 under Dell load).
- Relay unit tests: **deferred** — BRIEF step 2 build belongs to job mac-fallback-pacer-20261203 per STEER 23:41; this job does not build the relay/pacer.
- Live relay proof: **deferred** to mac-fallback-pacer-20261203.
- Protected-agent 60s answer while Dell traffic runs: **pending** (NEED-MAC-AGENT-CHECK after relay land by pacer job).

## Before / after (protected agent)
- Before: health check no answer within 300s at p4/p6/p8; idle retry 240s while Dell traffic held gpt-oss PROCESSINGPROMPT / qwen GENERATING.
- After: TBD — must answer within 60s with Dell cap 1+1 enforced (pacer job).

## Plan line (STEER 23:40/23:41, due 00:30)
- Build plan points at job **factory-tasks/mac-fallback-pacer-20261203** (CEO launch request 23:39).
- This job (mac-arrangement-20261203) does NOT build the pacer; it keeps out/ current with relay facts, dead-lane cause, parallel limits.
- Pacer: log-only on 127.0.0.1:11240 for 24h (PACER_ENFORCE=0), shadow/passthrough, no blocking, no change to omniroute combos and no change to the 11234 relay. A council decides cutover via readiness/COMBO-CLEANUP.md. No claude (CLAUDE-HOLD). Untagged callers counted, never blocked, until module 8.
- Add plan line in out/MAC-ARRANGEMENT.md pointing at job-mac-fallback-pacer-20261203.

## Status
- Arrangement numbers locked from test + STEER. Dead-lane cause diagnosed (gpt-oss chat hang 35s; qwen fine).
- Next: pacer job builds relay/pacer; councils; restart relay only; live checks; NEED-MAC-AGENT-CHECK.
