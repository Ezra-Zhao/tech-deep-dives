# Once Success Intervals Turn Random, the Locked Phase Scatters — but Pending Accumulates Across Short Gaps: A Random-Interval Control Run

Author: Guangyi Zhao

## 1. Problem and background

The half-dead bench in my 2026-11-22 article used the tidiest possible success pattern: the exporter succeeded exactly once every 30 seconds (arm B). Under that regularity, the absent() alert was phase-locked — a successful sample is visible for only about 10 seconds, rules evaluate every 15 seconds, and once the evaluation phase landed in the invisible window it stayed there forever: the alert fired and then held for 386.6 seconds without resolving, even though 13 successes arrived in between and not one was ever seen by an evaluation. The 2026-12-09 retest changed the evaluation interval to 16 seconds; the phase started sliding, and the permanent firing degraded into one leaked firing per 240 seconds. Both articles left the same account open: real half-dead targets do not succeed on a metronome — their intervals jitter. Under random jitter the phase should drift on its own and the lock should weaken. By how much was unmeasured.

This article settles that account. Bench, rules and the 15-second evaluation interval are exactly the original run's; the single variable is the success pattern — from "the first of every P attempts succeeds" (deterministic period) to "each attempt succeeds independently with probability p" (Bernoulli), so success gaps follow a geometric distribution (the discrete, memoryless, Poisson-style law) with the same per-arm means as before (≈10/30/120 s). The headline: the lock does scatter. Arm B's firing share of polls fell from 66/82 (80.5%) in the original run to 33/122 (27.0%), and all three firing episodes resolved after later successes — nothing stayed lit. But what scattered did not vanish: two of B's three firings did not sit inside a long gap at all. They were accumulated *across* intermediate short gaps — the intervening success arrived, its ≈10 s visible window was missed by every evaluation, and the pending clock simply carried on as if that success had never happened. Randomisation removes phase resonance; it does not remove the more basic fact that the visible window is narrower than the evaluation step. Of the preregistered predictions (P1–P7, P7 being the bench gate), P1, P2, P4, P5 and P6 hit; P3 missed; P7's arm-C sub-item missed. Section 3.5 accounts for each.

## 2. Method

The bench matches the 2026-11-22 original in every parameter: the same Prometheus 3.15.0 binary, scrape interval 5 s, scrape timeout 4 s, evaluation interval 15 s (rule group and global, as in the original), for: 1 m, default 300 s lookback, a fresh TSDB per arm, loopback only; the same two rules verbatim (absent(present) and up == 0; promtool check SUCCESS). The scraped side is a new random-interval exporter written for this run: in healthy mode every attempt succeeds; in flaky mode each attempt draws independently — with probability p it returns present=1 fast, otherwise it hangs 6 s and fails by the 4 s timeout. Each arm's random source is a separate deterministic seed (20261210 + arm index), frozen in the preregistration and the source before any sequence was generated — no seed shopping — and every attempt is logged.

Four arms run in parallel on one wall clock, flipping from a ≈35 s healthy baseline into flaky simultaneously:

| Arm | p | Target mean gap | Original counterpart | Timestamps |
|---|---|---|---|---|
| A | 1/2 | ≈10 s | period 2 | no |
| B | 1/6 | ≈30 s | period 6 (main test) | no |
| C | 1/24 | ≈120 s | period 24 | no |
| D | 1/6 | ≈30 s | period 6 | yes |

Two deliberate deviations from the original, stated up front. First, the flaky phase is 600 s instead of 400 s: a random arm needs more gap samples, and the tail of the longest-gap distribution needs exposure time; all comparisons against the original therefore use shares and episode structure, never raw counts. Second, "orthogonalising rate and interval" in this run means precisely this: the mean success rate and the mean interval match the original arm for arm, and the only variable is the *shape* of the interval distribution and the phase coherence that disappears with it. Rate and interval themselves remain reciprocals under a single parameter p and cannot be separated further here; Section 5 says so again rather than dressing it up. Every 5 s I poll each arm's instant present, absent() and up queries plus the full alert snapshot (activeAt compared poll by poll): 122 flaky-plus-tail polls per arm.

## 3. Measurements

### 3.1 The four arms (this random run vs. the periodic original)

| Arm | Realised gaps (mean / median / max) | present-empty polls | absent() alert | up==0 alert |
|---|---|---|---|---|
| A (mean ≈10 s) | 10.9 / 10.0 / 30.0 s (56 gaps) | 43/122 (was 0/82) | 16 pending episodes (13.0–44.6 s), 0 firing (was 0 episodes) | Identical to absent(), episode for episode |
| B (mean ≈30 s) | 37.0 / 35.0 / 90.0 s (15 gaps) | 91/122 (was 54/82) | 7 episodes: 4 pending + 3 firing (178.9 / 89.5 / 74.8 s), all resolved (was: 1 firing held 386.6 s, never resolved) | Identical to absent() |
| C (mean ≈120 s) | 65.6 / 35.0 / 235.0 s (9 gaps) | 102/122 (was 74/82) | 7 episodes: 5 short pendings + 2 firing (one resolved after 224.3 s; one still open at the cut, 185.0 s observed) (was: 1 firing identical to B, held throughout) | Identical to absent() |
| D (mean ≈30 s, timestamped) | 35.9 / 20.0 / 150.0 s (17 gaps) | 0/122 (was 0/82) | 0 episodes (was 0) | 6 episodes: 5 pending + 1 firing (299.8 s), then resolved (was: 1 firing held 401.6 s) |

Bench gate first: arms A and B realised mean gaps of 10.9 s and 37.0 s, inside the preregistered bands (7–14, 22–40); B succeeded 16 times (gate ≥12); attempt counts were 123/123/123/124 across the arms, the original's order of magnitude. Arm C's realised mean, 65.6 s, falls below its preregistered 70–200 s band (accounted for in §3.5): it drew denser successes than nominal — 10 successes in 123 attempts (realised rate 8.1% against a nominal 4.2%, ≈5 expected) — with a properly geometric shape (median 35 s, a 235 s tail). Everything said about C below is read as "a realised ≈66 s random arm", not as a 120 s arm.

### 3.2 Arm B: the permanent firing is gone; the episode structure changed shape entirely

The original B had a one-line alert ledger: a single pending that walked into a firing and stayed lit for 386.6 seconds. This run's B has seven episodes, starting (relative to the flip) at 17.1, 62.1, 122.1, 317.1, 377.1, 482.1 and 572.1 s, with lengths 28.1, 43.3, 178.9, 44.1, 89.5, 74.8 and 35.0 s (the last still open at the cut, never fired). Three episodes fired, and all three resolved after a later success — "fires and never clears" did not occur. Firing polls: 33/122 = 27.0%, between the periodic original's 80.5% and the coprime-interval run's 8.6% (7/81). Random jitter weakened the lock by roughly two-thirds, but less cleanly than changing the evaluation interval did — which makes sense: a 15 s evaluation step against a ≈10 s visible window has a substantial miss probability per success, and a random phase merely replaces "miss the same successes forever" with "miss each success with some probability".

On the interval side, B's 15 gaps were 10, 35, 35, 25, 35, 5, 10, 90, 55, 60, 65, 40, 25, 15, 50 s — mean 37.0, median 35.0, exactly one gap of 90 s and only four ≥55 s. Under the original mechanism (invisible window ≈ gap − 10 s; firing needs 60 s of continuous truth, i.e. a single gap ≥≈70 s), B should have fired at most once. It fired three times. The extra two are the next section.

### 3.3 The extra firings: pending that survives across gaps

Aligning each firing episode with the gap ledger (the gap containing the firing moment; the longest gap overlapping the episode):

| Firing episode (start / length) | Gap at firing moment | Longest overlapping gap |
|---|---|---|
| B 122.1 / 178.9 s | 90 s | 90 s |
| B 377.1 / 89.5 s | 40 s | 65 s |
| B 482.1 / 74.8 s | 50 s | 50 s |
| C 182.1 / 224.3 s | 235 s | 235 s |
| C 422.1 / 185.0 s | 105 s | 105 s |
| D up 257.1 / 299.8 s | 150 s | 150 s |

C's and D's three firings sit honestly inside long gaps (105–235 s), the original mechanism. B's last two do not: episode lengths of 89.5 s and 74.8 s with no overlapping gap longer than 65 s and 50 s — no single gap's invisible part (gap minus the ≈10 s visible window) can fill the 60-second for:. The only explanation is concatenation. The gap sequences let me close the arithmetic: the episode starting at 377.1 s spans gaps of 65, 40, 25 s, whose invisible parts are ≈55, 30, 15 s — the first accumulates ≈55 s of pending, the intervening success is missed, the second adds ≈30 s, the cumulative truth crosses 60 s, and the firing lands inside the 40 s gap. The episode starting at 482.1 s spans 25, 15, 50 s (invisible ≈15, 5, 40 s): with both intervening successes missed, the sum is ≈60 s and the firing lands in the 50 s gap. Each episode's activeAt never changed (the distinct activeAt counts equal the episode counts exactly — A 16, B 7, C 7), which rules out the observational artifact of two episodes merged by polling: these are single, continuous pendings.

So the failure mode after randomisation has two species: long-tail firings (the geometric distribution's long gaps — unavoidable) and concatenated firings (medium gaps chained by a missed visible window). The second species does not exist in the periodic world — there, an arm is either locked end-to-end or (arm A) entirely quiet. Its probability is set jointly by "one success's visible window is missed by the whole evaluation grid" and "the neighbouring gaps are both on the long side".

### 3.4 Arms A, C, D: the other mirror, and the timestamp again

Arm A (realised mean 10.9 s) is the opposite-direction control. Periodic A had 0/82 present-empty polls and zero alert episodes — an ≈1 s invisible window that neither evaluations nor polls ever caught. Random A drew gaps up to 30 s: present-empty rose to 43/122 and absent() produced 16 pending episodes (13.0–44.6 s) — randomisation turned the original's "completely quiet" arm into "frequent pending, never firing": the longest gap's invisible part is ≈20 s, nowhere near 60 s, and all 16 episodes cleared at the next success. A's ledger is a warning against reading pending counts as a health metric: under random half-death, pending is routine; firing is the line that means something.

Arm C's two firings both sit in genuine long gaps (235, 105 s) and the first resolved after 224.3 s — the original's C, lit identically to B for the entire run, did not recur. With the §3.1 caveat kept in view: C realised a mean of 65.6 s, not the nominal 120 s, so its 47.5% firing share (58/122) is the number for a ≈66 s random arm, not for a 120 s one.

Arm D is two-faced as ever: present never empty (0/122), absent() at zero episodes — timestamp protection is independent of the success pattern, confirmed a third time — while its unprotected up produced 6 episodes with one firing of 299.8 s, spanning the 150 s and 115 s long gaps with shorter ones concatenated in, and resolved after a success. The original D up firing held 401.6 s; this one healed. Same direction as B.

### 3.5 Preregistration scorecard

- P1 (B: ≥4 episodes, at least one firing that later resolves): hit. Seven episodes; all three firings resolved.
- P2 (B firing share ≤40%): hit. 33/122 = 27.0% (original: 80.5%).
- P3 (every firing episode starts inside a gap ≥55 s, and no firing occurs inside a gap <55 s): missed. C's two firings comply under both readings (235, 105). B's three start inside gaps of 35, 65, 25 s and fire inside gaps of 90, 40, 50 s — two of three violate the criterion either way. The cause is §3.3's concatenation: my preregistration only budgeted single gaps and left out the "evaluation misses a visible window, pending survives across the gap boundary" path. Recorded as a miss, with the mechanism that replaces it.
- P4 (A never fires): hit. Sixteen pending episodes, zero firings. (I set no prediction on A's pending count; the 16 episodes are themselves a shape update against the original's zero, reported in §3.4.)
- P5 (C still fires, and resolves at least once): hit. Two firings; the first resolved after 224.3 s (the second was still open at the cut).
- P6 (D: absent() zero episodes; up ≥3 episodes with at least one firing that resolves): hit. absent() zero; up 6 episodes, one firing, resolved.
- P7 (bench gate: B mean 22–40 s with ≥12 successes; A mean 7–14 s; C mean 70–200 s): partially missed. A (10.9) and B (37.0, 16 successes) comply in full. C realised 65.6 s, 4.4 s below the 70 s floor — its draw ran dense (realised rate 8.1% vs. nominal 4.2%). C's conclusions have been re-read against the realised mean throughout (§3.1, §3.4); nothing about C is claimed at the nominal 120 s.

## 4. Analysis and trade-offs

First, the weakening now has three coordinates on the same bench and the same arm B: periodic successes + 15 s evaluation → 80.5% firing share, held permanently; random successes + 15 s evaluation → 27.0%, three firings, all self-healing; periodic successes + 16 s evaluation → 8.6%, one leak per 240 s. What randomisation buys is chiefly the end of permanence — the phase no longer resonates, so after any firing, the next success an evaluation happens to catch clears it. What it does not buy is quiet: a 27% firing share is still real on-call noise, and concatenated firings prefer exactly the periods that look healthiest ("the target keeps coming back every 40–65 seconds, yet the alert managed to accumulate a full minute").

Second, the criterion gains another layer. The earlier articles' criterion was "visible window × evaluation phase"; this run adds: pending is settled across gap boundaries, not reset per gap. As long as the visible window (≈10 s) is narrower than the evaluation step (15 s), any single success has a non-zero chance of being missed wholesale, and two consecutive medium gaps (40–65 s each) can chain into a firing with no long gap anywhere. The deployment conclusion is unchanged and now harder: do not treat the survival of an absence-type alert as evidence about a half-dead target — use a direct quantity such as "time since the last successful scrape", which has no visible window and therefore no misses and no chaining. Making the evaluation interval coprime remains the zero-cost first step; this run adds its control: it helps periodic successes most, and its marginal value on random successes is unmeasured (§5).

Third, report pending counts and firing shares separately. Randomisation took A from zero episodes to 16 pendings and B from one episode to seven — a rising episode count here is not deterioration; it is the alert beginning to *see* the everyday shape of half-death. The two quantities comparable across runs are the firing share and the longest firing episode.

Nothing in the repository's rule files was changed by this run; the random exporter and all run material live in this project's data/.

## 5. Limitations and open problems

- One random sequence per arm: the tail behaviour (longest gap, the specific concatenations) is this draw's realisation and would move with another seed. The random point of the three coordinates (80.5% / 27.0% / 8.6%) carries unquantified sampling variance; quantifying it needs ≥5 seeds per arm at roughly five times the live-run cost. Not done here.
- Arm C drew dense (realised rate 8.1% vs. nominal 4.2%): all C conclusions are read at the realised 65.6 s mean. A nominal-120 s random arm's firing share remains unmeasured, to be picked up by a multi-seed run.
- Rate and interval are not truly orthogonalised: under a single parameter p, mean rate and mean interval are reciprocals. This run isolates exactly one variable — distribution shape / phase coherence — not the pure effects of rate and interval separately. A fully orthogonal design (fixed mean interval, independently varied rate, e.g. via a forced quiet period after each success) was not built.
- Only the geometric law was tested. Real half-death jitter may be autocorrelated (clustered failures, gradual recovery); the memoryless geometric law is the cleanest case, not the only one.
- Random successes + coprime evaluation (16 s) were not combined. By mechanism, concatenated firings should fall further (the step changes but stays wider than the visible window, so they should not reach zero) — labelled inference, not measurement.
- Loopback, one machine, four arms on one wall clock, for: 1 m — the same scope bounds as the earlier articles. Absolute numbers bind to that setup; the shapes (randomisation ends permanence, concatenated firings, pending settled across gaps) do not.

## 6. References

1. Prometheus documentation, Querying / Basics, "Staleness": failed scrapes drop stale markers; samples carrying their own timestamps get no synthesised stale marker. https://prometheus.io/docs/prometheus/latest/querying/basics/
2. Prometheus documentation, Alerting rules: the pending semantics of for: and the evaluation interval. https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/
3. Prometheus documentation, Querying / Functions, absent(). https://prometheus.io/docs/prometheus/latest/querying/functions/
4. Previous articles in this repository: "Half-Dead Is the Hardest to Catch" (2026-11-22, the original run and bench), "Changing the Evaluation Interval to 16 Seconds Unlocked the Phase" (2026-12-09, the third coordinate), "Give Samples a Timestamp and the Blind Window Goes Back to Six Minutes" (2026-10-31, the source of arm D's timestamp setup).
5. This run's material (archived in the project data/ and synced with this article into the tech-deep-dives repository's data/): 2026-12-10-random-interval-prereg.md (the preregistration, frozen before the run), 2026-12-10-random-interval-rules.yml (the two candidate rules, group interval 15 s, promtool check SUCCESS), 2026-12-10-random-interval-exporter.py (the random-interval scraped side, seeds frozen in source), 2026-12-10-random-interval-live.py (the live driver), 2026-12-10-random-interval-live-progress.jsonl (per-poll progress), 2026-12-10-random-interval-live.json (the full record), 2026-12-10-random-interval-posthoc.py and 2026-12-10-random-interval-posthoc.json (episode and attempt recomputation), 2026-12-10-random-interval-gaplink.json (firing-to-gap alignment), 2026-12-10-random-interval-bench.json (summary). The Prometheus binary is the official 3.15.0 release and is not redistributed.

---

Author: Guangyi Zhao. The experiments, code and data in this article are my own clean-room work: the random-interval exporter, the configuration, the rules and the live scripts were all written by me; the experiments ran only on the local loopback interface, and process start/stop applied solely to processes I started. No client information or third-party system is involved.
