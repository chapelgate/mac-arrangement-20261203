# NEED-MAC-AGENT-CHECK.md — ask eggbot / MAC-AGENT-TRAINER-DIRECT

During the next council run (after the capped relay/pacer lands via job mac-fallback-pacer-20261203):
1. Show the Dell cap held (max in-flight <= 2: 1 gpt-oss-120b + 1 qwen3.6-35b-a3b) — from relay/pacer JSONL + `ss -tn dport = :11234`.
2. Confirm BOTH protected agents on the Mac (mac agent / OpenClaw CEO agent, local 127.0.0.1:1234) answered
   within 60s while Dell traffic ran.

MAC-AGENT-TRAINER-DIRECT: please confirm both protected agents answered during the window, then write the
result into out/raw/mac-agent-check.txt (this taskdir). Include timestamps and per-agent answer latency.

Context: MAC-PARALLEL-TEST.md showed the protected agent got no answer within 300s at p4/p6/p8 under Dell load;
gpt-oss chat via relay hangs >35s while qwen answers ~1.5s (dead-lane diag, out/raw/dead-lane-diag-*.txt).
