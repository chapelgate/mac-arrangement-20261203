# COUNCIL-PORT.md — cutover note for job council-v2-build-20261203

This job (mac-arrangement-20261203) does NOT edit council_runner.py (BRIEF step 4).

When the priority relay / pacer lands (job mac-fallback-pacer-20261203, log-only on 127.0.0.1:11240 for 24h,
council cutover later), point council seats at the **priority port**:

- `dell-services/council-v2/seat_http.py`: `COUNCIL_V2_MAC_URL` → `http://127.0.0.1:11240/v1/chat/completions`
  (or the priority listen port the pacer exposes, e.g. 11235 once the capped relay is live).
- `dell-services/council-v2/config/seats.yaml` seat `macstudio/gpt-oss-120b` keeps its model_id; only the URL changes.
- `dell-services/model-pin/mac-review/mac-review.sh` council second family → same priority port (max 4 concurrent,
  600s timeout per RUNNER-RULES rule 5 update 2/3).

Classification at the relay/pacer is by listen port only — no secret parsing (BRIEF step 2). Council traffic
jumps ahead of mac-lane/job/probe queues; protected agents on the Mac (local 1234) are never starved by Dell.

Cutover is council-gated via dr eggbot alongside readiness/COMBO-CLEANUP.md. Until then 11234 stays as-is.
