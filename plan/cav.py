"""Cav's sub-2:48 plan as structured data. build() -> plan dict."""
from datetime import date, timedelta
import content as C

ID, NAME, GOAL = "cav", "Cav", "2:48:00"
START = date(2026, 7, 20)
RACE  = date(2027, 3, 7)

# Re-planned 2026-08-20. Weeks 1-4 are history and untouched. Wk 6 is a week off (see
# OFF_WEEKS), and the original ramp — 70/76/66/82/88 through the base phase — assumed a
# ~56 km/wk starting point that never materialised: weeks 1-5 actually ran 42, 29, 70, ~27
# and ~38, a ~40 km/wk chronic load. Rebuilding from where the runner IS rather than where
# the old array assumed he'd be, at 7-11% peak-to-peak steps. Peak is still 116, one week
# later (Wk 28 rather than 27), which is still 5 weeks out from the race.
VOL = [42,50,56,48,
       62,0,45,54,60,50,66,72,64,
       # Wks 15-16 cut for the left subtalar/medial-ankle injury (onset 22 Oct,
       # forced a 1.6 km abort on 27 Oct). Was 84 and 90. Wks 17-20 are the
       # rebuild ramp back to it: 46/60/74/85, was 76/97/101/92. Each step is
       # 15-30% up, which is steep for new volume but reasonable for RE-attaining
       # volume he was already running in October. Wk 21 (Sevilla) and everything
       # from wk 22 are untouched, so the marathon-specific block is intact.
       76,29,36,46,60,74,85,80,96,76,
       88,107,99,110,116,110,94,
       69,56,70]
LR  = [12,14,16,14,
       18,0,14,16,18,16,20,22,18,
       24,26,28,24,32,30,28,24,30,20,
       24,32,28,38,32,35,32,
       21,18,42.195]
# Wk 23 (21-27 Dec, Christmas) and Wk 24 (28 Dec-3 Jan, New Year) are a deliberate
# holiday dip after the Wk-21 half; Wk 25 (from Mon 4 Jan, the day after NYD+1)
# resumes the ramp back to peak.

# Hard long-run weekends (MP work, or wk 27's 38 km) — always followed by an easy one.
HARD_LR = {16, 18, 25, 27, 29, 31}
# Wk 26 was a TT week; it is now a real race on the Sunday (see DAY_OVERRIDE).
TT_WEEKS = {10, 13}

# Weeks written off in advance — travel, festivals, anything where training genuinely isn't
# happening. Planned downtime beats a week of sessions marked missed: the ramp steps down
# into it and rebuilds out of it, instead of pretending the week existed and leaving the
# runner to "catch up", which is how a break turns into an injury.
OFF_WEEKS = {6: "Lost Village"}
# First week back. Volume returns before intensity does — reintroducing threshold work in
# the same week as the mileage is the classic way to convert a planned break into a strain.
EASY_RETURN_WEEKS = {7}
# qkm() sizes the quality sessions per phase, which assumes the phase's usual volume. In the
# rebuild weeks the week is far smaller than the base phase assumes, so the two quality runs
# would eat it whole and leave the easy days rounding to two or three km each.
QKM_OVERRIDE = {7: {"tue": 9, "thu": 9}, 8: {"tue": 10, "thu": 10},
                9: {"tue": 9, "thu": 10}, 10: {"tue": 11, "thu": 10},
                11: {"tue": 7, "thu": 9}, 13: {"tue": 12, "thu": 11},
                # Alternating K's is 12 km of continuous work; 15 km leaves no warm-up.
                25: {"tue": 18, "thu": 17}, 29: {"tue": 18, "thu": 17}}
# Days whose sessions trade places in a given week, applied after the week is built so the
# sizing logic above still sees its normal Tue/Thu quality slots. Wk 8: Sunday's long run
# was run on Monday, so Tuesday's tempo would have landed on tired legs — the session moves
# to Wednesday and Wednesday's easy run comes forward. The S&C tag travels with the session
# it's attached to, which is correct: the hard-day block belongs with the quality run.
DAY_SWAPS = {8: (("Tue", "Wed"),), 9: (("Tue", "Wed"), ("Thu", "Fri")), 11: (("Tue", "Thu"),),
             # Wk 15 asked for on Mon 26 Oct: Tue/Wed swapped for Cav and Jamie both,
             # so they run the quality session together on the Wednesday. That left the
             # Wednesday threshold directly in front of the Thursday MP tempo, so Thu/Fri
             # swap too — threshold Wed, recovery Thu, MP Fri. Same weekly total, same two
             # quality sessions, but a day of easy running between them. Matters more than
             # usual this week: the missed wk 14 long run was run on Mon 26, so wk 15 lands
             # near 108 km on a four-week average of 64.
             15: (("Tue", "Wed"), ("Thu", "Fri"))}
# Individual days rewritten wholesale, applied after the week is otherwise built. Wk 10:
# Ibiza 24-26 Sep, so the 5K test moves to Wednesday the 23rd — the last clear day. The
# days that remain carry as much volume as they can without wrecking the test: Monday takes
# the bulk (furthest from it), Tuesday stays short (a quality session the day before a time
# trial costs more than it gives), the test day is just 1 km either side of the 5K, and the
# Sunday travel day picks up an easy evening run instead of being written off.
DAY_OVERRIDE = {
                # Wk 14's Sunday long run was not skipped — it was run the next morning,
                # Mon 26 Oct, and is logged there in wk 15. Leaving it as a due session here
                # counted one 24 km run as a miss in wk 14 and a tick in wk 15 at the same
                # time. It is a deferral, so the Sunday carries no target and the week's
                # volume drops to the 52 km that were actually due in it.
                14: {"Sun": ("Long run deferred — run on Mon 26 Oct instead, logged in wk 15",
                             "rest", 0)},
                # Cross-training key (HR from Karvonen 197/52, HRR 145, offset for mode —
                # bike runs ~5-10 bpm under running, deep water ~10-15 under):
                #   CT1 easy spin 45-60 min @ 133-148, cadence 90-95
                #   CT2 easy spin 45 min + 6x1 min high-cadence spin-ups @ 100-110 rpm
                #   CT3 bike threshold 4x6 min @ 163-172, 3 min easy between
                #   CT5 long bike 75-90 min @ 139-153
                # Two hard sessions a week is what holds VO2max; everything else genuinely
                # easy. No rowing or stair climber — both drive force through the footplate.
                # He opted out of aqua jogging (27 Oct), so this is bike-only. That costs a
                # little running-specific patterning, which the single-leg S&C work offsets.
                # ---- INJURY: left subtalar / medial ankle, onset 22 Oct 2026 ----
                # Felt on 22, 23, 24 and 26 Oct, then forced a 1.6 km abort on 27 Oct at
                # 5:33/km on the flat. Pain present from the first km of easy running is the
                # line where running stops being a judgement call. No bone tenderness and
                # strength tests were clean on 26 Oct, so this is soft tissue — but it has
                # worsened across five consecutive runs, so the fix is load removal, not
                # another shoe. Cross-training keeps the aerobic base; nothing weight-bearing
                # through a cornering or push-off load. No BJJ at all: mat work torques this
                # joint directly.
                # ---- REVISED 1 Nov: this is the THIRD event in the same left posterior
                # chain. March 2026 was left achilles pain at the musculotendinous junction,
                # bad enough to stop running. Around 2018 a football ankle/achilles sprain,
                # same side, on video. Two tendon episodes in one leg in eight months is a
                # capacity problem, not bad luck, and the likely root is deficits left over
                # from the sprain that were never rehabbed. That changes the treatment: rest
                # settles tendon symptoms while lowering tendon capacity, which is exactly
                # the March -> October loop. From here the ankle gets LOADED, daily, and
                # running returns early and small rather than late and big.
                # ---- REHAB, split by load. The split matters: tendon collagen synthesis
                # runs net-NEGATIVE for ~24-36 h after a heavy load and only turns positive
                # again around 48-72 h. Heavy work every day parks him in the catabolic half
                # of that cycle forever, which is the opposite of the goal. So:
                # DAILY (low load, ~8 min, both legs, run days included):
                #   R1 isometric calf hold 5x45 s single-leg mid-range, ~70% effort. Early
                #      analgesia and load tolerance without the recovery cost.
                #   R3 banded resisted inversion 3x15 slow — tib post direct
                #   R4 single-leg balance 3x30 s eyes closed — the 2018 sprain's legacy
                #   R5 short-foot / toe yoga 3x10 — intrinsics
                # GYM, 2x/week wks 16-17 (Mon + Fri), 3x from wk 18 (Mon/Wed/Fri). Never on
                # consecutive days. Heavy slow resistance: 3 s up, 3 s down, last rep hard.
                # Progress by LOAD, never by reps: 15RM in wk 16 down to 6RM by wk 20.
                #   G1 seated calf raise, bent knee — SOLEUS. The priority: running puts
                #      6-8x bodyweight through it, far more than gastroc. 4x8.
                #      Target by wk 20: 8 reps at 1.5x bodyweight (~105 kg).
                #   G2 standing calf raise, straight knee — gastroc. 4x8, single-leg when
                #      bodyweight gets easy, then weighted.
                #   G3 heel raise with the band pulling into eversion — tib post under real
                #      load, which R3 cannot reach. 3x10 slow.
                #   G4 rear-foot-elevated split squat 3x6-8 — single-leg strength and the
                #      hip control the sprain never got back.
                #   G5 Romanian deadlift 3x6 heavy — posterior chain.
                #   G6 Copenhagen plank 3x20 s/side + banded hip abduction 3x15 — glute med.
                # From wk 20, once G1-G2 are pain-free at load, add ELASTIC work: pogo hops
                # 3x20, then skipping, then low bounding. Tendon stiffness is what returns
                # energy at 3:59/km, and heavy slow work alone does not build it.
                # Secondary benefit worth more than the 215 lost km: heavy lifting above
                # ~80% 1RM improves running economy 2-8% in trained distance runners. This
                # layoff is the window to finally do it.
                # Test battery, both sides, numbers written down, repeated every Sunday:
                #   T1 single-leg heel raises to failure (height must hold) — L vs R.
                #      Benchmark is 25+; a distance runner should beat that comfortably.
                #   T2 knee-to-wall dorsiflexion in cm — L vs R
                #   T3 10 single-leg hops — pain yes/no
                # Left within 10% of right on T1 and T2 is the gate for quality work
                # returning. Until then the asymmetry IS the injury.
                15: {"Mon": ("Long run 24 km easy — wk 14's Sunday long run, run a day late",
                             "long", 24),
                     # Planned 11 km. He started, the ankle hurt from the first kilometre,
                     # and he stopped at 1.6 km. Knowing what we know now, the correct
                     # assignment for this day was zero running — so this is logged as a
                     # rest day honoured, not an 11 km session failed. The 1.6 km stays in
                     # Strava; it just is not a shortfall against anything.
                     "Tue": ("Pulled up at 1.6 km — ankle sore from the first kilometre, "
                             "so he stopped. Right call: this is where the layoff starts",
                             "rest", 0),
                     # Taken completely off — no running and no cross-training — while
                     # the ankle was still being worked out. By the 29th it was pain-free
                     # walking with stiffness only, so the rest did its job.
                     "Wed": ("FULL REST — no running, no cross-training. Ankle off "
                             "entirely", "rest", 0),
                     "Thu": ("NO RUNNING. CT2 easy spin 45 min @ 133-148 bpm + 6x1 min "
                             "high-cadence spin-ups @ 100-110 rpm, low resistance. Spin was "
                             "pain-free. PHYSIO: worth booking, no longer urgent", "rest", 0),
                     "Fri": ("NO RUNNING. CT3 bike threshold 60 min: 4x6 min @ 163-172 bpm, "
                             "3 min easy between · w/u 15 min · c/d 10 min  "
                             "+S&C upper body/core", "rest", 0),
                     "Sat": ("NO RUNNING. CT1 easy spin 45 min @ 133-148 bpm", "rest", 0),
                     # Pulled the return-to-run forward from Tue 3 Nov. Day 11, pain-free
                     # walking and a pain-free threshold bike, and with a tendon history the
                     # cost of two more rest days is higher than the risk of a 4 km jog/walk.
                     # The battery comes FIRST — it is the only objective read we have, and
                     # it is worthless once the legs are tired.
                     "Sun": ("BATTERY DONE: heel raises 30 L / 30 R, knee-to-wall 6.5 cm L / "
                             "8.0 cm R, hops pain-free both, left wobblier. RETURN TO RUN: "
                             "5 km treadmill @ 6:00/km, 0-1%. Then G4/G5/G6 — calf "
                             "calibration held back to Monday so the 24 h reaction stays "
                             "readable. DONE, ZERO PAIN: split squat 2 × 14 kg, RDL 50 kg "
                             "× 12  +M1 +R1", "recovery", 5)},
                # Graded return, every step conditional. If a gate fails, repeat the previous
                # step rather than skipping forward. No hills, no corners, no MP work.
                16: {# He says he is terrible at cycling and would rather run slowly, and a
                     # session he resents is a session that does not happen. So the two easy
                     # spins go: Monday becomes gym-only and Friday becomes a short slow run.
                     # Wednesday's bike threshold stays, and it is the LAST bike session —
                     # it is the only hard aerobic work available until running intensity
                     # returns in wk 18, and dropping it would make four straight weeks with
                     # none. Week goes 32 -> 36 km, which is the whole cost of the swap.
                     # The 24 h reaction is the real test, not the run itself: tendon pain
                     # reports late. Morning stiffness that clears in under 10 min is
                     # acceptable and expected; stiffness that lasts the morning, or any
                     # pain worse than yesterday, means repeat the previous step.
                     # NOT DONE. The calibration moves to Friday, which is now the only
                     # gym day this week.
                     "Mon": ("NO RUNNING — 24 h check was clean. GYM DID NOT HAPPEN; "
                             "calibration moved to Fri 6 Nov", "rest", 0),
                     # Second pain-free run in a row: treadmill 1 Nov, road 3 Nov. Road is
                     # a step up on surface variability from the treadmill, so this is a
                     # cleared gate, not a repeat.
                     "Tue": ("DONE, ZERO PAIN: easy 5 km flat, GT-2000. Second pain-free "
                             "run running, first on the road.  +R1", "recovery", 5),
                     "Wed": ("NO RUNNING. CT3 bike threshold 4x6 min @ 163-172 bpm, 3 min "
                             "easy between · w/u 15 min · c/d 10 min — the last bike "
                             "session  +R1", "rest", 0),
                     "Thu": ("Easy 7 km flat  +R1", "easy", 7),
                     # Monday's gym did not happen, so this is the only gym of the week and
                     # the calibration has to land here. G1 is the priority — the seated
                     # soleus number is what the wks 17-20 ladder is a percentage of. LEFT
                     # LEG FIRST, while fresh, or the injured side's number comes back
                     # corrupted by fatigue. G4/G6 drop this week: they were done Sun 1 Nov
                     # and finding the calf number matters more than a second exposure.
                     # DONE. Calibration attempted and NOT usable: standing single-leg
                     # bent-knee raise gave 10 L then 15 L on a second attempt, 15 R. A
                     # fatigued leg does not gain 50%, so the first was a cold unfamiliar
                     # movement. Video confirmed technique is sound — wall for balance, free
                     # foot in the air, knee bend held. But he cannot drop the heel below
                     # the step: the knee-over-toes position spends his dorsiflexion before
                     # the heel descends, so the test measured ankle range, not soleus.
                     # Recalibrate SEATED on Mon 9 Nov. No capacity deficit found.
                     "Fri": ("DONE: easy 4 km, then gym — calf work, G2, G3, G5 RDL, G4/G6. "
                             "Calibration not usable (bottomed out on dorsiflexion, not "
                             "strength); moved to Mon 9 Nov, seated  +R1",
                             "recovery", 4),
                     # Left ANKLE JOINT stiffness on Sat morning — not calf DOMS, not
                     # pain. First reaction since the return, and it follows Friday's gym.
                     # Prime suspect is the standing knee-over-toes raise: repeated
                     # end-range joint loading, to failure, on a joint that is already
                     # restricted. That movement is OUT until this settles; Monday's seated
                     # calibration does not load the joint at end range, so it stands.
                     # Per the gate, repeat a cleared step rather than progress: 8 -> 5.
                     # DONE. Treadmill at the gym plus the cut-down non-calf gym session
                     # (G3, G5, G6, core, R1 isometrics). No calf raises, no G4.
                     "Sat": ("DONE: easy 5 km flat — CUT FROM 8 after left ankle joint "
                             "stiffness. Non-calf gym only: G3, G5, G6, R1. No standing "
                             "knee-over-toes raises  +R1", "easy", 5),
                     # DONE, ZERO PAIN, and at the FULL 12 — I argued for 9 on the grounds
                     # that 5 -> 12 the day after a joint reaction was too big a step. He
                     # took the 12 and it was clean. Longest run since the 27 Oct abort
                     # (1.61 km) and the sixth consecutive pain-free run. That dates
                     # Saturday's stiffness to Friday's gym work, not to the tendon
                     # progressing — the standing knee-over-toes raise is the culprit and
                     # stays out. Return-to-run ladder is complete: wk 17 runs as written.
                     # Test battery NOT recorded — knee-to-wall still outstanding, and it
                     # is the number the wks 18-20 ramp decision needs.
                     "Sun": ("DONE, ZERO PAIN: easy 12 km flat at the full planned "
                             "distance. Longest since the abort. Test battery not "
                             "recorded — knee-to-wall still owed  +R1",
                             "long", 12)},
                # Rebuild after the layoff. Quality comes back one session at a time:
                # wk 17 none, wk 18 one threshold, wk 19 threshold + a short MP block, wk 20
                # back to normal. Nothing with hills or sharp cornering until wk 19 — those
                # load the subtalar joint hardest. BJJ drills stay out until wk 19.
                17: {# CALIBRATION, moved here from wk 16 and redesigned. The standing
                     # knee-over-toes version bottoms out on his dorsiflexion, not his
                     # soleus — he physically cannot drop the heel below the step (6 Nov
                     # video). Seated removes the confound: knee flexed to 90 deg with the
                     # shin VERTICAL biases soleus without spending any ankle range.
                     # DONE 9 Nov and it worked, third time: 35 kg dumbbell on the thigh,
                     # 15 reps EACH leg at tempo, 2-3 in reserve on both. The number is a
                     # floor, not a 15RM - the setup caps out near 40 kg, so the true max
                     # was never reached and the percentage ladder is retired in favour of
                     # real kilos on a double progression. Equipment is now the limiter:
                     # wk 19 onward needs a barbell across the thighs or a leg press.
                     # LEFT ANKLE STIFF AFTERWARDS - second reaction in four days, both
                     # after loaded calf raises. See the load-ladder note: the common
                     # factor is the heel dropping below the forefoot, i.e. loaded
                     # end-range dorsiflexion, not the knee angle. Left side is now TOP
                     # HALF ONLY on G1 and G2.
                     "Mon": ("DONE: rest from running. GYM — G1 SEATED CALF CALIBRATION "
                             "landed: 35 kg × 15 EACH LEG at 3 s up / 3 s down, 2-3 reps in "
                             "reserve. No side-to-side difference. LEFT ANKLE STIFF AFTER — "
                             "left leg goes TOP-HALF-ONLY from here. Then G2-G6  +R1",
                             "rest", 0),
                     "Tue": ("Easy 8 km flat — first full week back, no quality at all. "
                             "Running has been clean for 6 runs; the reactions are coming "
                             "from the GYM, not the runs, so this stands", "easy", 8),
                     "Wed": ("Easy 7 km flat", "easy", 7),
                     "Thu": ("Easy 9 km flat — no hill sprints this block", "easy", 9),
                     "Fri": ("Recovery 5 km easy  +GYM G1-G6  +R1", "recovery", 5),
                     "Sat": ("Easy 7 km + 4×20s strides — first strides back, on the flat",
                             "easy", 7),
                     "Sun": ("Easy 10 km — rebuilding the long run from a low base", "long", 10)},
                # MECHANISM CORRECTED 9 Nov from the HealthFit FIT files. The onset was
                # NOT the 24 Oct hilly 7 km; it was the 22 Oct session, 2x5 km @ 3:54/3:55
                # on a FLAT route with no recorded ascent. The laps show why: ground
                # contact fell to 185-187 ms against 209-224 ms on his easy runs, and step
                # length rose to 1362 mm against ~1150. Short stance + long stride at speed
                # is peak Achilles force and peak loading rate, held for 10 km. Cadence was
                # never the problem (175-186 spm throughout, already high) and neither was
                # climbing. So SPEED EXPOSURE is the thing to stage carefully, and easy
                # volume is the cheap part: the 24 km on 26 Oct and the 19 km on 18 Oct both
                # ran at 212-224 ms stance, i.e. low loading rate, and were tolerated.
                # Week 18 therefore keeps its quality session in full. Short reps with
                # full recoveries are the lowest-exposure way back into speed - 4 km of
                # fast running in 1 km chunks, against the 10 km continuous block that
                # caused this.
                # EASY VOLUME RESTORED 9 Nov. It was briefly cut to 55, which was paying
                # twice for one risk: if easy running at 212-224 ms stance is what he
                # tolerated through 19 km and 24 km, then cutting it buys little and costs
                # the aerobic rebuild. 60 and 74 are both at or below his best week on
                # record (76.1, wk 9), so wks 18-19 reclaim ground rather than set records.
                # The speed cuts stand - that is where the risk actually lives.
                18: {"Mon": ("Rest from running  +GYM G1-G6  +R1", "rest", 0),
                     "Tue": ("Threshold: 4×1 km @ 3:50/km, 90s jog @ 6:00/km · w/u 3 km · "
                             "c/d 2 km — first quality since the injury, half the usual volume, "
                             "flat loop only. SHORT reps on purpose: 1 km chunks, not blocks "
                             "(reps 4.0 + jogs 1.0 + w/u 3.0 + c/d 2.0 = 10.0)", "quality", 10),
                     # Not run - bereavement, 18 Nov 2026. Kept in the week at zero rather
                     # than deleted: the day happened, and a plan that quietly renumbers
                     # around a missed session loses the only record that it was missed.
                     "Wed": ("No run — bereavement. The 6 recovery km are spread over Thu, Fri "
                             "and Sun  "
                             "+GYM G1-G6", "recovery", 0),
                     # MISSED WED, 18 Nov: bereavement. The 6 km are added back across the
                     # easy days - Thu +1, Fri +3, Sun +2 after he moved 2 km off Thursday,
                     # the day he was about to run, on to the long run on 19 Nov. They go on
                     # these three days because they are the only ones this week carrying
                     # nothing but easy running. Sat is a built session (race-shoe debut at
                     # stride pace) and Sun is the longest run since the injury, so neither
                     # absorbs stray volume without changing what it is testing. Note that
                     # this makes the week slightly HARDER than written, not equal to it:
                     # recovery km exist to flush 24 h after quality, and moving them onto
                     # easy days converts them into aerobic load. That is the trade he asked
                     # for, and it is cheap at this pace - but if the left post-tib has
                     # anything to say on Thu, these two days go straight back to 11 and 10
                     # and the 6 km are gone for good. A missed recovery run is the one
                     # session in the plan that costs nothing to skip.
                     "Thu": ("Easy 12 km — 11 as written plus 1 of Wednesday's missed recovery "
                             "km. All of it at easy pace or slower; if it starts feeling like "
                             "a session, finish at 11 and let the rest go", "easy", 12),
                     "Fri": ("Easy 13 km — 10 as written plus 3 of Wednesday's missed recovery "
                             "km  +GYM G1-G6  +R1", "easy", 13),
                     "Sat": ("Easy 8 km + 6×20s strides, all in trainers — the Metaspeeds "
                             "now land Sat 28 Nov, so the debut moves to that day. Run the "
                             "strides properly anyway: they are the first fast running since "
                             "the injury and they matter on their own", "easy", 8),
                     # 15 -> 17: 2 km moved off Thursday, his call, 19 Nov. It smooths the step
                     # into wk 19's 20 km (17 -> 20 beats 15 -> 20) and the km were loose to
                     # begin with. He also asked to run this in the Metaspeeds as a dress
                     # rehearsal. Declined, and the reason is written into the session so it
                     # answers itself: a plated racer at 5:35-6:05/km is the wrong tool at the
                     # wrong speed, this would be its first wear, and the dress rehearsal he
                     # is describing already exists - wk 29, 35 km with the last 12 at MP, in
                     # the racer, four weeks out. The racer ramp is 1 km of strides (Sat) ->
                     # 6 km of threshold reps (wk 19 Tue) -> Sevilla Half all-out (wk 21) ->
                     # Malaga 10K (wk 26) -> that rehearsal -> Tokyo. Every step is at or near
                     # race pace, which is the only pace the shoe tells the truth at.
                     "Sun": ("Long 17 km easy — GT-2000, NOT the racer: a plated shoe at "
                             "5:35-6:05/km teaches you nothing it will do at 3:59, and this "
                             "is the longest run since the injury. The racer's long-run dress "
                             "rehearsal is wk 29 — 35 km, last 12 at MP. One new variable at "
                             "a time", "long", 17)},
                19: {"Mon": ("Rest from running · BJJ drills/technical, no live rounds  "
                             "+S&C (easy-day session) — BJJ returns here if the ankle has been "
                             "clean for three weeks", "rest", 0),
                     # As written this week asked for 12.5 km of running faster than 4:10
                     # across two sessions, three weeks after a 10 km fast block put him
                     # out for three. Cut to 9 km of fast work: 4x1.5 km instead of 5, and
                     # the first MP block is 3 km, not 5. The 20 km Sunday is UNTOUCHED -
                     # slow long runs are not what hurt him and the aerobic rebuild needs
                     # it. Week total HELD at 74: the 3 km taken off the quality days
                     # goes back onto the easy days rather than out of the week.
                     "Tue": ("Threshold: 4×1.5 km @ 3:50/km, 75s jog @ 6:00/km — CUT FROM 5×1.5 "
                             "and 3:48. In trainers: the racer does not arrive until Saturday", "quality", 11),
                     "Wed": ("Recovery 8 km easy — 5:35-6:05/km, 24 h after quality  +GYM G1-G6", "recovery", 8),
                     # SWAPPED THU/FRI, his call, 26 Nov: drinks on Wednesday night. The
                     # easy day comes forward and the MP session goes back 24 h, which costs
                     # the week nothing - alcohol the night before is a bad pairing with
                     # marathon-pace work in particular (higher HR for the same pace, worse
                     # thermoregulation) and barely touches an easy run. The BJJ moved with
                     # the easy running, not with the date: it sits on an easy day by design,
                     # and stacking drills onto the first MP session back is exactly the kind
                     # of load this week was cut to avoid.
                     "Thu": ("Easy 12 km — SWAPPED with Friday's session  +BJJ (drills only — "
                             "no live rounds)", "easy", 12),
                     "Fri": ("Medium-long 13 km w/ middle 3 km @ MP — SWAPPED from Thursday. "
                             "First marathon-pace work back, CUT FROM 5 km. Continuous fast "
                             "blocks are the shape that injured him, so this one stays tiny. "
                             "Judge the MP block on effort, not the watch: if 3:59/km is "
                             "costing more than it did on Tuesday's reps, run the 3 km at "
                             "4:10 and take the win", "quality", 13),
                     # FOOTBALL instead, 28 Nov - third Saturday in a row. Substituted, so
                     # the 10 km leaves the week's runnable total rather than reading as
                     # missed. It also took the racer debut with it, which was the day's
                     # other job: the first wear moves to wk 20 Tue, per the fallback this
                     # text already carried. The shoes arrived the same day either way.
                     "Sat": ("Easy 10 km + strides — REPLACED BY A FOOTBALL MATCH, 8-10 km "
                             "by his own estimate. The race-shoe debut it was carrying moves "
                             "to Tuesday's warm-up", "easy", 10),
                     "Sun": ("Long 20 km easy", "long", 20)},
                # Week 20 was the single riskiest week in the plan: Thursday asked for
                # 3x4 km @ MP, i.e. 12 km of marathon-pace running, MORE than the 10 km
                # that injured him, in the same week as a 6x1000 VO2 session. Now 9 km of
                # MP in 3 km blocks and 5x1000.
                # Volume lands at 80 - not the original 85, and not the 76 it was briefly
                # cut to. 85 would be a 12% lifetime high the week before the Sevilla
                # Half, five weeks out of a layoff, with the left ankle still 2.5 cm down
                # on the right: too many ands at once. 80 is a +4 km high over wk 9's
                # 76.1, which is an ordinary progression, and it keeps the robustness
                # argument intact.
                20: {"Mon": ("Rest from running · BJJ drills/technical, no live rounds  "
                             "+GYM G1-G6  +R1", "rest", 0),
                     # 3:26 was cut to 3:33 on 1 Dec and RESTORED the same morning at his
                     # request - "I'll try and if i miss we'll see". The cut is kept here
                     # because the reasoning still stands and will be needed either way:
                     # the fastest running in the data since 20 Oct is 3:45/km, so 3:26 is a
                     # 19 s/km jump with no step in between - the strides meant to bridge it
                     # went to the bereavement week and the football Saturdays of 21 and 28
                     # Nov. 3:26 is also I-pace for VDOT 58, the fitness 2:48 requires, while
                     # his measured 54.8 gives 3:34. On 20 Oct, off 76 km and WITH fast
                     # running in his legs, he was given 3:28, ran 3:24/3:29/3:29/3:33/3:30
                     # and reported maximal RPE. So this session now tests the prescription
                     # as much as the runner, and a miss is data about the former.
                     # RESULT, 1 Dec: he hit it, and not narrowly. 3:26 / 3:25 / 3:28 /
                     # 3:27 / 3:27 - all five reps, 3 s of spread, no fade, against
                     # 20 Oct's 3:24 / 3:29 / 3:29 / 3:33 / 3:30 which faded 9 s. HR per
                     # rep 169.4 / 171.8 / 172.5 / 172.4 / 171.5, i.e. FLAT from rep 2,
                     # 83% HRR average and maxima 178-183 that only brush Z5. So this was
                     # not a maximal effort and my cut was simply wrong - the VDOT 54.8
                     # anchor (3:34 I-pace) is stale, and the 'nothing faster than 3:45
                     # since 20 Oct' argument measured the plan's gaps, not his legs. One
                     # honest asterisk: the recovery jogs slid 5:49 -> 6:09 -> 6:38 ->
                     # 6:58 -> 6:52 against a prescribed 6:00, so part of the even
                     # splits was bought with longer recoveries. Right call, worth
                     # knowing. Treat 3:26 as a real I-pace from here; the VO2 sessions
                     # in wks 22 and 27 should be written off this, not off 54.8.
                     "Tue": ("VO2: 5×1000 m @ 3:26/km, 2:30 jog @ 6:00/km — CUT FROM 6 reps. "
                             "3:26 RESTORED at his request, 1 Dec, after I cut it to 3:33: he "
                             "wants to attempt it. Two things stand regardless. ADD 4×20s "
                             "strides at the end of the warm-up — six weeks without a fast "
                             "step means rep 1 should not be the first one, and that is about "
                             "the tendon, not the pace. And STOP AT THREE REPS if rep 3 comes "
                             "in slower than rep 2 or the ankle says anything at all: three "
                             "good reps six weeks after the injury is a result, four plus a "
                             "limp is not. Pace discipline on rep 1 — opening at 3:22 to bank "
                             "time is how 20 Oct ended up fading. Mach X3, no racer: his call, "
                             "30 Nov", "quality", 13),
                     "Wed": ("Recovery 8 km easy — 5:35-6:05/km, 24 h after quality  +GYM G1-G6", "recovery", 8),
                     "Thu": ("MP tempo: 3×3 km @ MP, 2 min float @ 4:28/km — CUT FROM 3×4 km. "
                             "9 km of MP, still under the 10 km block that caused the injury. "
                             "RACE SHOE: the 9 km of reps only, warm-up, floats and cool-down "
                             "in trainers. First real test of the Metaspeeds at speed, and at "
                             "3:59 it is the exact pace they will run at Sevilla and Tokyo — "
                             "FIRST EVER WEAR OF THE RACER — his call, 30 Nov, after the "
                             "bed-in strides came off both Tuesday and Wednesday. So carry the "
                             "Mach X3 and change back at the first hint of a hotspot or the "
                             "heel collar catching the achilles: one abandoned rep ten days "
                             "out costs nothing, a raw achilles on 13 Dec costs the half. Reps "
                             "AND floats in the racer, not reps only as first written — five "
                             "shoe changes inside a 2-minute float was never going to happen, "
                             "and it puts wear at ~10.2 km rather than 9. FULL RACE KIT TOO: "
                             "singlet, Asics arm sleeves, half tights. Not a detail — the "
                             "sleeves and the singlet are both new, and without this they "
                             "would debut at Sevilla alongside the shoes. 9 km at MP is long "
                             "enough to find a seam, and ten days is long enough to fix one. "
                             "Check three places afterwards: the sleeve hem against the "
                             "bicep, the gap where the singlet armhole meets the sleeve, and "
                             "the inner seam of the tights. AND "
                             "ONE GEL, around 25 min, i.e. just before rep 2. The session is "
                             "only ~70 min so it needs no fuel — the point is that carbs you "
                             "handle at easy pace come back up at MP, and this is the first MP "
                             "running of the block with anything in the stomach", "quality", 14.3),
                     "Fri": ("Easy 9.7 km  +BJJ (drills only — no live rounds)  +GYM G1-G6  +R1", "easy", 9.7),
                     "Sat": ("Easy 7 km + strides", "easy", 7),
                     "Sun": ("28 km easy — steady week, race is next Sunday. FULL FUELLING "
                             "REHEARSAL, and the longest run of the block so far: ~2:25, which "
                             "is the first session long enough to test rate rather than "
                             "tolerance. Target 60 g carb/hr — a feed every 25 min from 40 "
                             "min, four or five in total. BUT THE FIRST GEL IS NOW ALSO THE "
                             "TOLERANCE TEST — he skipped Thursday's, so nothing has been in "
                             "his stomach while running this block. So do not open on the full "
                             "schedule blind: take gel 1 at 40 min and give it 15 min. If it "
                             "sits, carry on every 25 min as planned. If it does not, stop "
                             "there - one gel that came back up is a finding worth having, and "
                             "far better found here than at Tokyo. Write down what went in and "
                             "when. CORRECTED 12 Dec - MOST OF THIS CAUTION WAS UNNECESSARY AND IT WAS MY "
                             "ERROR, not his non-compliance. He took SIS gels every 40 min "
                             "THROUGH HIS MARATHON (Zaragoza, 3:25:34) with no GI issue at "
                             "all. Gels at marathon pace are not untested; they are proven "
                             "over 3.5 h at 4:52/km. Two things remain genuinely open and "
                             "they are both about RATE, not tolerance. (a) Every 40 min at "
                             "22 g a sachet is only ~33 g carb/hr, half of the 60-90 g/hr "
                             "that 2:48 wants, so the untested thing is the HIGHER RATE, not "
                             "the gel. (b) 2:48 pace is 3:59/km against Zaragoza's 4:52, and "
                             "gut blood flow falls with intensity, so tolerance at 60+ g/hr "
                             "AT 3:59 is the real question. wk 25 Sun (32 km, last 10 at MP) "
                             "and wk 29 Sun (35 km, last 12 at MP) now exist to test RATE at "
                             "MP, not to find out whether he can keep a gel down",
                             "long", 28)},
                26: {"Wed": ("Easy 20.3 km — no strides, 24 h after quality  (double: split AM/PM). The one week Wednesday is NOT the recovery day: Thursday carries the long run so Sunday's race is run fresh, which leaves nowhere else for this volume", "easy", 20.3),
                     "Thu": ("Medium-long 26 km easy — the week's long run, moved off the "
                             "weekend so Sunday's race is run on fresh legs", "long", 26),
                     "Fri": ("Recovery 12 km easy  +S&C (easy-day session)", "recovery", 12),
                     "Sat": ("Easy 8 km + 4×100 m strides — race primer, nothing more", "easy", 8),
                     "Sun": ("10K RACE — Salida del Sol, Málaga (flat seafront, ~8,000 runners, "
                             "~45 min away) · w/u 2 km · c/d 2 km. A real field is worth 20–40s "
                             "over a solo TT, which is why this replaces the time trial. "
                             "DATE UNCONFIRMED — the 2026 edition ran Sun 18 Jan; check the "
                             "organiser in November and tell me if it lands elsewhere. "
                             "TWO JOBS BEYOND THE TIME, both added 15 Dec. (1) RACE IT, do not "
                             "tempo it. Every all-out effort he owns closed with its fastest "
                             "kilometre - the 5K on 3 Oct, the 10K on 17 Oct and the mock half "
                             "on 14 Dec - so every conversion built off them is a floor. This "
                             "is where he goes to the well once, and the last 2 km of a maximal "
                             "10K in cool air on a strap also hands over a true HRmax for free, "
                             "which retires the 195-or-197 question. (2) THE BREAKFAST TEST: "
                             "eat exactly what Tokyo will get, at exactly the Tokyo gap of 3 h "
                             "before the gun, not the 57 min of 14 Dec, with one caffeinated "
                             "gel 15 min out and nothing during. The single measurement is "
                             "whether the stomach is quiet at km 8", "race", 14)},
                21: {"Tue": ("Pre-race sharpener: 4×1 km @ 3:50/km, 90s jog @ 6:00/km  +light S&C — "
                            "half the usual threshold volume, five days out. RACE SHOE: the 4 km "
                            "of reps only. Third and last outing before Sevilla, and it now has "
                            "a specific job. The 3 Dec first wear raised two problems. CORRECTED "
                            "4 Dec after he clarified: the instep soreness is PLANTAR, not on "
                            "top - the sidewall of the shoe digging up into the arch from "
                            "underneath, on BOTH sides of BOTH feet. That is not lace pressure "
                            "and lacing will not fix it; it is his foot spreading wider at "
                            "midfoot than the Metaspeed platform, which is deliberately scooped "
                            "narrow there to save weight, so the foam rim and the plate edge "
                            "press up into the arch on both sides. Two things follow. First, it "
                            "gets WORSE with duration, because feet swell over an hour of hard "
                            "running - 55 min on 3 Dec is not evidence for 82 min plus a warm-up. "
                            "Second, the MEDIAL rim sits over the navicular, which is where the "
                            "post-tib inserts, so on the left foot this is not purely a comfort "
                            "question. The one real intervention is to RAISE THE FOOT off the "
                            "rim: swap the very thin stock sockliner for a slightly thicker flat "
                            "insole, a few mm, plus a marginally thicker sock. Note this FIGHTS "
                            "the second problem - blistering on TOP of the left toes, a vertical "
                            "rub - because raising the foot pushes the toes further into the "
                            "upper. If both cannot be solved at once the shoe does not fit, and "
                            "that is the finding. DEFAULT IS NOW TO RACE IN SOMETHING ELSE, not "
                            "to race in these: Tuesday has to EARN the Metaspeeds back over 4 km "
                            "with the insole raised, rather than rule them out. Fallback is the "
                            "MACH X 3 (281 km, plated, well broken in, plenty of life) ahead of "
                            "the EVO SL (522 km and retiring after Sevilla, so its foam is at "
                            "the end). CORRECTED 8 Dec: I told him 20-30 s for that switch and it is "
                            "really 49-74 s - a full carbon racer against a plated supertrainer "
                            "is 1-1.5% of economy, which over 1:22:00 is most of a pacing band. "
                            "A plantar hot spot over "
                            "the post-tib insertion at 15 km costs more than that and can cost "
                            "the next fortnight. RESULT, 8 Dec: THREE reps not four, at 3:47 / 3:46 / 3:51 against a 3:50 target - faster than asked on a session meant to be half volume - and he was on the phone through the last one. (1) THE STRAP WORKED: mean delta-HR 0.769/s, 52.2% flat, MORE variable than 3 Dec's confirmed strap, so the Sevilla HR checkpoint is live again. But it failed outright two days earlier, so it is INTERMITTENT: new battery and wet electrodes before Saturday, and the RPE fallback stays in the race note. (2) HR FELL ACROSS THE REPS - ends 164.3 / 160.7 / 158.8, i.e. 77.4 / 74.9 / 73.7% HRR, the opposite of drift, at 11 s/km faster than 3 Dec. Do not over-read it: 230 s reps do not equilibrate. The honest like-for-like is the first 230 s of 3 Dec rep 3 at 163.3 (3:59) against 154.9 today (3:51) - 8 s/km faster for 8 bpm less, which is real, but is also taper, a rest day and rehydration after Sunday's 3.2% deficit. (3) Rep 1 opened at 144.4 and rose +19.9 AGAIN, off a 4.5 km warm-up at 4:53 - the third session running with that signature, so the lengthened race warm-up is right and wants running with intent, not jogging. (4) SHOE: HE IS RACING IN THEM - this paragraph's earlier default was reversed later the same day. No residual soreness whatsoever after the reps, where 3 Dec left a sore spot the following day, and that contrast is what separates compression from tissue damage. The race-day note carries the reasoning and the abort rule", "quality", 11),
                     "Wed": ("Recovery 6 km easy — 5:35-6:05/km, 24 h after the sharpener", "recovery", 6),
                     "Thu": ("Easy 15 km — no medium-long this week, Sunday is the session. LENGTHENED from 13 km on 10 Dec to recover part of the missed Wednesday recovery run. The 2 km is only free if the pace is genuinely easy: his prescribed band is 5:35-6:05 and he has been running long runs at 5:13 because 5:13 feels easy. Four days out, 15 km at 4:55 costs more than the missed 6 km ever could", "easy", 15),
                     "Fri": ("Easy 9 km — two days out, descending into the race  "
                             "+light S&C (race week)", "easy", 9),
                     "Sat": ("Shakeout: easy 6 km + 4×100 m strides at race pace. MACH X 3, not the Clifton. He is racing in the Metaspeeds, so this is the CONTINGENCY outing: four strides in the Mach X3 keeps it a live option if anything about the arch has changed. Do not put the Metaspeeds on - they have had their three outings and a fourth easy one teaches nothing. RUN A DAY LATE, ON SUN 13 DEC (6.41 km at 5:19) - he confirmed on 15 Dec that Sunday was THIS session shifted, not a second one. An earlier version of this plan carried a shakeout on both days, which double-counted 6 km; Sunday is now rest and this is the only shakeout of the week", "easy", 6),
                     "Sun": ("MOCK HALF MARATHON, SOLO, ON THE PASEO - RUN A DAY LATE, ON MON 14 DEC. The session is dated here because this is the day it was prescribed for; he did not run on the Sunday morning and took it on the Monday instead, exactly as Saturday’s shakeout slid to the Sunday. Corrected on 15 Dec: an earlier version moved the session into wk 22 as a Monday race, which wrongly took 27.5 km out of this week and put a race into a week that is supposed to be quality-free. replaces Sevilla, which was not run, and lands on what this week had as a rest day. 21.1 km all-out at 3:53/km; w/u 3 km with the last 800 m at ~4:10 then 4×100 m strides, c/d 3 km. The long warm-up is not optional: rep 1 has opened 20-27 bpm below where it settles in three consecutive sessions, so the first 3 km will feel awful and the risk is that he reads that as over-cooking and bails on a pace he can hold. WATER CREW: one person at 7 km, who on an out-and-back gets passed twice (7.0 km at 27:11 and 14.1 km at 54:45), and one at the turn at 10.55 km (40:58). Squeeze bottles, caps off, arm extended, pre-measured so the volume drunk is known. SOLO COSTS 1-2% - no field, nobody to tow him through 12-16 km, no start-line adrenaline - so 1:23:30 on the watch is ~1:22:00 raced, and the conversion has to happen before the number is judged. The solo failure mode is NOT going out hot, it is the quiet drift from 8-15 km with nobody to sit behind; that is the stretch to defend. FUEL, settled 13 Dec: TWO gels, pre-start and 41 min, not three. His gels turn out to be 40 g carb and 100 mg caffeine each, not the 22 g isotonic ones this plan assumed all block, so two is 80 g at ~57 g/hr plus 200 mg caffeine - already inside the 60-90 g/hr band Tokyo needs. Three would be 120 g at 86 g/hr and 300 mg of caffeine, both at the ceiling of useful and neither ever tested on him: two new variables on the one run that is supposed to produce an interpretable number. Save 86 g/hr for Sunday's 30 km, where a bad outcome costs nothing. THE HR CHECKPOINT MOVES UP 3 BEATS - 176 or under means wind to 3:51-3:52 from 10 km, 177-179 hold, 180 or over ease to 3:58 - because 100 mg of caffeine lifts HR 3-7 bpm at a given effort and the pre-start gel peaks right around 5 km. Uncorrected he could read 178 while genuinely at 173 and throttle back for no reason, which is the one error that wastes the whole run. The shift is an estimate stacked on a strap that failed outright on 6 Dec, so today breathing is the primary cue and HR is the tiebreaker. WEIGH NAKED BOTH ENDS, log the exact volume drunk and write temperature and humidity down by hand: this is the first hard effort of the entire block in cool air, which is the one empty cell in the sweat table, and with a crew handing him measured bottles it is the first time intake will be known exactly. RESULT, 14 Dec: run, and the legs were never the limiter - he came back saying there was more in them. A side stitch arrived with the first fluid at 7 km, held to the line and was by his own word debilitating; gel 2 never went in because the water was already making him gag. The pacing question therefore came back positive and two new ones opened in its place: he cannot currently drink at marathon pace, and 57 g/hr is still untested. Breakfast was 07:45, about 90 min before the gun, which is too close for bread, and this brief is partly to blame - it said pre-measure the bottles so the volume would be KNOWN and never said what the volume should BE. 300 ml in one go at 3:53/km was always too much. 150 ml is the cap from here. THE NUMBERS: 1:22:29 for the half (21.14 km in 82:40, normalised), 3:54/km, HR 171 avg and 184 max on a strap that was working - 0.640 mean beat-to-beat change with 47% flat samples is the strap signature, not the wrist. Km 3-11 came in 3:51, 3:50, 3:52, 3:52, 3:50, 3:53, 3:52, 3:53, 3:51: nine kilometres inside a four-second band, solo. The stitch cost 50-55 s in total across km 12-21, a third of it in the single 4:07 at km 17 - far less than it felt. He closed in 3:47 at 180 bpm, and 171 against a max of 197 is 87% where an emptied half is 88-92%, so the reserve he reported was real and worth perhaps 60-90 s. Solo-adjusted that is a raced 1:21:30 and a marathon of 2:50-2:51; stitch-free it is 2:47:55. HE IS IN 2:48 SHAPE ALMOST TO THE SECOND, which is the plan vindicated, and he is NOT in 2:45 shape - that needs a raced 1:19:10, two minutes twenty faster, which is not a gap one better day closes. Hold the target through wk 25 and revisit after the wk 29 dress rehearsal. One correction to the record: the gun was 08:42 and breakfast 07:45, so the gap was 57 min, not the 90 min first assumed - worse than thought and the main driver of the stitch. SWEAT: 69.5 -> 67.8 kg naked, but the pre-weigh was taken BEFORE a pee and a small bowel movement, so 0.25-0.5 kg of it was never fluid; with 300 ml drunk that is 0.87-1.03 L/hr and a finish about 1.95% down. Void before weighing from now on", "race", 27.5)},
                22: {"Mon": ("Rest - back to a rest day. The mock half BELONGS TO WK 21 SUNDAY and was simply run a day late; he corrected this on 15 Dec, after an earlier version of the plan relocated the session itself into this week rather than recording it as shifted. Monday has carried no running all block and still does", "rest", 0),
                     "Tue": ("REST - HE TOOK IT, AND HE WAS RIGHT TO. This was a recovery 6 km 24 h after the mock half; he rested instead and told me on 16 Dec. Deleted, not moved: 6 km of recovery jogging has no training value worth chasing, and the day after an all-out half with a ten-kilometre stitch is exactly where an easy day should become a rest day. The 6 km is NOT redistributed - the week drops from 80 to 74 km and absorbs the loss, which is the honest response to a week that already carried a 27.5 km race on the Monday. For the record this slot originally held 5×1000 m at 3:26 (VO2), deleted on 13 Dec for the same reason. The week now has no quality and one fewer run: the half behind it and the 30 km on Sunday are the two hard days, and everything between them is absorption", "rest", 0),
                     "Wed": ("Easy 13 km - 48 h after the mock half, genuinely easy. LENGTHENED FROM 10 KM on 16 Dec: he asked for a 100 km week, and with the half’s 23.16 km falling on Monday the calendar week was already projecting 97.16, so the whole ask is 2.84 km. IT GOES HERE AND NOWHERE ELSE - today is the day furthest from Sunday, which protects both Saturday (the day before the rehearsal) and the 30 km itself. Note what the arithmetic really says: the week became a 97 km week when the half moved to Monday, because the plan books that 23.16 km to wk 21. The decision was made then; this is a 3% addition to it", "easy", 13),
                     "Fri": ("Easy 10 km + 6×20s strides - cut from 15 km; the race added 27.5 km to a week that had budgeted a rest day", "easy", 10),
                     "Sat": ("Easy 8 km - cut from 12.2 km to keep Sunday's 30 km intact", "easy", 8)},
                # Wk 23, rewritten on Tue 22 Dec at his request (an earlier same-day version
                # rotated Tue-Fri). Today's easy 11 km moves to Friday and today rests; the
                # 7 km recovery run is dropped and its km spread over the week so the total
                # stays at 76: +3 on Wednesday's medium-long, +2 Friday, +2 Saturday. Sunday's
                # 20 km is untouched. The threshold and the MP medium-long fall on consecutive
                # days (Wed then Thu after the 23 Dec swap) - his call, flagged when it was made.
                23: {"Tue": ("Rest - today's easy 11 km moved to Friday (asked for on 22 Dec)", "rest", 0),
                     # SWAPPED on Wed 23 Dec: he ran the threshold today instead, into a
                     # 33 km/h wind, through traffic and over hills, and it felt very hard.
                     # Pace is not a fair read of fitness off a day like that - judge it on effort.
                     "Wed": ("Threshold: 4×2 km @ 3:50/km, 90s jog @ 6:00/km · w/u 3.5 km · jogs 1.0 km · c/d 1.2 km - RUN TODAY, a day early, swapped with Thursday's medium-long. 33 km/h wind, traffic and hills made it feel very hard, so the splits say more about the conditions than the fitness", "quality", 13.7),
                     "Thu": ("Medium-long 19 km w/ middle 8 km @ MP - swapped here from Wednesday, 24 h after the threshold. Lengthened from 16 km with 3 km of the dropped recovery run; the extra 3 km is easy, before or after the MP block. If the legs are still heavy from yesterday, run the MP block at the slow end or cut it to 6 km and run the rest easy", "quality", 19),
                     "Fri": ("Easy 13 km - Tuesday's 11 km moved here, plus 2 km of the dropped recovery run  +BJJ (drills only — no live rounds)", "easy", 13),
                     "Sat": ("Easy 10.3 km + strides - 8.3 km plus 2 km of the dropped recovery run", "easy", 10.3)},
                30: {"Tue": ("Easy 15 km + 6×20s strides — Thursday's test is the week's "
                            "priority; arriving at it with 9 km of threshold in the legs "
                            "would measure your Tuesday, not your fitness", "easy", 15)},
                33: {"Tue": ("Easy 10 km + 4×100 m strides", "easy", 10),
                     "Wed": ("Easy 8 km — last real run, stay relaxed", "easy", 8),
                     "Thu": ("Easy 6 km + 4×100 m strides", "easy", 6)},
                12: {"Tue": ("Rest — couldn't run today", "rest", 0),
                     "Wed": ("Easy 18 km — Tuesday's session shifted; keep it genuinely easy, "
                             "HR under 153, so Thursday's tempo isn't compromised", "easy", 18),
                     "Thu": ("Tempo: 6 km continuous @ 3:58/km + w/u & c/d  "
                             "+S&C (hard-day session)", "quality", 13)},
                11: {"Thu": ("Recovery 6 km easy — feeling rough, so the 5K test moves to "
                             "the weekend  +S&C (easy-day session)", "recovery", 6),
                     "Fri": ("Rest — the 5K test moved on again, to Saturday morning", "rest", 0),
                     # Run 3 Oct: 2.07 km w/u, 5.02 km in 18:22 (watch 5K split 18:15), 0.69
                     # km c/d. Point-to-point and net downhill: altitude 279.2 m -> 218.6 m,
                     # so -60.6 m over 5.03 km = -1.21% average grade. Strava's GAP for the
                     # effort is 3:41/km = 18:25 for 5 km, i.e. the descent was worth only
                     # ~1 s/km. (I first applied Minetti's metabolic-cost curve directly to
                     # pace and got 19:10-19:30 — wrong: braking forces mean you cannot
                     # convert the full metabolic saving of a downhill into speed. Strava's
                     # GAP is empirically fitted and is the right tool here.) VDOT ~54.8.
                     "Sat": ("5K TIME TRIAL — 18:22 for 5.02 km (GAP 3:41/km = 18:25 flat). "
                             "A PR by ~57s. HR 176 avg / 183 max", "tt", 8)},
                9: {"Thu": ("Recovery 9 km easy (half of Saturday's run moved here)  "
                            "+S&C (easy-day session)", "recovery", 9),
                    "Fri": ("Hill strides: easy 13 km + 8×15s hill sprints "
                            "(half of Saturday's run moved here)", "easy", 13),
                    "Sat": ("Rest — Saturday's 6 km split across Thursday and Friday",
                            "rest", 0)},
                8: {"Thu": ("Rest — Thursday's run moved to Friday (no time)", "rest", 0),
                    "Fri": ("Easy 15 km + 6×20s strides (Thu + Fri combined)  "
                            "+S&C (easy-day session)", "easy", 15)},
                10: {"Mon": ("Easy 8 km + 6×20s strides (TT primer)", "easy", 8),
                     "Tue": ("Easy 7 km — genuinely easy, Z1 (130–140 bpm). Moving house + bad "
                             "sleep, so the 5K test moves to Tue 29th rather than being wasted", "easy", 7),
                     "Wed": ("Long slow 22 km — new longest run ever. Cap HR at 155 and let "
                             "pace be whatever that needs (evening ~5:05–5:15, daytime heat "
                             "5:30+). Conversational throughout or you're doing it wrong. "
                             "Fuel it: 750 ml with 45 g sugar + ¼ tsp salt, sipped from 40 min. "
                             "If the house move has left you wrecked, 16–18 km still counts", "long", 22),
                     "Thu": ("Rest — no time before the flight; the 8 km moves to Sunday", "rest", 0),
                     "Sun": ("Easy 18 km — evening, back from Ibiza (10 km + Thursday's 8). "
                             "Genuinely easy, HR under 150. Three days off running means the legs "
                             "will be fine; sleep and alcohol are the limiter. Bail to 12 km without "
                             "hesitation if Ibiza took more than expected — Thursday's 5K test is "
                             "worth far more than these 6 km", "easy", 18)}}
# Weeks cut to only the listed days; every other day becomes rest. Distinct from OFF_WEEKS,
# which writes off a whole week — here the surviving sessions are the point of the week.
KEEP_ONLY = {10: ("Mon", "Tue", "Wed", "Thu", "Sun")}
KEEP_ONLY_WHY = {10: "Ibiza"}
# Long runs set by hand for a given week, overriding the LR array. The week's volume moves
# by the same delta so the midweek days keep their own distances instead of being squeezed
# to pay for a longer Sunday. Wk 8: half-marathon long run, run on request — note this is
# a 51% jump on the 14 km actually run the week before, and longer than every long run
# scheduled up to Wk 12.
LR_OVERRIDE = {8: 21.1}
# Weekly volume set by hand, overriding VOL. Wk 11 is the week back from Ibiza: the array
# had 66 km, which is a doubling on the 31 km week before it and triple the ~22 km/wk
# actually being run through late Aug/early Sep. Trimmed to 52 with the 20 km long run
# kept intact — the long run is the part worth protecting, so the midweek days absorb
# the cut.
# Wk 21 was 80 km with a 7.5 km threshold session on the Tuesday and a 16 km
# medium-long on the Thursday, five and three days before Sevilla. Sevilla is the
# first hard effort of the whole block run in cool air, so it is the most
# informative day in the plan — worth more than the session it costs to protect it.
# Cut to 68, all of it from the five days before the race; the race itself and the
# Sunday distance are untouched. See DAY_OVERRIDE[21].
# Wks 18-20 restaged 9 Nov: the SPEED is cut, the mileage is not. The ramp runs
# 35 -> 46 -> 60 -> 74 -> 80, against 35 -> 46 -> 60 -> 74 -> 85 originally. Only
# wk 20 moves on volume, and only because 85 would be a 12% lifetime high.
VOL_OVERRIDE = {9: 57, 11: 57, 12: 63, 13: 69, 16: 33, 20: 80, 21: 74.5, 22: 77, 26: 95}

# Trip bookings that have a real deadline, pinned to the day you have to act. The
# itinerary itself lives in plan/trip.py; these are only the things that are gone if you
# miss the date. Rendered under the day's session, never above it — the run is still the
# point of the page.
# ---- SIX STAR MAJORS. Asked for on 18 Nov 2026: the ultimate goal is the six star
# medal, with reminders for each ballot and a plan to run two a year.
#
# The finding that reshapes the whole thing: AT 2:48 HE BARELY NEEDS THE LOTTERIES.
# BERLIN TOO, confirmed 18 Nov 2026: sub-2:45 for men to 44, on a time run within the
# previous two years with proof at registration. So there is no lottery anywhere in the
# six. 2:45 is three minutes past the Tokyo goal, which makes it a 2028 project rather
# than a March one - but it is a target, not a coin toss, and that is the difference.
# Chicago guarantees entry at 2:50 for men 16-34, New York takes 2:53 fastest-first, and
# Boston is qualifier-only anyway. Three of the six are bought with a time he is already
# training for, which makes Tokyo on 7 Mar 2027 not just star one but the entry ticket to
# stars two and three. The ballots only matter for Berlin and London.
#
# Two cautions that are easy to get wrong and expensive to discover late:
#   - LONDON, updated 18 Nov 2026: he says he CAN claim UK Good For Age, so the residency
#     block I flagged does not apply and GFA is open to him at sub-2:52 (M18-39). That
#     turns London from the race deciding whether this finishes in 2029 or 2031 into an
#     ordinary time qualifier, and leaves BERLIN as the only genuine lottery in the six.
#     The cost is a deadline: London's entries, ballot and GFA alike, open in the week of
#     the CURRENT year's race, so the 2028 window opens ~late Apr 2027 - about seven weeks
#     after Tokyo, open for about a week. Miss it and London slips a year. It is also the
#     one qualification a May/June backup marathon CANNOT rescue, because the application
#     closes before such a race would be run. See MAJORS_BACKUP.
#   - QUALIFYING WINDOWS ARE DATED, and they close roughly a year before the race. A time
#     run at Tokyo in March 2027 MISSES New York's 2027 window (calendar 2026) and misses
#     Chicago 2027 as well. Same time, different race, different answer — which is why the
#     window column below exists at all.
#
# CORRECTED 18 Nov 2026. I first wrote that Tokyo would qualify him for Chicago 2027 "with
# six months to spare", off an aggregator that gave the qualifying window as running to
# Sep 2027. It is wrong twice over: Chicago's 2027 applications CLOSED at 2 p.m. on 29 Oct
# 2026, three weeks before he asked, and the time has to be in hand WHEN YOU APPLY - you
# cannot apply now against a race you will run in March. Chicago is therefore a 2028
# target, applying ~Oct 2027 with the Tokyo time, which does work and is guaranteed.
# The knock-on is that 2027 holds exactly one Major, and Six Star lands in 2030 rather
# than 2029. Check the organiser's own page, not an aggregator, before trusting any date
# in this block.
#
# Figures checked 18 Nov 2026 against the race organisers' published standards. They move
# every year; re-check before acting rather than trusting this table in 2029.
MAJORS_INTRO = (
    "Six Star is six specific races - Tokyo, Boston, London, Berlin, Chicago, New York. "
    "Sydney joined the Majors in 2025 and Cape Town joins in 2027, but Abbott have "
    "confirmed the Six Star medal still covers only the original six; the new ones count "
    "towards a future Nine Star. So the target does not move. "
    "Tokyo on 7 Mar 2027 is star one, and if it goes to plan it is the qualifying run for "
    "three more, because a 2:48 clears Chicago, Boston and London Good For Age outright. "
    "With UK residency for GFA, and with Berlin qualifiable at sub-2:45 on a time run "
    "within the previous two years, THERE IS NO RACE OF THE SIX YOU CANNOT BUY WITH A "
    "TIME. Not one of them has to be left to a lottery. What stands between you and the "
    "medal is 2:45 somewhere in the next two years, and the discipline to apply inside "
    "each window — which is the part that has already cost you Chicago 2027. "
    "CHECKED 15 DEC 2026: Sydney 2027 and Cape Town 2027 have both gone the same way. "
    "Sydney balloted 29 Sep – 19 Oct 2026 and Cape Town 10–24 Jun 2026, so the first "
    "available edition of each is 2028, and Cape Town has moved to MAY, eleven weeks "
    "after Tokyo. One thing that find is worth: Sydney’s time door is sub-2:45 for "
    "M18-34, the same number as Berlin’s, so the Valencia 2:45 buys two races rather "
    "than one. Every window, dated, is in the first table below.")
MAJORS_RACES = [
    ["Tokyo", "7 Mar 2027", "BALLOT — already in", "Ballot ran 14-28 Aug 2026",
     "✓ Star 1. Entered. Also the qualifying run for Chicago, Boston and London."],
    ["Chicago", "Oct 2028", "TIME: sub-2:50 (M16-34), guaranteed \u2014 or the drawing",
     "APPLY ~OCT 2027 \u00b7 time must be in hand when you apply",
     "2027 IS GONE \u2014 applications closed 2 p.m. on 29 Oct 2026. You cannot apply "
     "against a race you have not run, so Tokyo buys Chicago 2028, not 2027. Set a "
     "reminder for Sep 2027 and apply the week it opens."],
    ["Boston", "Apr 2028", "QUALIFIER ONLY — no ballot, sub-3:00 (M18-34) then a cut-off",
     "Registration ~2nd week of Sep 2027", "Tokyo qualifies you. The published standard is "
     "3:00 but the real bar is the cut-off, usually 5+ min under — 2:48 is comfortable."],
    ["New York", "Nov 2028", "TIME: sub-2:53 (M18-34), fastest-first — or the ballot",
     "Window is the FULL CALENDAR YEAR BEFORE", "Tokyo (Mar 2027) misses the 2027 window "
     "and sits inside the 2028 one. Not guaranteed: they fill fastest-first, so the margin "
     "matters."],
    ["Berlin", "Sep 2028", "QUALIFY: sub-2:45 (men to 44) — or the ballot as fallback",
     "Ballot ~1 Oct – mid Nov · OR qualify: time run within the PREVIOUS 2 YEARS",
     "QUALIFIABLE AFTER ALL — sub-2:45 (men to 44) is guaranteed entry on proof uploaded "
     "at registration, so Berlin need not be a lottery at all. 2:45 is three minutes "
     "beyond the Tokyo goal, so do not chase it in March; chase it in 2028 once the "
     "2:4x is established. Enter the ballot every October anyway, as the free fallback."],
    ["London", "Apr 2028", "GOOD FOR AGE: sub-2:52 (M18-39) — needs UK residency, which you have",
     "Qualify Oct 2026 – Sep 2027 · APPLY ~LATE APR 2027",
     "⚠ THE TIGHT ONE. Tokyo qualifies you, but entries open in the week of the 2027 race, "
     "roughly seven weeks later, and stay open about a week. A May/June backup marathon "
     "comes too late for this one. GFA is capped at 6,000 split evenly by gender, so it is "
     "allocated rather than guaranteed — margin helps."],
]
# ---- THE APPLICATION CALENDAR, asked for on 15 Dec 2026: "notifications for me to apply
# for all the majors including ballots and the capetown and sydney". Every door into every
# Major, dated, in the order the windows actually open.
#
# WHY THIS IS A TABLE AND NOT A SET OF DATED REMINDERS: the plan's last day is 7 Mar 2027
# and REMINDERS only render on a plan day, so of the nine windows below exactly one (New
# York, Feb 2027) can be fired by this dashboard. The other eight all open AFTER race day.
# They therefore have to be transcribed into a real calendar, which is what the 3 Mar
# reminder exists to make him do.
#
# SYDNEY AND CAPE TOWN, checked 15 Dec 2026 - BOTH 2027 EDITIONS ARE ALREADY GONE, the
# same way Chicago 2027 and Berlin 2027 went:
#   Sydney 2027 (29 Aug 2027)   ballot ran 29 Sep - 19 Oct 2026; HPP/GFA 14-18 Sep 2026.
#   Cape Town 2027 (23 May 2027) ballot ran 10-24 Jun 2026, results 26 Jun 2026.
# Note Cape Town has MOVED TO MAY, so it is 11 weeks after Tokyo, not an autumn race.
# Neither counts toward Six Star - Abbott kept the medal at the original six - so they are
# marked with a star and sit outside the two-a-year plan until 2029.
#
# THE FIND WORTH HAVING: Sydney's time door is sub-2:45 for M18-34, the SAME NUMBER as
# Berlin's. The 2:45 that Valencia exists to produce therefore buys two races, not one.
MAJORS_WINDOWS = [
    ["~LATE APR 2027", "London 2028 (Apr)", "GFA sub-2:52 (M18-39) — Tokyo qualifies you",
     "⚠ THE ONE THAT IS LOST BY NOT LOOKING. Entries open in the week of the 2027 race, "
     "about seven weeks after Tokyo, and stay open roughly a week. There is no reminder "
     "possible for this — the plan has ended. Diarise it on the flight home."],
    ["~10–24 JUN 2027", "✦ Cape Town 2028 (~May 2028)", "BALLOT ONLY — no time standard published",
     "Africa's first Major and the eighth overall. The 2027 ballot ran 10–24 Jun 2026 with "
     "results on 26 Jun, so expect the same fortnight in 2027. Free to enter, so enter it "
     "blind — but note a May date collides with London in Apr 2028, so if both come up, "
     "defer this one."],
    ["~2nd WEEK SEP 2027", "Boston 2028 (Apr)", "QUALIFIER ONLY — sub-3:00 then a cut-off",
     "No ballot at all. Registration is one week in September and the real bar is the "
     "cut-off, historically 5+ min under the standard, so 2:48 is comfortable. Register in "
     "the first hours, not the last day."],
    ["~14–18 SEP 2027", "✦ Sydney 2028 (~Aug 2028)", "TIME: sub-2:45 (M18-34) — the HPP",
     "FIVE DAYS LONG AND IT CLOSES BEFORE THE BALLOT OPENS, which is the trap: apply here "
     "first, because an unsuccessful HPP application is rolled into the ballot "
     "automatically, and a ballot entry cannot be upgraded the other way. Same 2:45 as "
     "Berlin. Standards moved hard for 2027 (M18-34 went 2:53 → 2:45), so re-read the "
     "table before trusting this number."],
    ["~29 SEP – 19 OCT 2027", "✦ Sydney 2028 ballot", "BALLOT — the fallback if the 2:45 is not in hand",
     "Three weeks. Results by email ~2 weeks after closing. ~A$340 international, charged "
     "only if drawn."],
    ["~1 OCT – MID NOV 2027", "Berlin 2028 (Sep)", "QUALIFY sub-2:45 (men to 44), or the ballot",
     "Both doors sit in the same autumn. Qualification is proof uploaded at registration "
     "off a marathon run within the PREVIOUS TWO YEARS, so Valencia (~5 Dec 2027) lands "
     "just too late for the 2028 ballot window and buys 2029 instead — unless the 2:45 "
     "comes at Tokyo. Enter the ballot every October regardless; it is free."],
    ["~OCT 2027, closes ~29 OCT", "Chicago 2028 (Oct)", "TIME: sub-2:50 (M16-34) = GUARANTEED",
     "The cleanest entry in the whole project: a time, not a draw. 2027 was lost by "
     "applying a week late — applications shut at 2 p.m. on 29 Oct 2026. The time must be "
     "IN HAND when you apply, which Tokyo's will be. Apply the week it opens."],
    ["~FEB–MAR 2028", "New York 2028 (Nov)", "TIME: sub-2:53, fastest-first — or the ballot",
     "The qualifying window is the FULL CALENDAR YEAR BEFORE, so Tokyo (Mar 2027) counts "
     "for 2028 and missed 2027 entirely. Fastest-first rather than guaranteed, so margin "
     "matters. Enter the ballot in the same window as insurance."],
    ["EVERY YEAR", "Re-read every standard before applying",
     "Nothing in this table is safe three years out",
     "Sydney just moved M18-34 by eight minutes in one cycle. Boston's cut-off moves "
     "annually, London's GFA times changed recently, Cape Town has not published a time "
     "door at all yet and may. CHECK THE ORGANISER'S OWN PAGE, never an aggregator — an "
     "aggregator is what cost Chicago 2027."],
]

MAJORS_PLAN = [
    ["2027", "Tokyo (7 Mar) + Valencia (~5 Dec), non-Major", "Star 1, then the 2:45 "
     "attempt. Every other Major's 2027 window has already closed — Chicago on 29 Oct "
     "2026, Berlin on 12 Nov 2026 — so the year's second race is not a star, it is the "
     "time that buys the rest of them."],
    ["2027 · late Apr", "⚠ LONDON GFA APPLICATION — a deadline, not a race",
     "Seven weeks after Tokyo, entries for London 2028 open for roughly a week, and your "
     "Tokyo time is the qualifier. The single most missable date in the whole project."],
    ["2028", "London (Apr, GFA) + Berlin (Sep)", "Stars 2 and 3, five months apart. London "
     "is applied for off the Tokyo time in Apr 2027; Berlin is applied for off the Valencia "
     "time in Oct 2027, qualified rather than balloted if that 2:45 lands."],
    ["2029", "Boston (Apr) + Chicago (Oct)", "Stars 4 and 5, six months apart. Chicago is "
     "the year Valencia cost you, applied for in Oct 2028."],
    ["2030", "New York (Nov)", "Star 6 — or run it as a parade four weeks after Chicago "
     "in 2029 and finish the whole thing a year early."],
    ["Six Star", "2030, or 2029 with one parade", "Every one of the six is a time "
     "qualifier for you. The whole project reduces to two things: run 2:45 at Valencia, "
     "and apply inside each window. Neither is luck."],
]
# ---- The insurance policy, asked for on 18 Nov 2026: a second marathon in May/June 2027
# in case Tokyo does not produce the time.
#
# What it covers and what it does not is the whole point, and it is not intuitive:
#   COVERS  Chicago 2028 (apply ~Oct 2027), Boston 2029 (registration ~Sep 2028), New York
#           2028 (window is calendar 2027).
#   MISSES  London 2028 GFA, because the application closes ~late Apr 2027 - BEFORE any of
#           these races is run. London rides on Tokyo alone.
# So the backup buys three of the five remaining stars and cannot buy the fourth. It also
# matters MORE than it looked: 2027 holds no Major after Tokyo, so a May/June race is the
# only chance that year to put a better number against the Apr-2027 and Oct-2027 deadlines
# - except London's, which has already closed by then.
#
# Timing off Tokyo on 7 Mar: 2-3 weeks genuinely easy, then 6-8 weeks of work, then a
# 10-day taper. That is a sharpening block, not a second build, which is the right shape -
# the fitness will already be there and the job is to re-run the race, not rebuild for it.
# Prague at 8 weeks is too soon for that to fit. Dates are from aggregators and need
# confirming on the organisers' own sites before anything is booked.
# DECIDED 18 Nov 2026: autumn, not June. Tromso was the June pick and came in at EUR 3,300
# all-in, which settles it on cost alone - and the autumn races are both cheaper AND
# faster, so nothing is being traded away except a year of Chicago.
MAJORS_BACKUP = [
    ["★ Valencia", "~5 Dec 2027 · BALLOT OPENS ~DEC 2026", "~39 weeks · €400-600",
     "THE TARGET. Fastest big-city course in Europe, World Athletics Platinum, ~12°C, and "
     "the CHEAPEST option on this page because it is domestic - roughly an eighth of what "
     "Tromsø wanted. Fastest and cheapest rarely coincide; here they do. The one catch is "
     "a ballot, and it opens within weeks: the 2026 edition opened its loyalty window on "
     "11 Dec and balloted straight after. Enter blind."],
    ["Frankfurt", "~31 Oct 2027 · entries open early 2027", "~34 weeks · €500-700",
     "THE BACKUP IF THE BALLOT MISSES, and it is a good one: flat, fast, indoor-stadium "
     "finish, cheap flights from Málaga, and general entry rather than a lottery. Enter it "
     "the day the Valencia result comes back negative."],
    ["Amsterdam", "~17 Oct 2027 · entries open early 2027", "~32 weeks · €700-900",
     "Equally flat and fast, Olympic Stadium finish, but the city is the expensive part. "
     "Third in line behind Valencia and Frankfurt on cost alone."],
    ["Eindhoven", "~10 Oct 2027", "~31 weeks · €400-600", "Flat, cheap, rarely sells out. "
     "The quiet option if both the above are gone, and a reminder that a certified course "
     "is a certified course."],
    ["Why autumn wins", "cheaper, faster, cooler, and open", "—",
     "A June race meant a small undulating course run alone, off a compressed 13-week "
     "double block, in whatever the day gave you. Autumn gives a flat certified course, "
     "10-14°C, pacing groups to sit in, a full clean training cycle, and entries that are "
     "not yet gone. The only thing June had was Chicago 2028."],
    ["What it costs: one year of Chicago", "2028 → 2029", "—",
     "All the autumn races fall after the Chicago 2028 application in Oct 2027, so Chicago "
     "moves to 2029. On a project already running to 2029-30 that is cheap, and what it "
     "buys is the real shot at 2:45 - the number that qualifies you for BERLIN and ends "
     "every lottery in the six."],
    ["GONE, do not re-suggest", "Copenhagen · Edinburgh · Stockholm · Cork · Tromsø", "—",
     "The first four sold out before he could enter - popular European spring marathons "
     "open about twelve months ahead, same as the Majors, and Cork is lottery-only. "
     "Tromsø was available and priced at €3,300 all-in, which is a different kind of no."],
    ["Small is fine, and so is cheap", "at 2:48 you run alone anyway", "—",
     "Any certified course counts for every qualifying standard in the six. A 400-runner "
     "race qualifies you for Boston identically to Berlin. A big field buys a pack to sit "
     "in, worth a minute or two - never worth a year's wait or a four-figure flight."],
    ["The one thing that cancels it", "the achilles", "—", "If Tokyo goes wrong because of "
     "the left achilles or post-tib rather than weather, pacing or a bad day, the autumn "
     "race becomes a rebuild rather than a time attempt. Eight months is long enough to "
     "fix a tendon properly; it is not long enough to ignore one."],
]
MAJORS_RULES = [
    ["Two RACED a year is the ceiling", "Two marathons a year run at goal pace, with a "
     "real build and a real recovery either side, is sustainable. Three raced hard is how "
     "the October 2026 injury happens again."],
    ["But RUN and RACED are different jobs", "This is the loophole, and it is a legitimate "
     "one. Collecting a star needs you to cross the line; it does not need a time. Once "
     "you hold a qualifying time, extra Majors can be run 20-30 min slower as a day out, "
     "and three or even four in a year becomes a travel-and-money problem rather than a "
     "physiological one. The rule is ONE RACED PER BLOCK — everything else that year "
     "is a parade."],
    ["The accelerated version", "If you want Six Star in 2029 instead of 2030: race London "
     "(Apr 2028), race Chicago (Oct 2028), then run New York four weeks later as a parade "
     "— stars 2, 3 and 4 in one year. 2029 is Boston in April and Berlin in September "
     "if its ballot has landed. Entries, not legs, are what decides whether this works."],
    ["Keep one fast race alive", "Cheaper than winning a lottery. A qualifying time ages "
     "out in roughly 12-24 months "
     "depending on the race. One genuinely raced marathon every 12-18 months keeps every "
     "door open; the rest can be run for the medal."],
    ["Never pair Chicago and New York", "Four weeks apart. You can run both in a year only "
     "by treating the second as a parade, which wastes a Major you waited years to enter."],
    ["Never pair Tokyo and Boston", "Five weeks apart, March and April. Same problem."],
    ["The good pairs", "London + Chicago (6 months), Boston + New York (7 months), "
     "Boston + Berlin (5 months). Spring race, autumn race, nothing in between."],
    ["Apply a year ahead, always", "Every Major takes entries roughly twelve months out, "
     "and three of the six want the qualifying time IN HAND at that moment, not by race "
     "day. That is how Chicago 2027 got away: applications closed 29 Oct 2026, five months "
     "before the race that would have qualified you."],
    ["Enter everything, always", "Ballot entries are free or near-free and you can decline "
     "a place. Standing rule: enter every ballot every year until the star is on the "
     "medal, even in a year you do not intend to race it. In practice that now means "
     "Berlin, every October, until it lands."],
    ["Diarise the London week", "London is the only one whose entry window is a single "
     "week pinned to another race's date, and it falls while you are still basking in "
     "Tokyo. Put late April 2027 in the calendar the day you get home — and note that a "
     "May/June backup marathon arrives too late to rescue it."],
    ["Re-check every standard yearly", "Boston's cut-off moves, Chicago and New York "
     "re-publish their tables, London's GFA times changed recently. Nothing in this table "
     "is safe to trust three years out."],
]

REMINDERS = {
    "2026-12-16": ["🏅 THE MAJORS APPLICATION CALENDAR IS NOW IN THE SIX STAR TAB, first table — every door into all eight Majors, dated, Sydney and Cape Town included. NOTHING OPENS TODAY and nothing is being missed, so this is a read, not a job. Two findings worth having now. SYDNEY 2027 AND CAPE TOWN 2027 ARE BOTH GONE: Sydney balloted 29 Sep – 19 Oct 2026, Cape Town 10–24 Jun 2026, both while you were mid-block. 2028 is the first available edition of either, and Cape Town has moved to MAY, which puts it eleven weeks after Tokyo and three weeks after London. And SYDNEY HAS A TIME DOOR AT SUB-2:45 FOR M18-34, the same number Berlin wants — so the 2:45 Valencia exists to produce buys two races, not one. Neither counts toward Six Star; they feed the future Nine Star.",
                   "⚠ One structural thing you should hear rather than find out: the dashboard CANNOT remind you about most of these. Its last day is 7 Mar 2027 and eight of the nine windows open after it — London late Apr 2027, Cape Town Jun, Boston and Sydney Sep, Berlin and Chicago Oct, New York Feb 2028. They have to go into your phone calendar, and the reminder on 3 Mar is there to make you do exactly that."],
    "2027-03-03": ["📱‼ FOUR DAYS OUT — THE ONE ADMIN JOB OF RACE WEEK, and it takes ten minutes. Open the Six Star tab, first table, and put all eight application windows into your phone calendar as all-day events with a week of lead time on each. After Sunday this dashboard stops, and with it every reminder in it. The order they come at you: LONDON ~late Apr 2027 (seven weeks from now, open about a week, and your Tokyo time is the qualifier — this is the one that gets lost); Cape Town ~10–24 Jun; Boston registration ~2nd week Sep; Sydney HPP 14–18 Sep, which CLOSES BEFORE the Sydney ballot opens on ~29 Sep; Berlin ~1 Oct; Chicago ~Oct, shutting ~29 Oct; New York ~Feb 2028. Set them against the organisers’ own pages, not an aggregator — that is what cost Chicago 2027."],
    # Six Star admin. Only two of the ballot windows fall inside this plan; the rest of
    # the calendar lives in the Majors section, because the plan stops on race day and
    # the real work of collecting these starts the week after it.
    "2026-12-07": ["🏅‼️ VALENCIA BALLOT — watch for it opening THIS MONTH, "
                   "and enter it the day it does. This is now the plan, not an option: autumn "
                   "2027 is where the 2:45 gets run, and Valencia is both the fastest course in "
                   "Europe and — being domestic — the cheapest way to reach one. The 2026 "
                   "edition opened its loyalty window on 11 Dec and balloted immediately after, "
                   "so the 2027 race (~5 Dec 2027) should open any day. Free, you can decline a "
                   "place, and it closes long before Tokyo. If the ballot misses, Frankfurt on "
                   "~31 Oct 2027 is general entry and opens in early 2027."],
    "2027-02-01": ["\U0001f3c5 NEW YORK 2027 ballot opens around now \u2014 enter it. Your "
                   "time qualifier (sub-2:53) needs a marathon run inside calendar 2026, which "
                   "you do not have, so for 2027 the ballot is the only door. Free to enter, "
                   "and you can decline the place.",
                   "\U0001f3c5 Chicago 2027 is NOT available \u2014 its applications closed at "
                   "2 p.m. on 29 Oct 2026, and the qualifying time has to be in hand when you "
                   "apply, so a race you run in March cannot buy it. Tokyo buys CHICAGO 2028 "
                   "instead: applications open ~Oct 2027 and sub-2:50 is guaranteed entry. Put "
                   "a reminder in for September 2027 now, while you are thinking about it."],
    "2027-03-02": ["\U0001f3c5 Five days out, and worth knowing what you are running for "
                   "beyond the time: a sub-2:50 here qualifies you for Chicago 2028, Boston, "
                   "and London Good For Age. Three of the six stars, bought with one race \u2014 "
                   "though each still has to be APPLIED for, months apart and on its own "
                   "deadline. No action today, just run it.",
                   "\U0001f5d3\ufe0f One thing for the calendar afterwards: London 2028 entries "
                   "open in the week of the 2027 race, ~late April, and Good For Age closes with "
                   "them. Seven weeks from now, open about a week. A May/June backup marathon is "
                   "too late to rescue London \u2014 this qualification rides on today alone."],
    # Flights are a price-watch, not a calendar date. The published windows for Asia
    # long-haul are 3-5 months (Points Guy / Travel Market News, both off Google Flights
    # data) and 60-180 days (Going), and Google's own route analysis found US-Europe fares
    # bottoming near 129 days out. Departure is 27 Feb 2027, so the window is open NOW and
    # closing, not opening in November. Track, then book on a dip, with a hard backstop.
    "2026-10-19": ["✈️ Set Google Flights price alerts TODAY — this is an open-jaw: "
                   "Málaga → Tokyo (27 Feb) and Naha → Málaga (29 Mar), booked as one "
                   "multi-city ticket, not two returns. Price the alliance routings (one-world via "
                   "LHR/HEL, SkyTeam via AMS/CDG) separately — on an open-jaw, which fare buckets "
                   "are open matters more than the day you buy.",
                   "🏨 Book the Tokyo race-weekend hotel today too. Free-cancellation rates "
                   "mean there is no downside to booking early, and marathon-weekend rooms near the "
                   "start (Shinjuku) and finish (Tokyo Station) only move one way."],
    "2026-12-28": ["✈️ FLIGHT BACKSTOP — 60 days out. If the alert has not given you a dip "
                   "worth waiting for, book today anyway. Past this point fares climb, and Tokyo "
                   "Marathon weekend plus the start of sakura season on the return leg is the worst "
                   "possible pair of dates to be holding out on."],
    "2027-01-04": ["🎫 teamLab tickets (Borderless, Azabudai Hills) for Mon 1 Mar — timed entry, "
                   "weekends sell out. Book now that you are inside the release window.",
                   "🚆 Sagano Romantic Train (11 Mar) — reserved seats, sells out in sakura season.",
                   "🥃 Yamazaki Distillery tour (13 Mar) — lottery/release opens months ahead.",
                   "🥋 Check the sumo on-sale dates while you are at it — masu boxes "
                   "sometimes open on an earlier date than chair seats, and one source has general "
                   "sales starting ~2 months out, i.e. mid-January. If the dates have moved, tell me "
                   "and I will shift the 6 Feb reminder.",
                   "🪪 Apply for the International Driving Permit — required for the Mario Kart "
                   "go-karting on 1 Mar, and it is posted to you, so it is not a last-week job."],
    "2027-02-08": ["⏰ GHIBLI IN 48 HOURS. Set a real alarm for 01:55 Wednesday morning and make sure "
                   "your Lawson Ticket account already exists and is logged in — registering on the "
                   "day is how people miss it."],
    "2027-02-10": ["🎫‼️ GHIBLI MUSEUM TICKETS ON SALE — 02:00 CET TONIGHT (10:00 JST). "
                   "March entry is released today and the popular slots go in minutes. You want Fri 5 Mar. "
                   "Note this is the night before your 4×3 km readiness test — buy the tickets, then "
                   "go straight back to bed; you have all of Wednesday to recover."],
    "2027-02-06": ["🥋 Haru Basho (Osaka) tickets — advance sales open TODAY, 6 Feb. The 2027 "
                   "basho runs 14–28 Mar at EDION Arena Osaka, so the Osaka leg has to sit on or "
                   "after 14 Mar for this to exist at all. Buy the morning it opens — Haru Basho "
                   "sells out.",
                   "🎫 BUY: chair seats (isu-seki), 2×, via sumo.pia.jp/en — the English "
                   "route. They sell individually, have backrests and a raised view. Do NOT book "
                   "masu-seki: those tatami boxes sell as a whole box of four, so two of you pay "
                   "for four, and you sit on cushions with no back for five hours. Osaka 2026 "
                   "reference prices were ~¥3,500–11,000 per chair seat and ~¥34,000–60,000 per "
                   "4-person box — guides disagree, so treat these as a ballpark and read the "
                   "actual 2027 listing. Your day is a WEEKDAY, which is the cheap easy end; "
                   "weekends and the closing days go first.",
                   "⏰ Top-division (makuuchi) bouts run roughly 15:45–18:00 and the build-up is "
                   "slow, so arriving ~15:00 is plenty — no need to burn the whole day on it."],
    "2027-02-22": ["📱 Visit Japan Web — register immigration + customs now and save the QR codes "
                   "offline. Check in for the flight, and put every booking confirmation in one folder."],
    "2027-03-04": ["🎽️ EXPO — collect your race bib. Attendance is mandatory, there is no "
                   "race-day collection, and the expo closes before Saturday evening. Do it today, not "
                   "Saturday: standing in a queue for three hours two days out is a cost you do not need."],
}

def lr_for(w):   return LR_OVERRIDE.get(w, LR[w-1])
def vol_for(w):  return VOL_OVERRIDE.get(w, VOL[w-1]) + (lr_for(w) - LR[w-1])

# First week whose quality paces come from the 3 Oct 5K rather than the 19:22 PR.
RECALIBRATED_FROM = 12

# ---- Left ankle rehab, Nov 2026. Two tendon episodes in this leg in eight months
# (achilles musculotendinous junction in March, medial ankle in October) on top of a
# 2018 football sprain. That is a capacity deficit, so the ankle gets loaded rather
# than rested. Split by load, because tendon collagen synthesis runs net-negative for
# 24-36 h after a heavy session and only turns positive again around 48-72 h: the low
# load work is daily, the heavy work is twice a week and never on back-to-back days.
# ---- BATTERY, 1 Nov 2026 (baseline). T1 heel raises to failure 30 L / 30 R. T2
# knee-to-wall 6.5 cm L / 8.0 cm R. T3 ten hops, no pain either side, left wobblier.
# That rewrites the diagnosis. 30/30 is symmetrical and above the 25-rep benchmark, so
# the capacity-deficit reading was wrong: calf ENDURANCE is not the problem. The problem
# is dorsiflexion. Normal is 9-12 cm; both his ankles are restricted and the left is 19%
# worse. A tibia that cannot travel forward over the foot has to find the range somewhere,
# and where it finds it is pronation through the subtalar joint — precisely where the pain
# is. It also explains the 24 Oct outlier: 118 m of climb over 7 km is the highest
# dorsiflexion demand in running, asked of a 6.5 cm ankle for an hour.
# So mobility leads the rehab now and the calf ladder is demoted from the treatment to
# useful supporting work. One caveat kept in view: 30 reps is an ENDURANCE test, not a
# strength test, so the seated-calf 15RM is still worth knowing before fully letting go
# of the strength story.
REHAB_MOBILITY = [
    ["Banded talar glide (M1)", "3 × 10 / side, 2× daily", "THE priority. Heavy band round the "
     "ankle just below the bony bumps, anchored in front, pulling the ankle bone backwards "
     "while you drive the knee over the toes. Heel stays down. Targets the joint restriction "
     "the 2018 sprain left — stretching does not reach it"],
    ["Knee-to-wall rocks (M2)", "3 × 10 / side, 2× daily", "Same position as the test, rocking "
     "into the end range. Cheap, do it anywhere, do it often"],
    ["Soleus stretch, knee bent (M3)", "3 × 45s / side", "Bent knee or it becomes a gastroc "
     "stretch. Secondary to M1 — if the block is in the joint, stretching the muscle is "
     "treating the wrong tissue"],
    ["Re-test knee-to-wall", "Weekly, Sunday", "The target is left matching right AND both "
     "past 9 cm. This number, not how the ankle feels, is the gate for hills returning"],
]

REHAB_DAILY = [
    ["Isometric calf hold (R1)", "5 × 45s / leg", "Mid-range, ~70% effort. Daily, run days "
     "included — loads the tendon with almost no recovery cost"],
    ["Banded resisted inversion (R3)", "3 × 15 slow", "Tib posterior, light load"],
    ["Single-leg balance, eyes closed (R4)", "3 × 30s", "Aimed at the 2018 sprain, not the tendon"],
    ["Short foot / toe yoga (R5)", "3 × 10", "Intrinsics — the foot's own suspension"],
    ["Test battery", "Every Sunday", "Heel raises to failure, knee-to-wall in cm, 10 single-leg "
     "hops — left vs right, written down. Left within 10% of right is the gate for quality work"],
]
# Loads are starting estimates for ~70 kg bodyweight, not prescriptions. Calibrate on
# session one against the rep target: the last rep must be hard and the tempo must hold.
# If the bar moves faster than 3 s up / 3 s down it is too light, whatever the number says.
REHAB_GYM = [
    ["Seated calf raise — SOLEUS (G1)", "3×15 → 4×6 / LEG", "One leg at a time. THE priority: running drives 6-8× "
     "bodyweight through soleus and only a bent knee loads it. 3 s up, 3 s down. "
     "LEFT LEG: TOP HALF ONLY — heel stops level with the forefoot, never below it. "
     "Right leg full range"],
    ["Standing calf raise — gastroc (G2)", "3×15 → 4×6", "SINGLE LEG AND LOADED from day one. "
     "Bodyweight is ~1× at the ankle against 6-8× in running, so it is a warm-up, not a "
     "stimulus. Same tempo. LEFT LEG: TOP HALF ONLY, same rule as G1. "
     "No bent-knee, knee-over-toes version on either side"],
    ["Heel raise vs band into eversion (G3)", "3 × 10 slow", "Light → heavy band. Tib post under "
     "real load, which the daily band work cannot reach"],
    ["Rear-foot-elevated split squat (G4)", "3 × 8 → 3 × 6 / leg", "Bodyweight → 2 × 20 kg DBs. "
     "Single-leg strength and the hip control the sprain took away"],
    ["Romanian deadlift (G5)", "3 × 6", "40 → 80 kg. Posterior chain. 3 s lower"],
    ["Copenhagen plank + banded hip abduction (G6)", "3 × 20s/side + 3 × 15", "20s → 40s. Glute med"],
    ["Pogo hops, then skipping, then low bounding", "3 × 20 — from wk 20 only", "Heavy slow work "
     "builds a strong tendon, not a stiff one, and stiffness is what returns energy at 3:59/km"],
]
# Single-leg bodyweight raises are easy for him (1 Nov), which was predictable and makes
# the first two rungs of the old ladder worthless: bodyweight loads the achilles at ~1x
# bodyweight and running drives 6-8x. So the ladder no longer starts from a number guessed
# off his bodyweight. Session one is a CALIBRATION: find the load he can just manage for 15
# at 3 s up / 3 s down, and every later week is a percentage of that. Percentages travel;
# guessed kilos do not.
REHAB_LOADS = [
    ["Wk 16", "3 × 15", "— standing calibration failed twice", "2 × 14 kg (done 1 Nov)",
     "50 kg (done 1 Nov)"],
    ["Wk 17", "4 × 12", "35 kg — DONE 9 Nov, 15/leg with 2-3 in reserve",
     "2 × 18 kg", "60 kg"],
    ["Wk 18", "4 × 10", "40 kg — the dumbbell-on-thigh ceiling", "2 × 22 kg", "67 kg"],
    ["Wk 19", "4 × 8", "47 kg — NEEDS a barbell or leg press", "2 × 26 kg", "73 kg"],
    ["Wk 20", "4 × 6", "54 kg = 1.5× bodyweight benchmark", "2 × 30 kg", "80 kg"],
]
REHAB_SCHEDULE = [
    ["Wks 16-17", "Mon + Fri", "Rebuild. Calibrate, then climb the ladder"],
    ["Wks 18-20", "Mon + Wed + Fri", "The window with room for three — volume is still moderate"],
    ["Wk 21", "Mon only", "Sevilla on the Sunday. Nothing heavy after Monday"],
    ["Wks 22-23", "Mon + Wed + Fri", "Back to three"],
    ["Wks 24-30", "Mon + Fri", "Peak block, 95-116 km/wk. Drop to 3×5 heavy and low volume: "
     "the job here is holding the strength you built, not adding to it. Three heavy "
     "sessions on top of peak mileage is how strength work starts causing injuries "
     "instead of preventing them"],
    ["Wk 26", "Mon only", "Race on the Sunday"],
    ["Wks 31-32", "Mon only", "Taper. Maintenance, no plyometrics"],
    ["Wk 33", "None", "Race week. Nothing heavy inside 5-7 days of Tokyo"],
]
REHAB_BLOCKS = [
    {"title": "Ankle mobility — the priority after the 1 Nov battery",
     "headers": ["Drill", "Dose", "Why"],
     "note": "Battery 1 Nov: heel raises 30 left / 30 right — symmetrical and strong, which "
             "rules the strength story out. Knee-to-wall 6.5 cm left / 8.0 cm right against a "
             "9-12 cm norm — restricted both sides, 19% worse on the left. Range the ankle "
             "cannot produce gets borrowed from the subtalar joint, which is where the pain is. "
             "This block is now the actual treatment.",
     "rows": REHAB_MOBILITY},
    {"title": "Left ankle — daily, 8 min", "headers": ["Exercise", "Sets × Reps", "Cue / why"],
     "note": "Every day including run days. Low load by design: this is what keeps the tendon "
             "working between the heavy sessions, and none of it costs recovery.",
     "rows": REHAB_DAILY},
    {"title": "Gym — heavy slow resistance · runs to Tokyo",
     "headers": ["Exercise", "Sets × Reps", "Load and why"],
     "note": "DEMOTED by the 1 Nov battery — 30/30 heel raises means this is no longer the fix, "
             "it is supporting work, and mobility comes first. Still worth doing properly: the "
             "economy gain is real and 30 reps proves endurance, not strength. Never on "
             "consecutive days. Progress by LOAD, never by reps — 15RM in wk 16 down to "
             "6RM by wk 20. Adding reps instead of plates turns tendon rehab into cardio. The "
             "side benefit is worth more than the 215 km this injury cost: heavy lifting above "
             "~80% 1RM improves running economy 2-8% in trained distance runners. The core work "
             "lives in the upper-body block, not here — it is floor work, it costs no "
             "recovery, and it belongs with the bar session downstairs.",
     "rows": REHAB_GYM},
    {"title": "Gym through to Tokyo — how the dose changes",
     "headers": ["Weeks", "Sessions", "Why"],
     "note": "The ankle work does not stop when the injury settles — that is exactly the "
             "mistake that turned March into October. What changes is the dose, not whether "
             "it happens. The hips and posterior chain (G4-G6) run the whole way on the same "
             "schedule; they are what keeps the ankle from having to cover for anything else.",
     "rows": REHAB_SCHEDULE},
    {"title": "The load ladder, week by week",
     "headers": ["Week", "Reps (calves)", "Calf load", "G4 split squat", "G5 RDL"],
     "note": "CALIBRATED 9 Nov, and the percentage ladder is retired. Seated, shin vertical, "
             "35 kg dumbbell on the thigh: 15 reps on EACH leg at 3 s up / 3 s down, with 2-3 "
             "reps still in reserve on both. So the true 15RM is above 35 kg and was never "
             "found — the dumbbell-on-thigh setup runs out of road around 40 kg, which is the "
             "ceiling flagged before the session. Percentages of an unfound maximum are "
             "useless, so the Calf load column is now real kilos on a double progression: hold "
             "the rep target, and add load as soon as you clear it on BOTH legs with the tempo "
             "intact. THE EQUIPMENT IS NOW THE BINDING CONSTRAINT. His gym has no seated calf "
             "machine, and from wk 19 the prescription exceeds what balances on a thigh — it "
             "needs a barbell across the thighs on a pad, or a single-leg calf press on a leg "
             "press. Find one before wk 19 or the ladder stalls at 40 kg. "
             "RANGE RESTRICTED ON THE LEFT, 10 Nov, after a SECOND joint reaction. The left "
             "ankle went stiff after the 6 Nov standing calf raises and again after the 9 Nov "
             "seated ones. On 7 Nov that was blamed on the knee-over-toes position spending "
             "his dorsiflexion, and the seated version was designed to avoid it — but the "
             "seated version provoked it too, so that reasoning was wrong. What both setups "
             "share is the BOTTOM of the rep: the heel drops below the forefoot, which is "
             "loaded end-range dorsiflexion whatever the knee is doing. With 7.5 cm of range "
             "on that side, every rep bottoms out at his limit, 15 times, under 35 kg. "
             "So the fix is to cut the RANGE, not the load: left leg stops at neutral, heel "
             "level with the forefoot, top half of the movement only. Right leg has 10 cm and "
             "keeps full range. Reduced-range loading is a recognised way to keep a tendon "
             "stimulus while avoiding a provocative position, and it costs almost nothing here "
             "because there is no capacity deficit to chase. "
             "This reaction pattern is itself diagnostic: pain and stiffness provoked by "
             "loaded end-range dorsiflexion, on the restricted side only, is the textbook "
             "presentation of anterior ankle impingement. It is what the lateral X-ray view "
             "would show, and it is now shaping his training week by week, which makes the "
             "1 Dec appointment too late to be useful. "
             "THIRD CONFIRMATION OF NO CAPACITY DEFICIT: 30/30 straight-knee raises (1 Nov), "
             "15/15 bent-knee bodyweight (6 Nov), 15/15 at 35 kg seated (9 Nov). He reports the "
             "right FEELING stronger, but nothing measurable separates them across three tests. "
             "This is not a strength problem and never was — it is a joint range problem "
             "(7.5 cm left vs 10.0 right, 8 Nov), which is what the imaging is for. "
             "1 Nov actuals: split squat 2 × 14 kg and RDL 50 kg for 12 clean reps, both beating "
             "the estimate, so the RDL ladder is built off an implied 6RM near 60 kg. The CALF "
             "loads are ONE LEG AT A TIME — two-leg lets the strong side quietly carry the weak "
             "one, which is how he got here. The wk 20 target of ~54 kg per leg is the 1.5× "
             "bodyweight benchmark, since both legs together would be ~105 kg.",
     "rows": REHAB_LOADS},
]

# ---- Upper body, from wk 18. Asked for on 11 Nov 2026: a pull-up bar, a dip bar and the
# floor, downstairs, five mornings a week before the run. Nothing in REHAB_GYM touches the
# upper body at all, so this is a real gap rather than a nice-to-have, and BJJ wants the
# pulling anyway.
# The one design decision that matters is that NOTHING here goes to failure. Pull-ups and
# dips taken near failure five mornings a week is the standard route to elbow
# tendinopathy, and one tendon problem in this build is enough. Every set stops with 2-3
# reps in reserve, which is the same rule the calf ladder already runs on. That is what
# makes a daily frequency safe, and it is why two days carry the stimulus and three are
# deliberately easy.
# Placement follows the running week, not the other way round: the primary push day is
# Monday because it is the only day with no run attached, the primary pull day is
# Wednesday because the run is easy, and Tuesday is cut to five minutes because the
# threshold session is the point of that day.
# Loads come off the 11 Nov calibration: 10 pull-ups, 20 dips, 30 push-ups. Working sets
# are half of each, except feet-elevated push-ups, which are harder than flat and so come
# off ~40%.
# ONE ROW PER EXERCISE, restructured 18 Nov 2026. These were three prose blobs - a
# warm-up line, a core line and a per-day line - which read fine as reference and were
# useless as instructions: "Pull-ups 4 x 5, full hang at the bottom - chin-ups 2 x 4 -
# inverted rows under the dip bar 3 x 12" is four exercises hiding in one sentence. The
# day view now gets them as separate items with their own doses, and the reference table
# is generated back out of the same data so the two can never disagree.
BAR_WARMUP = [
    ("Shoulder circles", "10 each way", "Both directions, slow"),
    ("Band pull-aparts", "15", "Arms straight, squeeze the shoulder blades"),
    ("Band external rotation", "12 / side", "Elbow pinned to the ribs"),
    ("Scapular pull-ups", "10", "Hang, then shrug DOWN without bending the arms"),
    ("Dead hang", "30 s", "Step up to the bar and step down off it — never jump or drop"),
]
# The core block. Anti-extension and anti-rotation, never crunches: the job is holding the
# pelvis still at 3:59/km through the last 10 km, and the visible-abs ask, which at ~11%
# is answered by the muscle being there rather than by eating less.
BAR_CORE = [
    ("Dead bug", "3 × 8 / side", "3 s out, 3 s back. Ribs DOWN and low back FLAT on the "
     "floor — the moment it arches the set is over, however many reps are left"),
    ("Pallof press", "3 × 10 / side", "Band. Resist the twist, do not create one. Light "
     "enough that nothing shifts at the hips"),
    ("Hollow hold", "3 × 20 s → 3 × 40 s", "Knees bent to start; straighten the legs only "
     "once 40 s holds with the low back still flat"),
    ("Side plank", "3 × 30 s / side", "Lateral chain, and it pairs with G6 — same glute "
     "med that keeps the ankle from covering for the hip"),
]
# Per day: (role, note, [(exercise, dose, cue)...], core?)
BAR_DAYS = {
    "Mon": ("PRIMARY push", "The hardest upper-body day of the five, because it is the only "
            "one with no run attached", [
        ("Dips", "4 × 10", "3 s down, 1 s up. Stop with 2-3 reps in reserve"),
        ("Feet-elevated push-ups", "3 × 12", "~40% of your flat max, because elevated is "
         "harder than flat"),
    ], True),
    "Tue": ("Light · 5 min", "No core work and nothing near failure — the threshold "
            "session is the point of this day", [
        ("Scapular pull-ups", "2 × 10", "Shrug down, arms straight"),
        ("Push-ups", "2 × 8", "Flat, easy, nowhere near failure"),
        ("Dead hang", "2 × 30 s", "Step up, step down"),
    ], False),
    "Wed": ("PRIMARY pull", "", [
        ("Pull-ups", "4 × 5", "Full hang at the bottom of every rep"),
        ("Chin-ups", "2 × 4", "Supinated grip — more biceps, and it is the BJJ one"),
        ("Inverted rows", "3 × 12", "Under the dip bar, body straight"),
        ("Hanging knee raises", "3 × 12", "Controlled, no swing"),
    ], True),
    "Thu": ("Maintenance · 8 min", "", [
        ("Push-ups", "3 × 15", "Flat"),
        ("Pull-ups", "2 × 4", "Well short of failure"),
        ("Hanging knee raises", "2 × 10", "Controlled, no swing"),
        ("Dead hang", "45 s", "Step up, step down"),
    ], False),
    "Fri": ("Posture · 8 min", "Lightest of the five on the bar — Friday already carries "
            "the gym session and a run", [
        ("Scapular pull-ups", "2 × 10", "Shrug down, arms straight"),
        ("Band pull-aparts", "2 × 15", "Squeeze the shoulder blades"),
        ("Dips", "2 × 5", "Easy. Nothing near failure"),
        ("Dead hang", "60 s", "Step up, step down"),
    ], True),
}
_BAR_ORDER = ["Mon", "Tue", "Wed", "Thu", "Fri"]


def bar_content():
    """The structured bar routine the day view reads."""
    return {
        "warmup": [list(r) for r in BAR_WARMUP],
        "core": [list(r) for r in BAR_CORE],
        "days": {d: {"role": BAR_DAYS[d][0], "note": BAR_DAYS[d][1],
                     "rows": [list(r) for r in BAR_DAYS[d][2]],
                     "core": BAR_DAYS[d][3]}
                 for d in _BAR_ORDER},
    }


def _bar_table():
    """The reference table, generated from the same rows so the two cannot drift."""
    def join(rows):
        return " · ".join("%s %s" % (e, dose) for e, dose, _ in rows)
    out = [["Every day", "Warm-up · 3 min", join(BAR_WARMUP)],
           ["Mon · Wed · Fri", "CORE · 8 min", join(BAR_CORE)]]
    for d in _BAR_ORDER:
        role, note, rows, core = BAR_DAYS[d]
        txt = join(rows) + (", then the core block" if core else "")
        if note:
            txt += ". " + note
        out.append([d, role, txt])
    return out


UPPER_BODY = _bar_table()
UPPER_BLOCKS = [
    {"title": "Upper body — five mornings, before the run",
     "headers": ["Day", "Role", "Work"],
     "note": "CALIBRATED 11 Nov 2026: 10 pull-ups, 20 dips, 30 push-ups. Working sets are half "
             "of each — pull-up 5, dip 10, push-up 15 — because five mornings a week only works "
             "submaximally. Every set stops with 2-3 reps in reserve, the same rule as the calf "
             "ladder. Feet-elevated push-ups are the one exception at ~40% of the flat max (12), "
             "since elevated is harder than flat and half the flat number would be too many. "
             "PROGRESSION is double progression, again as per the calf ladder: hold the rep "
             "target, and add one rep when you clear every set of a primary day with 2-3 in "
             "reserve and the tempo intact. At eight working reps stop adding reps and make the "
             "movement harder instead — feet higher, slower eccentric, a pause at the top, "
             "eventually load. Re-test the three maxes every four weeks. "
             "THE ANKLE RULE: step up to the bar and step down off it, every time. Never jump up "
             "and never drop off. A drop landing drives impact through a left ankle with 7.5 cm "
             "of dorsiflexion that has already reacted twice to loaded end range, which is the "
             "same reason there are no burpees and no plyo push-ups here. "
             "THE ELBOW RULE: if the inner elbow or the front of the shoulder starts talking, "
             "cut to one primary day. The reps-in-reserve rule is the entire safeguard against "
             "turning this into a second tendon problem. "
             "WHAT IT IS FOR: at 2:48 pace added upper-body mass is dead weight, so none of this "
             "chases size — the goal is strength per kilo. The part that transfers to the "
             "marathon is the anti-extension and anti-rotation work (hollow hold, side plank, "
             "strict hanging knee raises), which keeps the pelvis level and the trunk "
             "transferring force through the last 10 km, where hip drop costs far more time than "
             "tired arms ever will. The pull-ups and dips are for BJJ and for durability. "
             "FUELLING is the real cost: five extra sessions is genuine energy demand on someone "
             "whose limiter is already eating enough, which is why these are 12-15 minutes and "
             "not 40. If appetite or weight starts drifting, this gets cut before any running "
             "does. "
             "DOSE THROUGH TO TOKYO: five days wks 18-30, dropping to Mon + Thu posture work "
             "only in the race weeks (21, 26) and the taper (31-32), and nothing at all in "
             "race week.",
     "rows": UPPER_BODY},
]

def phase(w):
    if w <= 4:  return "Re-entry / Rebuild"
    if w <= 13: return "Aerobic Base"
    if w <= 23: return "Marathon-Specific I"
    if w <= 30: return "Specific II / Peak"
    return "Taper & Race"

def tue(w):
    if w <= 4:   return "Easy 10 km + 6×20s strides", "easy"
    if w <= 13:
        # Wk 5-11 quality was written off the 19:22 PR. The 3 Oct test was net downhill
        # (see DAY_OVERRIDE wk 11), so it confirms roughly PB-level fitness rather than a
        # minute of improvement — VDOT ~52, not the 55.5 a flat 18:15 would imply. Paces
        # move only as far as that supports. Weeks 5-11 keep the old numbers: they are the
        # record of what was actually prescribed, and regenerating them would make the log
        # claim sessions that were never set.
        # Threshold moved 3:55 -> 3:50 on 12 Oct 2026, against Daniels rather than with it.
        # VDOT 54.8 puts T at 3:57/km, so 3:55 was already textbook. The HR says the book
        # is wrong for him: the 8 Oct tempo held 3:59/km with HR plateauing 168-169, which
        # is 81% HRR against a threshold HR of 172-176 — comfortably sub-threshold, and HR
        # was flat not drifting. Interpolating his own two anchors (3:41/km -> HR 176 on
        # the 3 Oct 5K; 3:59/km -> 168 on 8 Oct) gives ~2.2 s/km per bpm, so reaching 173
        # means ~3:48. 3:50 for broken reps, 3:55 continuous. He has a marathon background
        # and a high threshold fraction of VO2max, which is exactly the shape that makes
        # VDOT-from-5K under-read T pace. The 17 Oct 10K TT settles it either way.
        # JOG RECOVERY 6:00/km everywhere. Two reasons it is written on every session
        # rather than left to feel. (1) It is exactly what the volume model assumes
        # (content.py note_wu jog_s=360), so the stated recovery and the w/u + c/d
        # distances can never disagree. (2) On 20 Oct 2026 his 2:30 recovery jogs
        # actually ran 6:30 / 7:07 / 8:35 / 13:11 - the last one is standing around.
        # A decaying recovery is both a fatigue signal worth seeing and a change to
        # the session itself: it is part of why that VO2 set under-stimulated VO2max.
        # Distinct from the FLOAT paces (4:15 alternating K's, 4:28 MP tempos), which
        # are not recoveries - see the comment in thu().
        lib = (["Threshold: 5×1 km @ 3:50/km (T), 90s jog @ 6:00/km", "Tempo: 2×3 km @ 3:55/km, 3 min jog @ 6:00/km",
                "Threshold: 6×1 km @ 3:50/km, 75s jog @ 6:00/km", "Tempo: 6 km continuous @ 3:55/km"]
               if w >= RECALIBRATED_FROM else
               ["Threshold: 5×1 km @ 4:10/km (T), 90s jog @ 6:00/km", "Tempo: 2×3 km @ 4:15/km, 3 min jog @ 6:00/km",
                "Threshold: 6×1 km @ 4:08/km, 75s jog @ 6:00/km", "Tempo: 6 km continuous @ 4:15/km"])
        return lib[(w-5)%len(lib)], "quality"
    if w <= 23:
        lib=["VO2: 5×1000 m @ 3:28/km (I), 2:30 jog @ 6:00/km","Threshold: 4×2 km @ 3:50/km, 90s jog @ 6:00/km",
             "VO2: 6×1000 m @ 3:26/km, 2:30 jog @ 6:00/km","Threshold: 5×1.5 km @ 3:48/km, 75s jog @ 6:00/km"]
        return lib[(w-14)%len(lib)], "quality"
    if w in (25, 29):
        # Alternating K's (the Italian "alternazioni"). The float is the recovery, so all
        # 12 km are run: 3:50 is LT2, 4:15 is LT1, and the whole thing averages ~4:03 —
        # essentially MP. That is the mechanism: it loads both ends of the aerobic range
        # in one continuous effort, which is what narrows the LT1–LT2 gap. Replaces the
        # rotation's 5×1.6 km in both weeks so the two are directly comparable.
        return ("Alternating K's: 6×(1 km @ 3:50/km / 1 km float @ 4:15/km) — 12 km "
                "continuous, no standing rest, averages ~4:03/km · w/u 4.5 km · no jogs — the "
                "float IS the recovery and all 12 km are run · c/d 1.5 km"), "quality"
    if w <= 30:
        lib=["Threshold: 6×1.5 km @ 3:48/km, 60s jog @ 6:00/km","Race reps: 5×1.6 km @ 3:52/km, 90s jog @ 6:00/km",
             "Threshold: 3×3 km @ 3:50/km, 2 min jog @ 6:00/km","VO2/sharpen: 6×800 m @ 3:24/km, 2 min jog @ 6:00/km"]
        return lib[(w-24)%len(lib)], "quality"
    return {31:"Threshold: 4×1 km @ 3:50/km, 90s jog @ 6:00/km",32:"Sharpen: 3×1 km @ 3:48/km, 2 min jog @ 6:00/km",
            33:"Easy 8 km + 4×100 m strides"}[w], ("quality" if w<33 else "easy")

def thu(w):
    if w <= 4:   return "Easy 8 km", "easy"
    if w <= 13:
        # distance comes from qkm so the text can't drift from target_km when a rebuild
        # week overrides it (see QKM_OVERRIDE)
        k = qkm(w, "thu")
        if w in EASY_RETURN_WEEKS:  # no hill sprints in the first week back
            return f"Easy {k} km + 6×20s strides", "easy"
        return (f"Hill strides: easy {k} km + 8×15s hill sprints" if w % 2
                else f"Medium easy {k} km + 6×20s strides"), "easy"
    if w == 22:
        # Four days after an all-out half — the rotation would otherwise land 10 km of
        # MP here. Sunday is already easy for the same reason.
        return f"Medium-long {qkm(w,'thu')} km easy — 3 days after the mock half. KEPT AT 16 KM at his request, 13 Dec, where I had proposed cutting it to 12; the days either side are easy enough to carry it", "easy"
    if w <= 23:
        # FLOAT PACE 4:28/km on the MP tempos. The float is recovery that never stops
        # working: the point of these sessions is one continuous aerobic stimulus, so the
        # float has to be slow enough to shed a few beats and fast enough that the legs
        # never unload. 4:28 is ~30 s/km off MP (3:59) and sits between MP and easy
        # (4:50-5:05); a 6:00 jog would dump 20+ beats and split the session into two
        # separate tempos. At 4:28 the whole continuous block averages ~4:01/km, i.e. MP
        # start to finish. Do NOT reuse the alternating-K's 4:15 here - that float is
        # relief from THRESHOLD (3:50), so it is scaled to a faster work pace.
        # Session check: if HR falls more than ~8 beats across the float, it was too slow.
        lib=["MP tempo: 2×5 km @ 3:59/km (MP), 3 min float @ 4:28/km","Medium-long 16 km w/ middle 8 km @ MP",
             "MP tempo: 3×4 km @ MP, 2 min float @ 4:28/km","Medium-long 16 km easy + 8×15s hill sprints"]
        return lib[(w-14)%len(lib)], "quality"
    if w == 30:
        # Readiness test, 4 weeks out. Replaces the rotation's 2×8 km @ MP in the same
        # MP slot and on the same 22 km day, so nothing is reshuffled and it adds no
        # third hard day. At 3:50 this is no longer an MP rehearsal — it is an LT2
        # test, 12 km at threshold off 90s jog. That is the right question anyway: a
        # 2:48 needs MP to sit only ~9 s/km off threshold, which is an elite-durability
        # gap, and the gap is exactly his weak point. It is also the first validation of
        # the 3:50 T pace itself, which was set from wrist-HR reasoning in Oct 2026.
        return ("READINESS TEST: 4×3 km @ 3:50/km (LT2), 90s jog @ 6:00/km — "
                "PASS = all four on pace, rep 4 no slower than rep 1, HR flat at 172–176 "
                "across reps 2–4. Fading to 3:55+ by rep 3 means 3:59 MP is optimistic. "
                "↑ IF THE BLOCK HAS GONE WELL: 3:45/km is the stretch version — but that is "
                "~10K race pace, so 12 km of it asks for 45 min at a pace you can only hold for "
                "37:40. Only take it if the wk-25 and wk-29 alternating K's both felt controlled "
                "AND Sevilla came in under 1:22:30. Decide at the warm-up, not in advance, and "
                "bail to 3:50 after rep 1 if it is not there — a failed test tells you nothing"), "quality"
    if w <= 30:
        lib=["MP: 3×6 km @ 3:59/km, 3 min jog @ 6:00/km","Medium-long 18 km w/ 10 km @ MP",
             "MP: 2×8 km @ MP, 3 min float @ 4:28/km","Medium-long 17 km easy"]
        return lib[(w-24)%len(lib)], "quality"
    return {31:"Easy 8 km + 4×20s strides",32:"Easy 8 km + 6×20s strides",33:"Rest or easy 5 km"}[w], "easy"

# ---------------------------------------------------------------------------
# FUELLING PROGRESSION, written 15 Dec 2026 at his request ("I need sessions
# where I measure exactly how much water etc i take on and carbs, gels, etc").
#
# Two separate ladders, and ONLY ONE OF THEM MOVES IN ANY GIVEN SESSION. Raise
# the carb rate or the fluid rate, never both, or a bad day cannot be read.
#
# Carb ceiling arithmetic: 2:48 is 2.8 h, and 60-90 g/hr is 170-250 g. His
# gels are 40 g carb AND 100 mg caffeine, so the load cannot come from them
# alone - six would be 600 mg of caffeine against a sane bound near 400 mg at
# 69.5 kg. CAFFEINATED GELS ARE CAPPED AT TWO IN EVERY SESSION BELOW, taken
# pre-start and at ~90 min; everything else is caffeine-free gel, chews, or a
# carb drink at 60-70 g/L (isotonic - do not mix it stronger, a hypertonic
# drink slows gastric emptying and is itself a stitch trigger).
#
# Fluid ceiling: measured 0.87-1.03 L/hr in cool dry air on 14 Dec, so ~500
# ml/hr drunk keeps him inside 2%. 150 ml PER DRINK, never more, head level.
#
# Every session in the ladder is measured the same way - see MEASURE below.
# ---------------------------------------------------------------------------
MEASURE = ("MEASURE IT: weigh naked AND POST-VOID both ends (the 14 Dec pre-weigh included a pee and a "
           "bowel movement and cost the cleanest number of the block); carry a known volume and measure "
           "what comes back, so intake is carried minus returned rather than a guess; write down every "
           "gel with the clock time, the grams of carb and the mg of caffeine; record temperature and "
           "relative humidity at the start, by hand, because the watch records neither; and score the "
           "gut 1-5 every 30 min, noting the km if anything bites")

FUEL = {
    23: ("CONSOLIDATE THE DRINKING, add nothing. 500 ml/hr in 150 ml doses from km 1, which over ~1.7 h "
         "is about five drinks. Carbs stay at two caffeine-free 40 g gels, ~47 g/hr. The only question "
         "this session answers is whether the 150 ml rule holds when nothing else is new"),
    24: ("FIRST OUTING FOR THE CARB DRINK, which is the real fix for 14 Dec: if the fluid carries the "
         "carbohydrate he is not swallowing a gel AND water separately. 60 g/L, so 500 ml/hr is 30 g/hr "
         "from the bottle, plus one caffeinated gel pre-start. ~45 g/hr total over ~2.1 h, i.e. the "
         "same rate as wk 23 from a different delivery - the variable is the vehicle, not the load"),
    25: ("FIRST 60 g/hr AND THE FIRST CARBS EVER TAKEN AT MARATHON PACE. ~2.7 h, so ~160 g: drink at "
         "60-70 g/L through the easy 22 km, then one gel entering the MP block and one inside it. This "
         "is the session the whole ladder exists for - 3:59/km is where gut blood flow is lowest and "
         "nothing has ever been tested there. If it fails, it fails here with ten weeks to fix it"),
    # 26 lives in DAY_OVERRIDE (the 10K race), so its brief is written there, not here
    27: ("THE BIGGEST ABSOLUTE LOAD OF THE BLOCK: ~3.4 h at 70 g/hr is ~240 g, more carbohydrate than "
         "race day asks for, taken at easy pace where a bad outcome costs nothing. Two caffeinated "
         "gels maximum (pre-start and ~90 min); the other ~160 g comes from drink and caffeine-free "
         "gels. Fluid holds at 500 ml/hr - do not move both ladders"),
    28: ("REPEAT 70 g/hr at easy pace and change nothing. A rate is not established until it has worked "
         "twice; wk 27 is the attempt and this is the confirmation. If wk 27 went badly, this is where "
         "the retry happens rather than at 80 g/hr"),
    29: ("DRESS REHEARSAL - EVERYTHING EXACTLY AS TOKYO. Race-morning clock, race breakfast at the "
         "3 h gap, race kit, race shoes, 80 g/hr for 3 h (~240 g), 550 ml/hr, two caffeinated gels and "
         "no more, and the last 12 km at 3:59/km with the fuelling still going in. This is the only "
         "session all block that tests the whole system at once, and nothing new may appear after it"),
    30: ("HOLD, DO NOT PUSH. 70 g/hr and 500 ml/hr, both already proven twice. The taper is not where a "
         "rate goes up; it is where the proven one gets rehearsed until it is boring"),
    31: ("RACE MORNING IN MINIATURE: the Tokyo breakfast at the Tokyo gap, one gel 15 min out, one at "
         "~45 min, 500 ml/hr, and 8 km at MP on top of it. Short enough to cost nothing, complete "
         "enough to catch anything the dress rehearsal missed"),
    32: ("FINAL CHECK, minimum load. Race breakfast, one caffeinated gel pre-start, 500 ml/hr, nothing "
         "else. Confirming the routine still sits well six days out, not training anything"),
}

def sun(w):
    # via lr_for so the text can't drift from target_km when a week overrides its long run
    d=lr_for(w)
    txt={16:"28 km, last 8 km @ MP",18:"32 km, last 10 km @ MP",
        19:"30 km easy (recovery weekend — no MP)",
        20:"28 km easy — steady week, race is next Sunday",
        21:"TUNE-UP: Sevilla Half Marathon (all-out) · w/u 3 km, last 800 m @ ~4:10, then 4×100 m strides · c/d 3 km (itself lengthened from 1 km on 10 Dec to recover part of the missed Wednesday - post-race jogging is the one place volume in race week is genuinely free, and wk 22 Sunday is 30 km, so it doubles as flush) — THE WARM-UP was LENGTHENED from 2 km easy on 3 Dec evidence: rep 1 of that MP session opened at 141 bpm and climbed 27 beats to catch 3:59 pace. Off a short warm-up the first 3 km of the race will feel exactly like that, and the risk is not physiological - it is that it feels so bad he reads it as over-cooking and bails on a pace he can hold. FUELLING, settled 12 Dec once he said he ran his marathon on SIS gels every 40 min with no GI issue: ONE GEL 10-15 min before the gun and ONE AT ~45 MIN (so it lands ~11-12 km and is working from ~55 min to the line). NOT every 40 min - that is a marathon schedule, and in an 82 min race a third gel at 75 min has no time to be absorbed and is dead weight. Pre-start is the better of the two because it tops blood glucose at the gun with no fumbling at 3:53/km. SIS Go Isotonic needs no water, which is the whole point of choosing it over a station. Caffeine only if he has used the caffeine version before - race day is not where that starts. Fluid: a few mouthfuls at two or three stations, nothing carried; 6 Dec finished 3.22% down and the fix for that is arriving topped up, not drinking during an 82 min race",
        22:"30 km easy (post-race - keep it genuinely easy). THIS IS NOW THE DRINKING REHEARSAL FIRST AND THE CARB-RATE REHEARSAL SECOND, rewritten 14 Dec off the mock half. The half was not limited by his legs - he finished it saying there was more in them - it was limited by a side stitch that arrived with the first fluid at 7 km and never cleared. The chain behind it: jam sandwich and coffee at 07:45, roughly 90 min before the gun; a 100 mg caffeine gel mid-warm-up on top of that; then ~300 ml of water swallowed between 7 and 9 km at 3:53/km, which is exactly where gastric emptying is at its worst. The stomach was already full before the water arrived. So the most valuable thing this 30 km can produce is proof he can take fluid on the move without the stitch. PROTOCOL: 150 ml maximum per drink and never more, every 4-5 km starting from the FIRST one, sipped over 20-30 s with the head level - tipping the head back is what makes him swallow air. Drinking from km 1 while the stomach is calm is the entire point; waiting until he is thirsty repeats 14 Dec. Target 400-500 ml/hr, which at 150 ml a go is one roughly every 20 min. Carry 2 x 500 ml or run a loop past a stash. BREAKFAST 2.5-3 h BEFORE, not 90 min, and no coffee inside 3 h: the gel already carries 100 mg and coffee only adds gastric acid. CARBS, second priority on purpose: his gels are 40 g carb and 100 mg caffeine each, so one at 40 min and one at 100 min is 80 g in 2.6 h, about 31 g/hr. Modest by design, because the drinking is what is on trial. THE CAFFEINE CEILING IS NOW A REAL PROBLEM AND HAS TO BE SOLVED BEFORE WK 25: 2:48 is 2.8 h and 60-90 g/hr means 170-250 g of carbohydrate, which in 40 g gels is four to six of them and 400-600 mg of caffeine, against a sane upper bound near 400 mg at 69.5 kg. The rate Tokyo needs cannot be reached on these gels alone. He needs a caffeine-free carbohydrate source for most of the load - plain gels, chews or a carb drink - with the caffeinated ones held to two, pre-start and around 90 min. Weigh naked both ends and write the temperature and humidity down by hand.",
        23:"20 km easy — Christmas week, keep it light",
        24:"24 km easy — New Year week, ease back in",
        25:"32 km, last 10 km @ MP — ramp resumes",
        26:"28 km easy (recovery weekend — no MP)",
        27:"38 km easy — longest run of the block, pure time on feet, no MP",
        28:"32 km easy (recovery weekend — no MP)",
        29:"35 km, last 12 km @ MP (dress rehearsal)",
        30:"32 km easy — FINAL long run, keep it relaxed",
        31:"21 km, last 8 km @ MP",32:"18 km easy w/ 4×1 km @ MP",
        33:"RACE DAY — Tokyo Marathon · 2:48 target · 3:59/km · 6:24/mi · halfway 1:24:00"}
    t = txt.get(w, f"{d:g} km easy" + (" + last 4 km relaxed @ MP" if w == 12 else ""))
    # the fuelling ladder rides on the long run; no "<space>+" in this prose, it would
    # split the session string at _ADDON_SPLIT and read as a separate add-on
    if w in FUEL:
        t = f"{t} · FUEL: {FUEL[w]}. {MEASURE}"
    return t, ("race" if w in (21,33) else "long")

def sat(w):
    if w == 10: return "parkrun 5K — TIME TRIAL (fitness check) + w/u & c/d", "tt", 9
    if w == 13: return "10K TIME TRIAL or local race (fitness check) + w/u", "tt", 13
    if w == 33: return "Shakeout: easy 4 km + 4×100 m strides", "easy", 4
    return None, "easy", None

def qkm(w, which):
    if w in QKM_OVERRIDE: return QKM_OVERRIDE[w][which]
    if w <= 4:  return {"tue":10,"thu":8}[which]
    if w <= 13: return {"tue":13,"thu":11}[which]
    # TUESDAY DOWN 1 KM from wk 22 (14->13, 15->14). It is not lost: build_week's pool is
    # v - known, so every km taken off a quality day lands on Wed/Fri/Sat automatically and
    # the weekly total is unchanged. This is Cav's 17 Nov 2026 point — easy volume belongs
    # in a standalone easy run, not bolted onto the end of the hardest session of the week.
    # One km, not two: at 2 km the residual no longer covers a 3 km warm-up plus a cooldown.
    # Thursday is deliberately NOT cut — half its rotation states its own distance in the
    # text ("Medium-long 18 km w/ 10 km @ MP"), which note_wu skips, so changing thu_km
    # there would put the text and target_km out of step.
    if w <= 23: return {"tue":14 if w < 22 else 13,"thu":16}[which]
    if w <= 30: return {"tue":14,"thu":{24:24,28:24,30:22}.get(w,17)}[which]
    return {"tue":9,"thu":8}[which]

# The ankle work runs to Tokyo, not just through the comeback. The DOSE changes though:
# three heavy sessions a week is right while volume is moderate and wrong at 110-116 km,
# and nothing heavy goes near a race week. Stamped onto the days rather than hand-written
# into each note, because "every week" only survives if nothing has to be remembered.
#   wks 16-17  Mon + Fri          rebuilding, 2x
#   wks 18-20  Mon + Wed + Fri    the window with room for 3x
#   wk  21     Mon only           Sevilla on the Sunday
#   wks 22-23  Mon + Wed + Fri    back to 3x
#   wks 24-30  Mon + Fri          peak block: maintain strength, add no fatigue (3x5 heavy)
#   wks 31-32  Mon only           taper, maintenance, no plyometrics
#   wk  33     none               race week
RACE_WEEKS = (21, 26, 33)

def gym_for(w):
    if w == 33:         return (), ""
    if 31 <= w <= 32:   return ("Mon",), "GYM maintenance only — 3x5, no plyometrics"
    if w in RACE_WEEKS: return ("Mon",), "GYM G1-G6 light — race on Sunday"
    if 24 <= w <= 30:   return ("Mon","Fri"), "GYM G1-G6 maintenance — 3x5 heavy, low volume"
    if 18 <= w <= 23:   return ("Mon","Wed","Fri"), "GYM G1-G6"
    return ("Mon","Fri"), "GYM G1-G6"

# Named per day so the stamp on each session says which of the five it is; the detail
# lives in UPPER_BODY rather than being repeated into every day's note.
UPPER_DAYS = {"Mon": "BAR push", "Tue": "BAR light", "Wed": "BAR pull",
              "Thu": "BAR maintenance", "Fri": "BAR posture"}
# ONE-OFF SWAPS, by date: which weekday's bar session to run instead of this one's. The
# weekly template stays put - Monday is the push day because it is the only day with no
# run attached, and Wednesday is the pull day because the run is easy - so a week where
# the days shuffle is recorded here rather than by rewriting the template and quietly
# changing every week that follows. The value is the weekday whose session to borrow.
BAR_SWAP = {
    "2026-11-18": "Mon",   # his call: push today instead of pull
}

def upper_for(w):
    """Which days carry the downstairs bar work. Starts at wk 18: wk 17 is half logged
    already and stamping a new prescription onto days he has finished would make the log
    claim sessions that were never set. He has the page for the rest of wk 17."""
    if w == 17:
        # Added mid-week on 13 Nov 2026, when he asked for the basement work to be in the
        # plan rather than only on the page. Mon-Thu of this week are already logged, so
        # they stay as they were; Friday is still ahead of him and gets the real thing.
        return {"Fri": "BAR posture"}
    if w < 18 or w == 33:               return {}
    if w in (31, 32) or w in RACE_WEEKS: return {"Mon": "BAR posture", "Thu": "BAR posture"}
    return dict(UPPER_DAYS)

def bar_label_for(dow, iso):
    """The bar session a given date actually runs, after any one-off swap."""
    return UPPER_DAYS.get(BAR_SWAP.get(iso, dow))


def _stamp_rehab(w, days, dates=None):
    gym_days, gym_txt = gym_for(w)
    # Mobility stays twice daily while the dorsiflexion deficit is being closed, then
    # drops to once a day as maintenance. The isometrics fold into the gym work once the
    # heavy calf loading is established.
    tail = ("  +M1/M2 mobility (2x daily) +R1 isometrics" if w <= 20
            else "  +M1/M2 ankle mobility (daily)")
    upper = upper_for(w)
    for dow in DOW:
        txt, typ, km = days[dow]
        bar = upper.get(dow)
        iso = (dates or {}).get(dow)
        if bar and iso and iso in BAR_SWAP:
            bar = UPPER_DAYS.get(BAR_SWAP[iso], bar)
        if "+M1" in txt or "+M1/M2" in txt:
            # A hand-written day that already carries the mobility tail. It still needs
            # the bar stamp, which was added to the plan later than those notes were.
            if bar and "+BAR" not in txt:
                days[dow] = (txt + "  +" + bar, typ, km)
            continue
        for junk in ("  +S&C (easy-day session)", "  +S&C (hard-day session)",
                     "  +light S&C (taper)", "  +R1", " +R1"):
            txt = txt.replace(junk, "")
        txt = txt.rstrip()
        if dow in gym_days and "+GYM" not in txt:
            txt += "  +" + gym_txt
        if bar and "+BAR" not in txt:
            txt += "  +" + bar
        days[dow] = (txt + tail, typ, km)
    return days


def build_week(w):
    v=vol_for(w); lr=lr_for(w); reentry = w<=4
    if w in OFF_WEEKS:
        # Written off deliberately, so it reads as a plan rather than as seven missed
        # sessions. Nothing is carried over into the week either side — a week's training
        # can't be banked, and trying to make it up is what causes the damage.
        why = OFF_WEEKS[w]
        days = {d: (f"Off — {why}", "rest", 0) for d in DOW}
        days["Sun"] = (f"Off — {why}. Easy running resumes Monday; don't make this week up.",
                       "rest", 0)
        return days
    tue_txt,tue_type = tue(w); thu_txt,thu_type = thu(w); sun_txt,sun_type = sun(w)
    tue_km=qkm(w,"tue"); thu_km=qkm(w,"thu")
    # Volume comes back before intensity does — see EASY_RETURN_WEEKS.
    easy_return = w in EASY_RETURN_WEEKS and tue_type == "quality"
    if easy_return:
        tue_txt, tue_type = f"Easy {tue_km} km + 6×20s strides (first week back — no quality yet)", "easy"
    # Cooldowns capped from wk 19 on, residual to the warm-up — see note_wu's docstring.
    # Weeks already run pass None so regeneration can't rewrite the prescribed text.
    cdc = 1.5 if w >= 19 else None
    # A QUALITY DAY COSTS WHAT ITS PARTS COST, from wk 22. qkm's number was a target the
    # warm-up and cooldown were then stretched to fill, which is how wk 27 Tue ended up
    # with a 3 km cooldown and wk 30 Thu with 4.8 km — 4.8 km of shuffling after a 12 km
    # threshold test. Now the parts are chosen (3.5 km w/u, 4.5 before VO2, 1.2 km c/d)
    # and the day's target is their sum; qkm becomes the pool's input only. Nothing leaves
    # the week — the surplus lands on Wed/Fri/Sat, which is where Cav wanted it.
    # Wks 18-21 are excluded: they are hand-built day by day and already sum exactly.
    # Only where the session does NOT already spell its own w/u out. The alternating K's
    # (wks 25/29) do, and deriving their km anyway set the target to 16.7 against a text
    # still reading 4.5 + 12 + 1.5 = 18. Those two also dodged the sum audit, because the
    # "no jogs" clause sits between the w/u and c/d where the check expected a jog figure.
    tue_parts = thu_parts = None
    if w >= 22:
        if tue_type == "quality" and "w/u" not in tue_txt:
            tue_parts = C.split_for(tue_txt)
            if tue_parts: tue_km = round(sum(tue_parts), 1)
        if thu_type == "quality" and "w/u" not in thu_txt:
            thu_parts = C.split_for(thu_txt)
            if thu_parts: thu_km = round(sum(thu_parts), 1)
    tue_txt = C.note_wu(tue_txt, tue_type, tue_km, cd_cap=cdc, parts=tue_parts)
    thu_txt = C.note_wu(thu_txt, thu_type, thu_km, cd_cap=cdc, parts=thu_parts)
    sat_txt,sat_type,sat_fixed = sat(w)
    days={}
    # BJJ — SCHEDULED, NOT SQUEEZED INTO THE GAPS (added 22 Oct 2026, his decision).
    # Friday is the only day of the week with nothing hard behind it: Mon sits in front
    # of Tue quality, Wed in front of Thu quality, Sat in front of the long run. In wk 14
    # the two sessions landed on Mon and Wed — the two worst squares — and both quality
    # days showed it (Tue capped at 176 with maximal RPE at 85% HRR; Thu drifted +7 bpm
    # between reps at an identical 3:59/km). So: Fri is the main session, Mon is drills.
    # NO LIVE SPARRING FROM WK 15, his own rule — he stops once the weeks reach 80-90 km,
    # and wk 15 is the first at 84. It is ONE-WAY: wks 17/21/23 dip back to 76/68/76 but
    # sparring does not resume, because coming back to live rounds deconditioned, against
    # partners who never stopped, is when people get hurt — and wk 21 is Sevilla week.
    # Drilling is roughly a third of the systemic cost of sparring, not zero, so it still
    # gets a slot and still never precedes a quality day. The Friday S&C moves to Monday
    # to pair with it: both low-intensity, and Fri was otherwise carrying a run, S&C and
    # two hours of mat time. Expect this to fall back to Friday-only in the peak block —
    # at 107-116 km with 32-38 km Sundays the week runs out of days.
    mon_txt = "Rest" if (reentry or w==33) else "Rest / mobility (full rest day)"
    if 15<=w<=30 and not reentry:
        mon_txt = "Rest from running · BJJ drills/technical, no live rounds  +S&C (easy-day session)"
    days["Mon"]=(mon_txt,"rest",0)
    if 4<=w<=30:
        tue_txt += "  +S&C (easy-day session)" if easy_return else "  +S&C (hard-day session)"
    # Max 2 hard days/week: Thu is quality only when Sunday's long run is easy and there's no Sat TT
    hard_sun = sun_type == "race" or w in HARD_LR
    if thu_type == "quality" and (hard_sun or w in TT_WEEKS):
        thu_txt, thu_type = f"Medium-long {thu_km} km easy", "easy"
    # Size the pool off what the quality days actually COST, which is the override's km
    # wherever a week hand-sets one — not qkm's. They diverged the moment Tuesday's target
    # dropped by 1 km (wk 30 hand-sets Tue at 15, so the week gained a km that nothing had
    # taken off; wk 26 lost one the same way), and the weeks silently stopped summing to
    # their own volume target.
    # From wk 18 only. Earlier weeks are the record of what was actually prescribed, and
    # several of them swap days (DAY_SWAPS), which means DAY_OVERRIDE["Tue"] is not
    # necessarily the week's Tuesday quality session — reading its km as the quality cost
    # moved three past weeks' totals when this was applied to them.
    _ov = DAY_OVERRIDE.get(w, {}) if w >= 18 else {}
    tue_cost = _ov["Tue"][2] if "Tue" in _ov else tue_km
    thu_cost = _ov["Thu"][2] if "Thu" in _ov else thu_km
    tue_is_quality = (_ov["Tue"][1] if "Tue" in _ov else tue_type) == "quality"
    known=lr+tue_cost+thu_cost+((sat_fixed or 0) if w in TT_WEEKS else 0)
    if w==33: known=0
    pool=max(v-known,0)
    if reentry:
        wed_km=round(pool*0.55); fri_km=max(pool-wed_km,0); sat_km=0
    elif w in TT_WEEKS and sat_fixed:
        # Saturday's distance is set by the test, so the residual that would normally
        # land there has nowhere to go and silently vanished — the week's days stopped
        # summing to its own target_km. Split the pool between Wed and Fri instead.
        fri_km=round(pool*0.40); wed_km=max(pool-fri_km,0); sat_km=0
    else:
        # RECOVERY DAY IS WEDNESDAY from wk 19 (Cav's call, 17 Nov 2026). Wednesday sits
        # 24 h after Tuesday's quality, so it gets the week's shortest run; Friday takes
        # the volume Wednesday used to carry. The cost is real and worth stating: Friday
        # was the protected short day in front of Sunday's long run, and it no longer is.
        # Saturday stays the buffer, which is why the long run is still not run off the
        # back of the week's biggest easy day.
        if w >= 19 and tue_is_quality:
            wed_km=round(pool*0.28); fri_km=round(pool*0.40)
        else:
            fri_km=round(pool*0.28); wed_km=round(pool*0.40)
        sat_km=max(round(pool-fri_km-wed_km,1),0)
    # NO STRIDES ON WEDNESDAY from wk 19. Wednesday sits 24 h after Tuesday's quality and
    # already carries the gym block; 6x20s of near-sprinting is a second dose of fast
    # running on the one day of the week that should be purely aerobic. Strides stay on
    # Saturday, where they do their real job — priming the legs before the long run.
    wed_strides = "" if (reentry or w >= 19) else " + 6×20s strides"
    # THE RECOVERY RUN FOLLOWS THE HARD DAY, not the calendar. Normally that is
    # Wednesday, after Tuesday's quality. But wk 30 hand-sets Tuesday to an easy 15 km so
    # that Thursday's readiness test is the week's priority — there the hard day is
    # Thursday and the recovery belongs on Friday, exactly as it did before. Checking
    # tue_type alone would get that wrong, because the override has not been applied yet.
    wed_recovery = (not reentry) and w >= 19 and w != 33 and tue_is_quality
    if wed_recovery:
        wed_txt=f"Recovery {wed_km} km easy — 5:35-6:05/km, 24 h after quality"
        wed_type="recovery"
    else:
        wed_txt=f"Easy {wed_km} km"+wed_strides
        wed_type="easy"
    if reentry:
        fri_txt,fri_type,fri_kmv=f"Easy {fri_km} km","easy",fri_km
    elif w==33:
        fri_txt,fri_type,fri_kmv="Rest","rest",0
    else:
        # Friday carries the volume now that Wednesday is the recovery day; it keeps the
        # BJJ, which still has no quality day behind it.
        _fri = f"Easy {fri_km} km" if wed_recovery else f"Recovery {fri_km} km easy"
        if 15<=w<=30:
            # S&C moved to Mon; this is the week's main mat session, drills only
            fri_txt=f"{_fri}  +BJJ (drills only — no live rounds)"
        else:
            fri_txt=_fri+("  +light S&C (taper)" if 31<=w<=32 else "  +S&C (easy-day session)")
        fri_type,fri_kmv=("easy" if wed_recovery else "recovery"),fri_km
    if reentry:
        sat_txt,sat_type,sat_kmv="Rest","rest",0
    elif sat_txt is None:
        sat_txt=f"Easy {sat_km} km + strides"; sat_kmv=sat_km
    else:
        sat_kmv=sat_fixed if sat_fixed else sat_km
    if 5<=w<=30:
        # The split-run tag follows the volume: Friday once Wednesday is the recovery day.
        if v>=98:
            if wed_recovery: fri_txt+="  (double: split AM/PM)"
            else:            wed_txt+="  (double: split AM/PM)"
        if v>=108: sat_txt+="  (double)"
        if v>=114: tue_txt+="  (PM easy double)"
    days["Tue"]=(tue_txt,tue_type,tue_km); days["Wed"]=(wed_txt,wed_type,wed_km)
    days["Thu"]=(thu_txt,thu_type,thu_km); days["Fri"]=(fri_txt,fri_type,fri_kmv)
    days["Sat"]=(sat_txt,sat_type,sat_kmv); days["Sun"]=(sun_txt,sun_type,round(lr,1))
    for a,b in DAY_SWAPS.get(w,()):
        days[a],days[b]=days[b],days[a]
    for dow,spec in DAY_OVERRIDE.get(w,{}).items():
        # Hand-written weeks go through the same arithmetic as generated ones. They did
        # not before, and all five sessions whose parts failed to sum to their own
        # target_km were in here — wk 18 Tue was out by 2.25 km (12 on the sheet against
        # 4.0 reps + 0.75 jogs + 3.0 w/u + 2.0 c/d = 9.75). A spec that spells w/u out
        # itself is left alone, which is how a day already run keeps the text it was
        # prescribed with.
        t, ty, k = spec
        if ty == "quality" and "w/u" not in t:
            t = C.note_wu(t, ty, k, cd_cap=cdc)
        days[dow]=(t, ty, k)
    # Wks 16-20 carry the ankle rehab every single day, run days included. Stamping it
    # here rather than writing it into each note is the only way it does not get dropped
    # from half of them: "daily" has to mean daily or the mobility work does nothing.
    if w >= 16:
        # The dates go in so a one-off BAR_SWAP can name a single day rather than a
        # weekday. build_week works in weekdays; the swaps are calendar events.
        _mon = START + timedelta(days=(w - 1) * 7)
        days = _stamp_rehab(w, days,
                            {d: (_mon + timedelta(days=i)).isoformat()
                             for i, d in enumerate(DOW)})
    keep=KEEP_ONLY.get(w)
    if keep:
        why=KEEP_ONLY_WHY.get(w)
        for dow in DOW:
            # days already resting keep their own wording; only real sessions are cleared
            if dow not in keep and days[dow][1]!="rest":
                days[dow]=(f"Rest — {why}" if why else "Rest","rest",0)
    return days

def focus(w):
    return {6:"🎪 Lost Village — planned week off",7:"Back from the break — rebuild, no quality",
            10:"5K time trial Wed, then Ibiza 24-26 Sep",13:"10K time-trial checkpoint",
            21:"Half tune-up (calibrate goal)",23:"🎄 Christmas week — deliberate holiday dip",
            24:"🎆 New Year week — easing back in",25:"Ramp resumes (from the day after NYD)",
            28:"Peak volume week",
            30:"✅ 4×3 km readiness test — last call to confirm or move the goal",
            29:"Peak long run",33:"RACE WEEK"}.get(w, "Cut-back / recovery week" if w in (4,17) else "")

DOW=["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]

def content():
    return {
        "shoes": {
            "intro": "Rotating rather than wearing one pair out is the point — varying the "
                     "loading pattern is associated with materially lower injury risk, and that "
                     "matters more at 90-116 km/wk than which model you pick. The GT-2000 15 "
                     "(new, 30 Oct) and the Clifton 9 (447 km) carry the comeback between them. "
                     "Mileage below is counted off the plan, not typed in. Five pairs to the "
                     "start line. Rotating rather than "
                     "wearing one pair out is the point — varying the loading pattern is "
                     "associated with materially lower injury risk, and that matters more at "
                     "90-116 km/wk than which model you pick. Every session on the plan is "
                     "tagged with its shoe.",
            "headers": ["Shoe", "Used for", "km from here", "Total at Tokyo", "Status"],
            "rows": shoe_rows(),
            "note": "The racer is the Metaspeed Sky Tokyo (red/black/white, 42), arriving Sat 28 Nov. "
                    "It holds its bounce for ~250-300 km and the model is discontinued, so there is no "
                    "cheap second pair: it appears %d times and never on an easy run. It beds in "
                    "backwards — strides only on arrival day, Wk 19 Sat (~1 km), the MP reps only on "
                    "Wk 20 Thu (9 km at 3:59, the pace it will actually race at), the sharpener reps "
                    "only on Wk 21 Tue (4 km), then Sevilla on 13 Dec, the Wk 29 dress rehearsal, and "
                    "Tokyo. "
                    "Warm-ups and cool-downs stay in trainers. NOT the Wk 18 long run: a 38.7 mm "
                    "plated stack at easy pace, on the longest run since the injury, is two new "
                    "variables at once on an ankle still 1 cm down on dorsiflexion. "
                    "Owning it from November rather than January is deliberate — a bad fit turns up "
                    "at the half and not three weeks out, since super shoes change calf and Achilles "
                    "loading noticeably and not everyone gets on with a given geometry. "
                    "Log mileage per pair in Strava (assign gear to each activity); most "
                    "worn-shoe injuries happen because nobody was counting." % race_shoe_outings(),
        },
        "paces": {"headers": ["Zone", "per km", "per mile", "Use"], "rows": [
            ["Recovery", "5:35–6:05", "8:59–9:47", "Easy shakeouts, doubles, day-after"],
            ["Easy / aerobic", "5:00–5:35", "8:03–8:59", "Bulk of weekly volume (incl. doubles)"],
            ["Long-run easy", "4:55–5:30", "7:55–8:51", "Long-run base portions"],
            ["Marathon (MP)", "3:59", "6:24", "Race pace — MP blocks & long-run finishes"],
            ["Threshold (T)", "3:50–3:55", "6:10–6:18", "Tempo / cruise intervals — HR 172–176, not pace-led"],
            ["10K pace", "3:46", "6:04", "Longer VO2 / race sharpeners"],
            ["Interval (I, 5K)", "3:35–3:40", "5:46–5:54", "VO2 max reps"],
            ["Strides", "~3:10 feel", "relaxed-fast", "20s pickups, not a workout"]],
            "note": "T/10K/I paces come from the 3 Oct time trial — 18:22 actual, Strava GAP 3:41/km = 18:25 flat-equivalent, VDOT ~54.8 — NOT from the 2:48 goal. Training paces have to match the engine you have, and goal-anchored threshold work is just racing in disguise. Moving the goal 2:50 → 2:48 therefore moved ONE row: MP, 4:01 → 3:59. Threshold, 10K and interval paces are unchanged, because your physiology did not change when the target did. HR TARGETS BELOW ARE PROVISIONAL — every HR figure anchoring them came from a wrist optical sensor, which under-reads and cadence-locks on exactly the hard efforts that matter. Re-establish them with the chest strap before trusting any bpm number. Recalibrate pace at the Wk-21 half. Run easy days and ALL doubles genuinely easy — conversational. Max 2 hard days per week: "
                    "Tue quality plus EITHER the Thu session OR a Sunday MP long run — never both. Hard "
                    "long-run weekends always alternate with easy ones."},
        "checkpoints": {
            "intro": "2:48 is the A-goal, and it is a number with a reason: Boston's 18-34 standard is 2:55, but the 2027 cut-off came in 5:17 UNDER that, so 2:49:43 was the real entry time. 2:48 buys ~2 min of margin against a cut-off that moves every year (6:51 in 2025, 5:29 in 2024). 2:50 would have missed by 17 seconds. The 3 Oct 5K read 18:22 on a net -60 m course; Strava GAP puts it at 3:41/km = 18:25 flat, so a genuine PR by ~57s and VDOT ~54.8 — which is a ~2:56 engine on the Daniels tables, not yet a 2:48 one. Two things have to move: the engine, and the mileage behind it — 13 weeks in, the average is ~43 km/wk against a 116 km peak, and under-trained runners finish well behind what a 5K says they are worth. The mileage IS the plan; the engine follows it. "
                     "Don't lock race-day pace until the Wk-21 half.",
            "headers": ["Wk / date", "Test", "On-track for 2:48", "If short — likely target"], "rows": [
                ["Wk 11 · Sat 3 Oct ✓", "5K TT — 18:22 (GAP 18:25, PR by ~57s)", "done", "VDOT ~54.8 · ~2:56 engine — mileage is the gap to 2:48"],
                ["Wk 13 · Sat 17 Oct — VOID", "10K TT — 39:22 raw · ~37:36-38:11 corrected", "≤ 37:20", "Not a measurement, but corrected it corroborates the 5K. Next honest test is Sevilla."],
                ["Wk 21 · Sun 13 Dec", "Half-marathon — Sevilla Half, signed up",
                 "≤ 1:22:00 · 3:53/km · 6:15/mi",
                 "1:22:00–1:22:30 live but tight · 1:22:30–1:23:30 needs everything to go right, decide at Wk 30 · >1:23:30 → re-target 2:52–2:55"],
                ["Wk 30 · Thu 11 Feb", "4×3 km @ 3:50/km (LT2), 90s jog @ 6:00/km — readiness test",
                 "All four on pace, rep 4 ≥ rep 1, HR flat 172–176",
                 "Fading to 3:55+ by rep 3 → LT2 isn't at 3:50, so run Tokyo at 2:52–2:55"],
                ["Race · 7 Mar", "Marathon", "2:48 = 3:59/km · halfway 1:24:00", "Start at CONFIRMED pace. Even splits."]],
            "notes": [
                "WK-13 10K IS VOID AS A TEST, BUT IT IS NOT A BAD SIGN (17 Oct, 39:22). Four confounders, all disclosed: ~7 pints the night before, diarrhoea during the warm-up, 23-24°C AND 80-90% humidity. The humidity is the one that matters most and was learned last: at 23.5°C/85% the dew point is 20.8°C and the wet bulb 21.6°C, so temp+dewpoint = 144°F, which sits in the 3.0-4.5% band. That is 71-106s over 10K, giving a corrected 37:36-38:11 against a 5K-predicted 38:18 (Riegel 1.06) — i.e. the corrected time MATCHES OR BEATS the prediction across the whole band, with the alcohol and GI handicaps still unaccounted for on top. So: too many uncontrolled variables to read a number off it, but it corroborates VDOT 54.8 rather than undercutting it. The HR (164 avg) was wrist-only and should be ignored outright. Do NOT re-run it — Sevilla on 13 Dec is the next honest test, and it will also be the first hard effort of the block run in cool conditions.",
                "SEVILLA PACING — the number is 1:22:00, and it is not just read off a Riegel table. 2:48 off an ORDINARY conversion needs about 1:20:45 of half fitness tapered and at peak; Sevilla is neither. Two things offset: wks 22-33 are the marathon-specific ones and a well-run twelve weeks there is worth ~1.5%, while racing untapered off a 68 km week costs ~1%. Net: 1:22:00 in December plus an ordinary twelve weeks arrives at 2:48 needing nothing exotic in March. Even-split pacing, per km / per mile / 5K / 10K / 15K / 20K: 1:21:30 = 3:52 / 6:13 / 19:19 / 38:38 / 57:57 / 1:17:16 · 1:22:00 = 3:53 / 6:15 / 19:26 / 38:52 / 58:18 / 1:17:44 · 1:22:30 = 3:55 / 6:18 / 19:33 / 39:06 / 58:39 / 1:18:12 · 1:23:30 = 3:57 / 6:22 / 19:47 / 39:35 / 59:22 / 1:19:09. DO NOT TRY TO PACE THE BANDS — 1:21:30 and 1:22:30 are 3 s/km apart, which is finer than anyone paces or than the chip timing resolves. Run 3:53 and let the clock sort it out. The one hard rule: do not go out at 3:50 and fade. A faded half is a contaminated data point — you will not know afterwards whether you were 1:22:30 fit or 1:21:00 fit and blew up, and the whole value of this race is that it is the first clean read of the block. Run 3:53 to 15 km, then spend whatever is left: Zaragoza was a negative split, so he can do this, and 1:21:30 off a strong last 6 km is worth more than 1:21:30 off a fade. CHECKPOINT RULE, and a warning about it. The plan was: ignore HR for 4 km, then at 5 km (~19:35 off a 3:55 start) HR <=173 means wind down to 3:51-3:52 from 10 km, 174-176 means hold 3:55 for about 1:22:30, and >=177 means ease to 3:58 and take 1:23:30. THE STRAP MAY NOT BE THERE TO READ. On 6 Dec it failed from minute zero, not mid-run - the whole 28 km tests as wrist-optical (mean delta-HR 0.228/s, 86.7% of samples identical) against 0.518 and 56.2% on 3 Dec with the strap confirmed working. Wrist optical is the one thing that cannot do this job: it lags and smooths hardest in exactly the first hard kilometres the rule reads. So fix it this week (battery first, then wet the electrodes, then replace the strap) and if it is not trustworthy by Saturday, run the RPE version instead: through 5 km the pace should feel like it could go on roughly forever, not like a hard effort being held. If 3:55 already feels like work at 5 km, that is the >=177 branch - ease to 3:58. If he is having to hold himself back, that is the <=173 branch. Breathing is the cue, not the legs: at half pace the legs lie early and the breath does not. REVISED 8 Dec - START AT 3:53, not the 3:55 recommended on 4 Dec. That caution was priced off his own doubt about holding 3:53 and off 3 Dec feeling hard, and Tuesday undercut both: conversational at 3:51, finishing a rep at 73.7% HRR, is not a man near his limit. The revision is deliberately modest and 3:51 is NOT on the table, because 1 km reps off 90 s jogs say little about 82 continuous minutes, and the longest continuous sub-4:00 effort anywhere in this block is still 3 km. The checkpoint bands stand and now carry more headroom than when they were written. THE TWO TIME TRIALS THIS NOTE SHOULD HAVE BEEN BUILT ON, added 8 Dec after he pointed out they existed - this note was reasoning from VDOT off interval sessions while two actual time trials sat in the log. 5 km, 3 Oct: 18:22 for 5.02 km (3:39/km), splits 3:37 / 3:43 / 3:49 / 3:38 / 3:25, finishing 175.7 and peaking 183. 10 km, 17 Oct: 39:22 for 10.02 km (3:55/km), splits 3:59 / 3:59 / 3:56 / 3:57 / 3:55 / 3:57 / 3:57 / 3:59 / 3:48 / 3:47, HR flat at 166-167 through km 3-8 then 170.6 and 172.5, finishing 173.6. NEITHER WAS MAXIMAL AND BOTH CLOSED FASTEST. The 10 km in particular sat at 79% HRR for six kilometres and then ran its two quickest splits last - that is a tempo with a finish, not a race. Naive Riegel gives 1:23:04 off the 10 km and ~1:24 off the 5 km, and BOTH ARE FLOORS, not ceilings: non-maximal, solo, untapered, and eight to ten weeks before an I-pace that has since moved 3:33 to 3:26. Caveat that matters: both streams test WRIST-OPTICAL (0.152/88.9% and 0.132/89.7%), so the heart rates are smoothed and the peaks underread, which is exactly the evidence the non-maximal claim leans on. The pacing evidence is independent of that and says the same thing. THE REAL VALUE: he has already run 10 km continuously at 3:55 with a negative split and something left. Sevilla asks for 21.1 km at 3:53. That is a genuine extrapolation, but it is an extrapolation from half the distance at the pace, which is a far better foundation than this note had on 4 Dec when the longest continuous sub-4:00 effort on record looked like 3 km.",
                "BOSTON: hitting the standard does not get you in. The 2027 cut-off was 5:17 under, so 18-34 men needed 2:49:43 against a 2:55 standard, and ~8,000 qualifiers who beat the standard were still rejected. That is why the target is 2:48 and not 2:50. Two things soften it: the BAA now draws ~1,000 places at random from qualifiers who missed the cut-off, and your age group is set by your age on BOSTON race day (Apr 2028), not on race day in Tokyo — so turning 35 before then would drop the standard to 3:00 and change this whole target.",
                "Peak ~116 km — weekly volume is the biggest lever for marathon time, and the extra should be EASY km (your endurance lags your speed).",
                "Rest days are Monday (always) and Saturday in the re-entry weeks; race-week Friday rest is the one exception.",
                "Hard long runs alternate with easy ones — never two hard long-run weekends in a row, and the weekends before/after the Wk-21 half are easy.",
                "Wk 23 (Christmas) and Wk 24 (New Year) are a deliberate holiday dip — volume drops to ~76-88 km so the block doesn't fight the festive season. The ramp resumes from Wk 25, the week starting the day after New Year's Day.",
                "Injury risk is about ramp rate, not the ceiling — ~7–10% weekly steps; respect cut-back weeks (4,10,17) and the holiday dip (23,24).",
                "Wk 6 is Lost Village — a planned week off, not a missed week. Wk 7 comes back at 45 km with no quality session; volume returns before intensity does. Do NOT try to make up Wk 5 or Wk 6 — the rebuild already accounts for both.",
                "Re-planned Wk 20 Aug: the original ramp assumed ~56 km/wk by Wk 5, but weeks 1-5 actually averaged ~40. The new curve rebuilds from that, reaching the same 116 km peak at Wk 28 instead of Wk 27 — still 5 weeks out from the race.",
                "If 116 km proves unrealistic, the ~105 km version is still solidly sub-3."]},
        "strength": C.strength("1–13", "14–30", football=False,
                               rehab=REHAB_BLOCKS + UPPER_BLOCKS),
        "warmup": C.warmup(niggle_note="Given the outside-left-ankle/Achilles soreness flagged in week 1, "
                                        "the banded eversion work and single-leg balance in this routine "
                                        "aren't optional extras for you right now — do them every session "
                                        "regardless of whether it's currently bothering you."),
        "fuel": C.fuel(football=False, volume_note="it matters more with 100+ km weeks", bodycomp=True, sweat=C.FUEL_FLUID_CAV),
        "research": C.RESEARCH_NOTES,
        # The bar routine as structured rows, for the day view. The reference table in
        # "strength" is generated from the same data, so they cannot disagree.
        "bar": bar_content(),
        # Cav only. Nobody else in the dashboard is chasing the six star medal, and the
        # entry routes below are keyed to HIS time, HIS age band and HIS residency.
        "majors": {"intro": MAJORS_INTRO,
                   "races": {"headers": ["Race", "Next realistic", "How you get in",
                                         "Entry / qualifying window", "Where you stand"],
                             "rows": MAJORS_RACES},
                   "windows": {"headers": ["Opens", "Race", "The door",
                                           "What to do, and what goes wrong"],
                               "rows": MAJORS_WINDOWS},
                   "plan": {"headers": ["Year", "Races", "Why this pairing"],
                            "rows": MAJORS_PLAN},
                   "backup": {"headers": ["Option", "Date", "Gap after Tokyo", "The read"],
                              "rows": MAJORS_BACKUP},
                   "rules": {"headers": ["Rule", "Detail"], "rows": MAJORS_RULES}},
        "diet": {
            "intro": "Starting at 71 kg, aiming to bank a few kg of surplus before volume climbs into the "
                     "90–116 km/wk range — better to arrive there with some reserve than fight a deficit on "
                     "top of high mileage. A lean, slow surplus so the gain is mostly muscle/glycogen, not "
                     "fat you then have to carry up every long run.",
            "targets": {"headers": ["Metric", "Target", "Why"], "rows": [
                ["Daily surplus", "+300–500 kcal above maintenance",
                 "Slow, controlled gain — a fast surplus is fat gain you carry through 116 km weeks"],
                ["Protein", "1.8–2.2 g/kg (≈130–155 g/day at 71 kg)",
                 "Muscle repair & retention while running volume climbs"],
                ["Carbs", "6–10 g/kg on big days (≈425–710 g)",
                 "Fuels the work AND is what actually makes a surplus achievable at this mileage"],
                ["Rate of gain", "~0.25–0.5 kg/week",
                 "Faster than this risks fat gain with little functional benefit"],
            ]},
            "additions": {"headers": ["Add-in", "Why it earns its place", "Easy way in"], "rows": [
                ["Whole milk", "Cheap calories + protein + calcium, easy to drink in volume",
                 "Big glass with breakfast, in the post-run smoothie, on cereal"],
                ["Banana", "Fast carbs + potassium, hides well in smoothies",
                 "1–2/day — pre-run, in smoothies, with peanut butter"],
                ["Peanut butter", "Very calorie-dense (~190 kcal/tbsp), easy to add anywhere",
                 "Toast, banana, oats, or a spoon straight from the jar post-run"],
                ["Summer fruit (berries, stone fruit)", "Micronutrients + easy extra carbs without a fibre overload",
                 "Snacks, with yoghurt, blended into smoothies"],
                ["Sunflower seeds", "Calorie-dense, healthy fats + magnesium/vitamin E for recovery",
                 "Sprinkle on porridge/salads, handful as a snack"],
                ["Creatine (5 g/day)", "Supports strength work and may aid recovery/lean gain; cheap, well-studied",
                 "5 g daily, any time — doesn't need to be around training"],
                ["Greek yoghurt", "Protein-dense and versatile", "With fruit/granola, or as a smoothie base"],
                ["Olive oil / nut butters", "Dense calories without a huge volume of food",
                 "Drizzle on food, extra spoon in smoothies"],
            ]},
            "smoothie": {
                "title": "Go-to mass-gain smoothie · ~700–800 kcal, ~40 g protein",
                "ingredients": ["300 ml whole milk", "1 banana", "2 tbsp peanut butter",
                                 "1 cup mixed summer fruit / berries", "1 tbsp sunflower seeds",
                                 "1 scoop protein powder (optional)", "5 g creatine",
                                 "Handful of oats (optional — extra carbs + thickness)"],
                "note": "Drink it alongside a meal, not instead of one — a smoothie goes down easily on top "
                        "of normal eating without feeling 'full', which is exactly the point when chasing a surplus.",
            },
            "meals": {"headers": ["Time", "Suggestion"], "rows": [
                ["Wake-up", "Big glass of whole milk + a banana, or straight into breakfast if training early"],
                ["Breakfast", "Porridge made with whole milk, banana, peanut butter, sunflower seeds + honey — "
                              "or eggs on toast with avocado + a glass of milk"],
                ["Mid-morning", "Mass-gain smoothie (see recipe), or Greek yoghurt + granola + summer fruit"],
                ["Lunch", "Big carb base (rice/pasta/potatoes) + protein (chicken/fish/tofu/beans) + veg + olive oil"],
                ["Pre-run (PM sessions)", "Banana + toast + jam, or a small carb-heavy snack 60–90 min before"],
                ["Post-run", "Recovery meal within ~60 min: carbs + 20–30 g protein — a milk-based smoothie, "
                             "or a proper meal if timing allows"],
                ["Dinner", "Protein + carbs + veg — a bigger portion than feels 'normal'; this is where most "
                          "of the surplus should land"],
                ["Before bed", "Greek yoghurt + peanut butter, or a glass of milk + a handful of nuts — "
                               "slow-digesting protein/calories overnight"],
            ]},
            "notes": [
                "Weigh in weekly (same day, same conditions) — trust the 2–3 week trend, not daily noise.",
                "If the scale isn't moving after 2 weeks of genuinely trying, add another 200–300 kcal/day rather than overcorrecting hard.",
                "Once volume gets into the 90+ km/wk range (~Wk 15–16 onward) appetite usually rises on its own — "
                "the surplus gets easier to hit, and the challenge shifts to not falling behind on recovery.",
                "General sports-nutrition guidance, not individualised medical advice — adjust to how your body actually responds.",
            ],
        },
        "layover": {
            "intro": "Long-haul connection through Beijing (PEK) on the way to Seoul, ~04:00-18:50 on the "
                     "ground. Long run gets done mid-layover instead of losing the day to travel — British "
                     "passport, so no advance visa needed for either stop: China's 30-day visa-free entry "
                     "(in effect through 31 Dec 2026) or the 240-hour transit rule covers Beijing, processed "
                     "at a dedicated counter on arrival; Korea's K-ETA is waived for UK passports through "
                     "31 Dec 2026, so nothing needed there either unless leaving the terminal, in which case "
                     "it's just the free digital e-Arrival Card.",
            "schedule": {"headers": ["Time", "What"], "rows": [
                ["04:00-04:45", "Land, visa-free entry counter"],
                ["04:45-05:00", "Customs, drop bag at T3 2F left-luggage — free for visa-free transit passengers"],
                ["05:00-05:35", "Airport Express + taxi to Olympic Green"],
                ["05:35-05:55", "Change, warm up"],
                ["05:55-07:40", "Long run — Olympic Forest Park loop(s), ~15-16 km"],
                ["07:40-08:00", "Cooldown/stretch"],
                ["08:00-08:45", "Shower/change (day-use hotel near the park, booked on Ctrip/Meituan same-day) + food"],
                ["08:45-09:00", "Subway to Line 8 (Olympic Sports Center station)"],
                ["09:00-10:00", "Shichahai/Houhai — lake, hutongs"],
                ["10:00-10:45", "Nanluoguxiang — hutong walk, food stalls"],
                ["10:45-11:30", "Jingshan Park — panoramic view over the Forbidden City roofs"],
                ["11:30-12:30", "Tiananmen Square / Qianmen — walk the square, lunch"],
                ["12:30-13:00", "Buffer / extra wandering"],
                ["13:00-13:45", "Subway/taxi back toward the airport"],
                ["13:45-14:30", "Arrive airport, retrieve bag"],
                ["14:30-15:15", "Check-in, security, exit immigration"],
                ["15:15-18:50", "Buffer / boarding"],
            ]},
            "notes": [
                "One line (Line 8) covers Olympic Green → Shichahai → Nanluoguxiang → Jingshan Park → Qianmen — "
                "no transfers, ~13 min Olympic Green to the hutongs.",
                "Skips the Forbidden City itself (needs a pre-booked ticket, easy to get caught out on short "
                "notice) — Jingshan Park gives the classic skyline shot without the queue/booking risk.",
                "Beijing in mid-August is hot and humid even early — lows ~22-24°C at 6am — hydrate well before "
                "the run, not just during.",
                "Day-use hotel rate near Olympic Green wasn't confirmed in advance research — estimated "
                "¥150-350 (~€20-45) by extrapolating from nightly rates; check live prices on Ctrip/Meituan "
                "on the ground.",
                "Assumes both legs route through PEK (Capital), not PKX (Daxing) — Daxing is much further from "
                "Olympic Green and would blow this schedule; double-check the boarding pass.",
            ],
        },
        "tips": [
            ["Volume is the big lever", "Marathon time tracks weekly mileage more than any other trainable factor — that's why the peak is ~116 km. Add it as EASY km."],
            ["Doubles > longer hard runs", "Two short easy runs add volume with less injury risk than lengthening workouts — that's how you reach ~116 km with a rest day intact."],
            ["Ramp is the risk, not the ceiling", "Injuries come from increasing load too fast for your base, not from high mileage itself. ~7–10% weekly steps."],
        ] + C.TIPS_COMMON,
    }


# ---------------------------------------------------------------- shoe rotation
# Five pairs covering 1,910 km to the race. Rotating rather than wearing one pair
# out is the point: varying the loading pattern is associated with materially lower
# injury risk, which matters more at 90-116 km/wk than any individual model does.
# Owned: Mach X3 (166 km at wk 12), Adizero EVO SL (379 km). Both firm and fast, so
# the two new trainers are the soft end of the rotation.
SHOES = {
    "gt2000":  "GT-2000 15",
    "clifton": "Clifton 9",
    "daily2":  "Daily trainer #2",
    "long":    "Max-cushion (long-run)",
    "machx":   "Mach X3",
    "evosl":   "EVO SL",
    "quality2": "Quality trainer #2",
    "race":    "Metaspeed Sky Tokyo",
}
# Odometer at 1 Nov 2026. The GT-2000 arrived on 30 Oct for the return from the ankle
# injury and is the only pair with life in it. RECONSTRUCTED AGAIN 2 Dec from the
# plan's own shoe assignment times the logged km: GT-2000 124, Clifton 487,
# Mach X3 281, EVO SL 522. Derived, not read off Strava - the athlete endpoint
# returns no registered gear for this token, which may be a missing scope rather
# than an empty locker, so these are the plan's best count and not a device truth.
SHOE_KM_NOW = {"gt2000": 0, "clifton": 447, "machx": 245, "evosl": 511, "daily2": 0,
               "long": 0, "race": 0, "quality2": 0}
# A trainer is done around 600-800 km depending on the foam; the EVO SL's unplated
# Lightstrike Pro packs out early, which is why it retires first and why it stopped
# being an easy-run shoe on 26 Oct.
SHOE_RETIRE = {"gt2000": 700, "clifton": 600, "machx": 550, "evosl": 550,
               "daily2": 700, "long": 700, "quality2": 550, "race": 300}
# The EVO SL stops at Sevilla, not Tokyo. Counting the plan rather than guessing put it
# at 610 km by March, 60 past the point its unplated Lightstrike Pro is worth running on
# — and it is already the pair implicated in carrying the October ankle injury. A second
# quality pair takes its slot from wk 22 so the Mach X also stays inside its own limit.
EVOSL_LAST_WEEK = 21
# The racer only comes out for the two races and the handful of sessions that bed it
# in — it holds its bounce for ~250-300 km and must not be spent on training.
#
# The Metaspeed Sky Tokyo (red/black/white) breaks in BACKWARDS
# from what this used to say. It had the wk 18 Sunday long run as the first outing;
# that was wrong on four counts. A 15 km long run would have been the longest run
# since the injury AND the shoe's debut on the same day, so a flare could not have
# been attributed to either. Easy pace is the worst case for a plated racer — the
# rocker needs speed to work and is tippier without it, under an ankle that is still
# 1 cm down on dorsiflexion. A 38.7 mm stack is a long lever at the ankle, and the
# symptomatic tissue is the plantar-fascia/Achilles complex at the heel. And a 1.4 mm
# outsole with ~250-300 km in it is too scarce to spend on easy miles — the model is
# discontinued, so there is no cheap second pair.
#
# So: strides first (~1 km of actual running in them, enough to find hotspots and
# check the heel collar against the tendon at a pace where the shoe works), then
# reps only, then Sevilla, the dress rehearsal and Tokyo. Warm-ups and cool-downs
# stay in trainers throughout.
#
# ARRIVAL SLIPPED TO SAT 28 NOV (told me 19 Nov; it was 20-21 Nov). That deleted the
# first two outings - wk 18 Sat and wk 19 Tue both fall before the shoe exists - and
# left 15 days between arrival and Sevilla to bed in a plated racer he intends to
# race a half in. Rebuilt onto the three days in that window that are actually worth
# spending the shoe on:
#   wk 20 Wed (2 Dec)  - strides only, ~1 km, at the end of the recovery run. The
#                        hotspot check, and now OPTIONAL. It has been moved twice:
#                        off wk 19 Sat (28 Nov), arrival day, which he played
#                        football on instead - third Saturday in a row - onto wk 20
#                        Tue, then off that too (his call, 30 Nov: he does not want
#                        to run in them tomorrow). Wednesday is the last slot that
#                        still leaves a day to react before Thursday. If it is
#                        skipped as well, Thursday's reps go back in the Mach X3 and
#                        the racer's speed debut becomes the 8 Dec sharpener - two
#                        outings before Sevilla, not three, which is the floor.
#   wk 20 Thu (3 Dec)  - the MP tempo, reps only, 9 km at 3:59. This is a BETTER
#                        first speed outing than the threshold reps it replaces:
#                        3:59/km is the pace the shoe will actually run at Sevilla
#                        and Tokyo, where 3:50 threshold work is not.
#   wk 21 Tue (8 Dec)  - the pre-race sharpener, reps only, 4 km. Five days out,
#                        last chance to find a problem while it can still be fixed.
# Three bed-in sessions before the half, which is what the rotation always promised,
# and 14 km of wear instead of 7 - worth it to arrive at Sevilla having run race
# pace in them. Note this takes wk 21 Tue off the EVO SL, which is being retired
# after Sevilla anyway, so the km land where they cost least.
# Wk 29 rather than 30 before Tokyo: 29 is the dress rehearsal (35 km with 12 km @ MP)
# and 30 is an easy run, so 29 is the one that actually rehearses race pace.
RACE_SHOE_DAYS = {(20,"Thu"), (21,"Tue"), (21,"Sun"), (29,"Sun"), (33,"Sun")}
# Days where a named shoe beats the rotation. ADDED 8 Dec: Sevilla moves OUT of the
# Metaspeeds and into the Mach X3, and Saturday's shakeout moves with it so the race
# is not the pair's first outing in nine days. Why: the Metaspeed's narrow midfoot
# waist presses up into the plantar arch on both sides of both feet, and 8 Dec did
# NOT clear it. He reported it "better than last time", but that comparison is not
# valid - 3 Dec was ~55 min in the shoe and 8 Dec was ~13 min of reps, under a
# quarter of the exposure. So the pressure reappeared in a third of the time and the
# fit was never retested at comparable load. Sevilla is 82 min with feet swollen,
# six times Tuesday's exposure, and the medial rim sits over the navicular where the
# post-tib inserts. The rule set on 4 Dec was that Tuesday had to EARN the shoe back;
# "still there, but I was in them for a quarter as long" does not, and a good session
# is not a reason to move the goalposts. (That 20-30 s was wrong: see below.)
# REVERSED 8 Dec, later the same day, on two pieces of information I did not have.
# (1) NO RESIDUAL SORENESS after the reps. That is not merely an absence - 3 Dec DID
#     leave a sore spot the following day, so "nothing at all" after speed work is a
#     contrast, and it is the signal that separates compression from tissue damage. A
#     hot spot forming leaves soreness behind; awareness of a narrow shoe does not.
# (2) I HAD THE SWITCHING COST WRONG, by about double. I told him 20-30 s. A full
#     carbon racer against a plated supertrainer is realistically 1-1.5% of economy,
#     which over 1:22:00 is 49-74 s. That is most of the gap between his pacing bands
#     and it is not a rounding error.
# And the argument I should have made first: SEVILLA IS THE RIGHT PLACE TO FIND OUT.
# It is a tune-up. If the arch gives up at 15 km he loses a tune-up and learns
# something vital twelve weeks before Tokyo. If he races the Mach X3 he arrives at
# Tokyo still not knowing whether his racing shoes survive 80+ minutes, and Tokyo is
# the race where he cannot afford to find out. So: Metaspeeds, with an abort rule -
# if it becomes a DEFINED hot spot rather than awareness of the shoe before 10 km,
# ease the pace rather than fight it, because a hot spot at 10 km is a torn blister by
# 18 and that is what changes gait and reaches the post-tib. Saturday still runs the
# Mach X3 so it stays a live option if Saturday feels wrong.
SHOE_DAY_OVERRIDE = {(21,"Sat"): "machx"}
# Days where only PART of the session is run in the racer. Counting the whole day
# against a 250-300 km shoe would overstate its wear by ~16 km across the two.
RACE_SHOE_PARTIAL = {(20,"Thu"): 9, (21,"Tue"): 4}
# The Clifton is the pair that runs out first: it takes half the easy running and
# hands over to the second new trainer when it nears 600 km. MOVED 20 -> 25 on 2 Dec.
# The wk-20 handover assumed the Clifton would be worn out by now; it is on 487 km,
# because the ankle comeback sent nearly all the easy running to the new GT-2000
# (124 km) instead and the Clifton took only 40 km in November. Projecting the
# rotation forward it crosses 600 in wk 25, so that is the honest handover week -
# and until then the dashboard was prescribing a shoe he does not own.
DAILY2_FROM = 25
# Long runs stay in the daily trainers while they are short. The max-cushion pair is
# only worth buying once the long run is actually long. MOVED 20 -> 24 on 2 Dec: he
# has not bought it, and wk 20 Sun is the wrong debut regardless - 28 km, the longest
# run of the block so far and a full fuelling rehearsal, is not a day to add an
# unknown shoe to. Wk 24 Sun is 24 km easy in the New Year dip: the shortest long run
# of that stretch, no MP in it, and it beds the pair in before the 32 km w/ MP in
# wk 25 and the 38 km in wk 27. Until then long runs fall to the daily rotation.
LONG_SHOE_FROM = 24

def shoe_for(w, dow, typ, sess):
    if typ == "rest":
        return None
    if (w, dow) in SHOE_DAY_OVERRIDE:
        return SHOES[SHOE_DAY_OVERRIDE[(w, dow)]]
    if (w, dow) in RACE_SHOE_DAYS:
        return SHOES["race"]
    if typ in ("race",):
        return SHOES["race"]
    if typ in ("quality", "tt"):
        # Weighted toward the Mach X3: it starts the block on 245 km against the
        # EVO SL's 511, and the EVO SL is a racer-trainer that should be retired
        # around 550 km rather than run into the ground through the peak weeks.
        if w <= EVOSL_LAST_WEEK:
            return SHOES["evosl"] if w % 3 == 0 else SHOES["machx"]
        return SHOES["quality2"] if w % 2 == 1 else SHOES["machx"]
    if typ == "long" and w >= LONG_SHOE_FROM:
        return SHOES["long"]
    # Easy, recovery and the short rebuild long runs share two daily trainers. Through
    # the comeback that is the new GT-2000 and the Clifton; the Clifton hits ~600 km
    # around wk 20 and the second new trainer takes its slot from there.
    # Wks 16-17 are the comeback and they all go in the GT-2000: it is new, it is the
    # stability pair bought for this ankle, and rotating a 447 km Clifton back in during
    # a return from injury is the wrong way round. The Clifton rejoins at wk 18.
    if w <= 17:
        return SHOES["gt2000"]
    second = SHOES["daily2"] if w >= DAILY2_FROM else SHOES["clifton"]
    return second if (w % 2 == 1 or typ == "recovery") else SHOES["gt2000"]


def race_shoe_outings():
    """How many days the racer actually appears on — counted, not typed. The hand-typed
    number was wrong before this ramp was rebuilt and wrong again after, because the
    race-type days (Sevilla, Malaga, Tokyo) are picked up by shoe_for without being
    listed in RACE_SHOE_DAYS."""
    return sum(1 for w in range(16, 34)
               for dow, (txt, typ, d) in build_week(w).items()
               if shoe_for(w, dow, typ, txt) == SHOES["race"])


def shoe_rows(from_week=16):
    """Rows for the Shoes table, counted off the plan rather than typed by hand.
    Hand-typed mileage is how a rotation quietly drifts out of date — and most
    worn-shoe injuries happen because nobody was counting."""
    km = {k: 0.0 for k in SHOES}
    name_to_key = {v: k for k, v in SHOES.items()}
    for w in range(from_week, 34):
        for dow, (txt, typ, d) in build_week(w).items():
            sh = shoe_for(w, dow, typ, txt)
            if sh:
                km[name_to_key[sh]] += RACE_SHOE_PARTIAL.get((w, dow), d)
    use = {
        "gt2000":  "Easy + recovery, and the comeback runs",
        "clifton": "Easy + recovery until it runs out",
        "daily2":  "Easy + recovery from Wk 25",
        "long":    "Every long run from Wk 24",
        "machx":   "Most quality sessions",
        "evosl":   "Quality every third week, until Sevilla",
        "quality2": "Quality, alternating, from Wk 23",
        "race":    "Sevilla, Tokyo + 3 bed-in sessions",
    }
    buy = {
        "gt2000":  "Owned — new on 30 Oct, 0 km",
        "clifton": "Owned — 487 km. Retire around 600, which lands in Wk 25.",
        "daily2":  "BUY BY WK 25 (w/c 4 Jan) — as the Clifton crosses 600",
        "long":    "BUY BY WK 24 (w/c 28 Dec) — Gel-Nimbus 27 or 28. Firm-tuned and stable for a max-cushion shoe, which is the point given the left post-tib: the softest, tallest options (Triumph 24 at 43 mm) are the wrong bet on that ankle. NOT the Kiprun KS900 as this note used to say - that is Decathlon's light/fast line, not a max-cushion shoe.",
        "machx":   "Owned — 281 km",
        "evosl":   "Owned — 511 km. RETIRE AFTER SEVILLA, not Tokyo.",
        "quality2": "BUY BY WK 23 (w/c 21 Dec) — replaces the EVO SL, which retires after Sevilla (Mach X 3 again, or similar)",
        "race":    "OWNED — arriving Sat 28 Nov. Red/black/white, 42, EUR 191.99.",
    }
    rows = []
    for k in ("gt2000", "clifton", "daily2", "long", "machx", "evosl", "quality2", "race"):
        total = SHOE_KM_NOW.get(k, 0) + km[k]
        flag = ""
        lim = SHOE_RETIRE.get(k)
        if lim and total > lim:
            flag = f" ⚠ {int(total - lim)} km past its limit"
        rows.append([SHOES[k], use[k], str(int(round(km[k]))), f"{int(round(total))}{flag}", buy[k]])
    return rows


def build():
    weeks=[]
    for w in range(1,34):
        monday=START+timedelta(days=(w-1)*7); dm=build_week(w); days=[]
        for i,dow in enumerate(DOW):
            txt,typ,km=dm[dow]
            iso=(monday+timedelta(days=i)).isoformat()
            day={"date":iso,"dow":dow,"type":typ,"session":txt,"target_km":km,
                 "shoe":shoe_for(w,dow,typ,txt)}
            if iso in REMINDERS: day["reminders"]=REMINDERS[iso]
            days.append(day)
        weeks.append({"week":w,"start":monday.isoformat(),"phase":phase(w),
                      # a KEEP_ONLY week's volume is whatever survives, not the VOL array
                      "target_km":(round(sum(x["target_km"] for x in days),1) if w in KEEP_ONLY
                                   else vol_for(w)),"focus":focus(w),"days":days})
    return {"meta":{"id":ID,"name":NAME,"goal":GOAL,"mp_per_km":"3:59","mp_per_mile":"6:24",
                    "start":START.isoformat(),"race":RACE.isoformat(),
                    "peak_km":max(VOL),"total_weeks":33,
                    "goal_note":"Anchored on 2:48 (3:59/km) — the Boston 18-34 cut-off, not a round number. Calibrate at the Wk-21 half."},
            "weeks":weeks, "content":content()}
