# mac-arrangement-20261203

CEO order (Andy voice f6501e39, 3 Dec 2026): take as much load onto the Mac Studio LM Studio as it safely can, Dell-side only, protected Mac agents never starved.

## Outputs (in the taskdir `out/`, not this repo)
- `out/MAC-ARRANGEMENT.md` — final arrangement: MAC-PARALLEL=4 kept, Dell cap 1 gpt-oss-120b + 1 qwen3.6-35b-a3b, prompt-size limit, dead-lane cause, plan line pointing at job mac-fallback-pacer-20261203.
- `out/MAC-CONSUMERS.md` — inventory of every Dell consumer of 172.17.0.1:11234 with live `ss` evidence.
- `out/COUNCIL-PORT.md` — cutover note for council-v2-build-20261203 (priority port, no council_runner.py edit here).
- `out/NEED-MAC-AGENT-CHECK.md` — request to eggbot/MAC-AGENT-TRAINER-DIRECT for protected-agent 60s proof.
- `out/EVIDENCE.md`, `out/PROGRESS.md`, `out/SKILLS-USED.md`, `out/raw/` — raw evidence per RUNNER-RULES rule 3.

Per STEER 23:41 (newest note wins) this job does NOT build the relay/pacer; that belongs to factory-tasks/mac-fallback-pacer-20261203 (log-only on 127.0.0.1:11240 for 24h, council cutover later).
