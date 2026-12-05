# MAC-CONSUMERS.md — Dell consumers of the Mac LM Studio relay (port 11234)

Updated: 2026-12-04T00:45Z (job mac-arrangement-20261203, step 1 of BRIEF.md)
Choke point: the Mac is reached from the Dell ONLY through the 11234 relay
(`dell-services/mac-lmstudio-relay/relay.py`, PID 3102330, listens 172.17.0.1:11234 -> Tailscale SOCKS5
127.0.0.1:1055 -> Mac 100.88.230.82:1234). The trainer's own forwarder (127.0.0.1:11234, PID 3102298,
`/home/andy/mac-trainer/bin/mac-lmstudio-forward.py`, mac-lmstudio-forward.service) is a separate
loopback listener and is NOT touched by this job.

## Consumers found (grep of dell-services + opencode config + live `ss`)

| # | Consumer | Path | How it hits 11234 | Class for relay queue |
|---|----------|------|-------------------|----------------------|
| 1 | omniroute-front-proxy spill | `dell-services/omniroute-front-proxy.py` (127.0.0.1:20140, PID 3760927) | 3rd failover upstream `UPSTREAMS[2]` AND 429 "Mac spill" `MAC_RELAY=http://127.0.0.1:11234`, `FRONT_MAC_SPILL_MAX=4` concurrent | job (must leave) |
| 2 | rate-reroute probe | `dell-services/rate-reroute/reroute.sh` | probes `macstudio/gpt-oss-120b` with 5-token calls direct to 11234 when rerouting | probe |
| 3 | zero-friction lane probe | `dell-services/zero-friction/lane-probe.py` (`MAC_URL`) | 5-token lane health probe -> LANES.tsv `mac` lane | probe |
| 4 | council-v2 seats | `dell-services/council-v2/seat_http.py` (`COUNCIL_V2_MAC_URL`), `run_dryrun.py`, `config/seats.yaml` seat `macstudio/gpt-oss-120b` | chat completions via 11234 | **council (priority)** |
| 5 | mac-review.sh (council 2nd family) | `dell-services/model-pin/mac-review/mac-review.sh` | 3-retry chat call to 11234, max 4 concurrent (slot1/slot2 locks) | **council (priority)** |
| 6 | ec-spill (estate-coding overflow) | `dell-services/model-pin/ec_spill.py` + `ec-spill.conf` | spills waiting estate-coding jobs to `macstudio/gpt-oss-120b` cap 2 | job |
| 7 | opencode macstudio provider | `/home/andy/.config/opencode/opencode.json` provider `macstudio`, baseURL `http://127.0.0.1:11234/v1`, models gpt-oss-120b + qwen3.6-35b-a3b | every opencode `-m macstudio/...` cycle (incl. lane failover in `zero-friction/lane-failover.sh`) | job |
| 8 | mac-lane watchdog | `dell-services/mac-lane/mac-lane-watch.sh` | `/v1/models` health GET via 11234 | probe |
| 9 | mac-lane jobs | `dell-services/mac-lane/mac-run.sh` runs opencode on the Mac directly (not via 11234) but adds Dell traffic while Dell keeps calling the relay | indirect | job |
| 10 | roastroom council | `/root/jobs-work/councils/roastroom/` | uses estate OmniRoute free models only (no 11234 reference found) | n/a (not a consumer) |
| 11 | mac-fallback-pacer shadow | `dell-services/mac-fallback-pacer/mac_fallback_pacer.py` (job mac-fallback-pacer-20261203), listens **0.0.0.0:11240** (PID 1849500 at 2026-12-05T07:02Z, confirmed in `out/raw/live-recheck-20261205T071332Z.txt`) | log-only shadow/passthrough of 11234 traffic (PACER_ENFORCE=0); counted, never blocked, until module 8 | job (shadow; council cutover later) |

Also in the failover chain but not separate 11234 callers: `dell-services/job-run-v6-front-port.sh` documents
20128 -> 20131 -> 11234 (comment only; the actual spill caller is consumer 1).

## Live measurement (evidence in out/raw/)

- `out/raw/live-ss-inventory-*.txt` — `ss` sport/dport 11234 snapshot at capture time: 2 listeners
  (relay 172.17.0.1:11234 PID 3102330; trainer forward 127.0.0.1:11234 PID 3102298), live established
  conns to the relay: 0-1 at capture (idle windows) and 3-4 during traffic bursts
  (see `out/raw/live-ss-20261203T232153Z.txt` showing 4 conns from docker bridge 172.17.0.3 = front proxy spill).
- `out/raw/v1models-11234-*.code` — `/v1/models` via relay returns 200 (relay alive).
- All four conns seen at 23:21 came from 172.17.0.3 (the omniroute-front-proxy docker spill source).

## Priority-port plan (BRIEF step 2)

- New relay keeps 172.17.0.1:11234 (normal) and adds 172.17.0.1:11235 (council priority) forwarding to
  the same Mac. Cap = 1 in-flight gpt-oss-120b + 1 in-flight qwen3.6-35b-a3b (STEER 20:50), enforced at
  the relay as the single choke point; council queue jumps ahead of job queue; probes are cheap and short.
- Classification is by listen port only (no secrets parsed), per BRIEF.
- `out/COUNCIL-PORT.md` (step 4) tells job council-v2-build-20261203 to point seat_http `COUNCIL_V2_MAC_URL`
  at 11235; council_runner.py itself is NOT edited by this job.
