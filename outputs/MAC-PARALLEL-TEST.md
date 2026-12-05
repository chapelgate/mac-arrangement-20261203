# Mac LM Studio parallel test, 3 Dec 2026 19:55–20:45 GMT (run by MAC-AGENT-TRAINER-DIRECT on the Mac; relayed by dr eggbot)
Verdict: neither 6 nor 8 passes. gpt-oss-120b is back on parallel 4 with a 262144 shared pool. lmstudio-autoload.sh is unchanged (it already re-applies 262144/4); backup ~/bin/lmstudio-autoload.sh.bak-paralleltest-20261203-1955 on the Mac. Raw: ~/ai-setup/orchestrator/state/mac-trainer-direct/lmstudio-parallel-test/ (Mac).
Method: 4 min per level, a fixed ~400-word prompt, max_tokens 700, reasoning low, 300s timeout. Live Dell traffic kept running (real-world numbers); qwen3.6 and nomic stayed loaded. lms ps reports ctx 131072 at every pool size (kv-unified pool), so the 32k/64k per-slot sizing can't be verified.
| level / pool | reqs | errors | p50 / p95 s | agg tok/s | per-req tok/s | min free |
|---|---|---|---|---|---|---|
| 4 / 262144 | 12 | 4 timeouts | 28.5 / 28.5 | 15.7 | 24.8 | 25.6G |
| 6 / 196608 run1 | 12 | 0 | 190 / 190 | 23.4 | 3.9 | 29.4G |
| 6 / 196608 run2 | 12 | 1 timeout | 156 / 238 | 16.9 | 4.3 | 28.2G |
| 6 / 393216 | 18 | 6 timeouts | 82 / 93 | 19.5 | 13.2 | 17.9G |
| 8 / 262144 | 8 | 2 timeouts | 299 / 299 | 14.0 | 2.3 | 21.8G |
| 8 / 524288 | 8 | 8 timeouts | n/a | 0 | n/a | 7.7G (fail) |
Finding: the M1 Ultra is compute-bound at about 15–23 tok/s total whatever the parallel setting; more slots only split it thinner.
Protected agents: FAIL. OpenClaw main is the only OpenClaw agent on the Mac (the CEO agent was checked through main). It uses LM Studio locally on 127.0.0.1:1234. Its health check didn't answer within 300s at p4, p6 or p8, and an idle-ish retry hit 240s while lms ps showed gpt-oss PROCESSINGPROMPT and qwen GENERATING from Dell traffic alone.
qwen3.6-35b-a3b fits alongside gpt-oss at p4/p6 (20–29G free) and is squeezed out at 8/524288. It wasn't load-tested as a council seat.
Trainer recommendation: cap the Dell at 1 concurrent gpt-oss call, put council load on qwen3.6, and send big prompts to Dell-side lanes.
