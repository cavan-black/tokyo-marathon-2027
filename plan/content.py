"""Shared reference content (Strength, Fuel & Life, common Tips) for the dashboards.
Runner-specific Paces/Checkpoints/Goals live in each runner module."""

import re

SC_FOUNDATION = [
    ["Goblet squat", "3 × 10", "Full depth, controlled — base leg strength"],
    ["Rear-foot-elevated split squat", "3 × 8 / leg", "Unilateral — knee tracks over toe"],
    ["Romanian deadlift (DB/BB)", "3 × 8", "Hip hinge — hamstrings & glutes"],
    ["Single-leg calf raise (straight knee)", "3 × 12 / leg", "Slow lower — Achilles/gastroc resilience"],
    ["Bent-knee calf raise (soleus)", "3 × 15 / leg", "Soleus — the runner's forgotten muscle"],
    ["Glute bridge / hip thrust", "3 × 12", "Squeeze glutes — power & posture"],
    ["Copenhagen plank", "3 × 20s / side", "Adductor/groin strength (injury shield)"],
    ["Side plank", "3 × 30s / side", "Lateral hip stability"],
    ["Dead bug", "3 × 8 / side", "Core without arching the lower back"],
]
SC_POWER = [
    ["Back or front squat", "4 × 5", "Heavier but crisp — max strength"],
    ["Trap-bar / conventional deadlift", "3 × 5", "Strong hinge, full body"],
    ["Bulgarian split squat (loaded)", "3 × 6 / leg", "Loaded unilateral strength"],
    ["Nordic / eccentric hamstring curl", "3 × 5", "#1 hamstring-injury preventer"],
    ["Single-leg calf raise (loaded)", "3 × 10 / leg", "Tendon stiffness = economy"],
    ["Pogo hops / ankle bounces", "3 × 20", "Springy ankles — free speed"],
    ["Box jumps or bounding", "3 × 5", "Power — land soft; skip if legs cooked"],
    ["Hip thrust (loaded)", "3 × 8", "Glute power for late-race drive"],
]
SC_TAPER = [
    ["Bodyweight circuit (squat, calf raise, bridge, plank)", "1–2 × light", "Keep the pattern, add zero fatigue"],
    ["No plyometrics / heavy loads", "—", "Stop ALL strength 5–7 days before race day"],
]
SC_PREHAB = [
    ["Calf raises (straight + bent knee)", "2 × 15", "Achilles/soleus armour as load ramps"],
    ["Tibialis raises (toes up)", "2 × 20", "Prevent shin splints"],
    ["Knee-to-wall ankle mobility", "1 × 10 / side", "Dorsiflexion for stride"],
    ["Couch stretch / hip flexor", "30s / side", "Undo desk-sitting"],
    ["Foam roll calves, quads, glutes", "2–3 min", "As needed for tight spots"],
]
SC_HEADERS = ["Exercise", "Sets × Reps", "Cue / why"]

WARMUP_ROUTINE = [
    ["Easy cardio (bike/row/jog)", "2 min", "Raise pulse and core temperature before anything else — "
     "cold muscles/tendons are exactly when niggles start."],
    ["Leg swings — front-to-back", "10 / leg", "Dynamic hip mobility, sagittal plane."],
    ["Leg swings — side-to-side", "10 / leg", "Dynamic hip/adductor mobility, frontal plane."],
    ["Walking lunge with a twist", "8 / leg", "Hip flexor + quad prep, plus a bit of rotational core."],
    ["Glute bridge (fast, bodyweight)", "15", "Wake the glutes up before they get asked to work — "
     "quiet glutes are how load ends up somewhere it shouldn't."],
    ["Banded lateral walks (monster walks)", "10 steps / direction", "Glute medius + hip stability — "
     "directly protects against the lateral ankle/peroneal issues that come from poor hip control."],
    ["Ankle eversion band work", "15 / side", "Peroneal activation — the specific prehab for the outside-"
     "ankle stiffness/soreness, do this one even on days it feels fine."],
    ["Single-leg balance", "20s / side", "Proprioception — the single best-evidenced intervention for "
     "lateral ankle stability generally, not just when something's already sore."],
    ["Dynamic calf raises", "15", "Ankle/Achilles complex prep — last thing before you load anything heavier."],
]
WARMUP_HEADERS = ["Exercise", "Duration / Reps", "Why"]


_REP_KM = re.compile(r"(\d+)×([\d.]+)\s*km")
_REP_M  = re.compile(r"(\d+)×(\d+)\s*m\b")
_CONT   = re.compile(r"([\d.]+)\s*km continuous")
# The recovery's OWN pace, when the text states one. This matters: a "3 min float @
# 4:28/km" covers 0.67 km, not the 0.50 km a 6:00/km jog would — and the MP tempos are
# all floats. Assuming 6:00 for every recovery understated the MP sessions by ~0.2-0.4 km
# each. Group 5/6 are the stated pace; absent, the caller's jog_s stands.
_REC    = re.compile(r"(?:(\d+):(\d+)|(\d+)\s*min|(\d+)\s*s)\s*(?:jog|float)"
                     r"(?:\s*@\s*(\d+):(\d+)/km)?")


def _work_and_recovery(txt, jog_s):
    """(work_km, recovery_km) for a structured rep/tempo session, else None.

    Recovery jogs are real distance — 5x1 km off 2:30 jogs is ~1.7 km of running
    between the reps — so they come out of the warm-up/cooldown budget rather than
    being ignored."""
    reps = rep_km = None
    m = _REP_KM.search(txt)
    if m:
        reps, rep_km = int(m.group(1)), float(m.group(2))
    else:
        m = _REP_M.search(txt)
        if m:
            reps, rep_km = int(m.group(1)), int(m.group(2)) / 1000.0
    if reps:
        rec = 0.0
        r = _REC.search(txt)
        if r and reps > 1:
            if r.group(1):   secs = int(r.group(1)) * 60 + int(r.group(2))
            elif r.group(3): secs = int(r.group(3)) * 60
            else:            secs = int(r.group(4))
            per_km = int(r.group(5)) * 60 + int(r.group(6)) if r.group(5) else jog_s
            # ONE JOG PER REP, including after the last one. It was reps-1 on the theory
            # that the final jog is just the start of the cooldown. Cav's 17 Nov laps
            # settle it: 4x1 km produced FOUR 250 m jogs (0.25/0.25/0.26/0.25) and then a
            # separate 3 km cooldown. Nobody stops dead at the end of the last rep. It is
            # also what makes the session land on a round number - 4.0 reps + 1.0 jogs +
            # 3.0 w/u + 2.0 c/d = 10.0 km, which is how he spotted it.
            rec = reps * secs / per_km
        return reps * rep_km, rec
    m = _CONT.search(txt)
    if m:
        return float(m.group(1)), 0.0
    return None


def split_for(txt, jog_s=360, cd=1.2):
    """(work, jogs, w/u, c/d) for a structured session, else None.

    The w/u and c/d are CHOSEN here rather than back-computed from a target, which is the
    whole point: a quality day should cost what its parts cost, and the easy volume that
    used to pad it belongs in a standalone easy run. 3.5 km of warm-up (4.5 before VO2 or
    a sharpener, where the first rep is near 5K effort and needs the extra), 1.2 km to
    decompress, and nothing else. build_week derives the day's target_km from this sum and
    the week's pool absorbs the difference, so weekly volume never moves."""
    p = _work_and_recovery(txt, jog_s)
    if not p:
        return None
    work, rec = p
    fast = "VO2" in txt or "sharpen" in txt.lower() or "800 m" in txt
    return work, rec, (4.5 if fast else 3.5), cd


def session_km(txt, jog_s=360):
    """What a structured session actually adds up to, or None if it can't be parsed."""
    s = split_for(txt, jog_s)
    return None if s is None else round(sum(s), 1)


def note_wu(txt, typ, km=None, jog_s=360, cd_cap=None, parts=None):
    """A quality session's km target is the WHOLE session (warm-up + reps/tempo + jog
    recoveries + cooldown), not just the structured work described in the text. Given
    the day's target, spell the warm-up and cooldown out so the parts visibly add up to
    the number on the left; without one, fall back to just flagging that they exist.
    Skip sessions that already state their own total ("Medium-long 16 km w/ middle 8 km
    @ MP") — adding the note there would double up rather than clarify.

    cd_cap caps the cooldown and sends the remainder forward into the warm-up, with a
    3 km floor on the warm-up itself. Asked for by Cav on 17 Nov 2026, and he is right:
    the residual was being split 60/40 front/back, which made the cooldown the second-
    longest easy block of the quality day. It is also the worst-quality running in the
    week - run on fatigued tissue, with degraded mechanics, immediately after the hardest
    effort - and the evidence that a cooldown does anything for next-day recovery or
    soreness is thin. The warm-up is the opposite: it is what makes rep 1 safe, and on an
    achilles mid-rehab it is not optional. So the residual goes to the FRONT.
    Left as None for weeks already run, so regenerating cannot rewrite what was
    prescribed at the time - see the wks 5-13 comment in cav.tue()."""
    if typ != "quality" or "w/u" in txt:
        return txt
    if txt.startswith("Medium-long") or " km w/" in txt:
        return txt
    if parts:
        # Derived day: the numbers that SET target_km, printed verbatim rather than
        # re-derived from it, so the two can never disagree.
        work, rec, wu, cd = parts
        jogs = f" · jogs {rec:.1f} km" if rec >= 0.1 else ""
        return f"{txt} · w/u {wu:g} km{jogs} · c/d {cd:g} km"
    parsed = _work_and_recovery(txt, jog_s) if km else None
    if not parsed:
        return txt + " + w/u & c/d"
    work, rec = parsed
    rest = km - work - rec
    if rest < 2.5:                      # nothing sensible left to split
        return txt + " + w/u & c/d"
    if cd_cap is None:
        wu = max(2.0, min(round(rest * 0.6 * 2) / 2, rest - 1.0))
        cd = round(rest - wu, 1)
    else:
        # Warm-up floor 3 km (threshold off less is how rep 1 goes wrong), ceiling 4.5 km
        # (past that it is just easy running, and it stops being a warm-up). Rounded to
        # the half km so the sheet reads like a prescription, not a spreadsheet. Where the
        # residual exceeds 6 km both caps bind and the surplus has to land in the cooldown
        # — that is not a split problem, it is a target_km that is too big for the work in
        # the session, and the two that do it (wk 27 Tue, wk 30 Thu) are flagged rather
        # than silently fudged.
        wu = round(min(4.5, max(3.0, rest - cd_cap)) * 2) / 2
        cd = round(rest - wu, 1)
    # The recovery jogs are stated as distance too. They are real running — 5x1 km off
    # 2:30 jogs is 1.7 km between the reps — and leaving them implicit is what let the
    # hand-written comeback weeks drift 2 km out from their own target_km.
    jogs = f" · jogs {rec:.1f} km" if cd_cap is not None and rec >= 0.1 else ""
    return f"{txt} · w/u {wu:g} km{jogs} · c/d {cd:g} km"

def strength(found_weeks, power_weeks, football=False, a_day="Tue", b_day="Fri", rehab=None):
    extra = " or a match" if football else ""
    return {
        "intro": ("2×/week, 20–35 min. Injury-proof tendons/hips + improve running economy. "
                  f"Never heavy legs before a long run{extra}. Form first, load second."),
        "sessions": {"headers": ["Session", "Day", "What it is"], "rows": [
            ["Hard-day session", a_day, f"Straight after your {a_day} quality session"],
            ["Easy-day session", b_day, f"After your {b_day} recovery run — same exercises as the "
                                         "hard-day session, whichever phase block below you're currently in"],
        ]},
        # A runner carrying an injury gets their rehab FIRST on the page. The generic
        # foundation block below is what to do when healthy, and reading it first is how
        # someone ends up doing the wrong one.
        "blocks": (rehab or []) + [
            {"title": f"Foundation · Weeks {found_weeks}", "headers": SC_HEADERS,
             "note": "Build tissue tolerance, bodyweight → light load. 2×/week.", "rows": SC_FOUNDATION},
            {"title": f"Strength & Power · Weeks {power_weeks}", "headers": SC_HEADERS,
             "note": "Heavier + a little spring for economy & late-race power. 2×/week.", "rows": SC_POWER},
            {"title": "Taper · Weeks 31–33", "headers": SC_HEADERS,
             "note": "Maintain only — no fatigue. 1×/week max.", "rows": SC_TAPER},
            {"title": "Daily prehab · 5 min, most days", "headers": SC_HEADERS,
             "note": "Little-and-often — keeps you on the road while mileage climbs.", "rows": SC_PREHAB},
        ],
    }


FUEL_DIET = [
    ["Carbs fuel the work", "Your main running fuel — don't fear it. More around long/quality days."],
    ["Protein for repair", "~1.6–2.0 g/kg/day across meals — repairs muscle & tendon as you build."],
    ["Don't under-fuel", "As mileage rises, under-eating causes injury, illness and burnout. Eat enough."],
    ["Wholefoods base", "Veg, fruit, whole grains, quality protein, healthy fats. Check iron if chronically flat."],
]
FUEL_PRE = [
    ["Easy short runs (<60 min)", "Fine fasted or light — coffee + banana."],
    ["Long & quality runs", "Fuel first: a carb meal 2–3 h before (porridge + banana, toast + eggs), low fat/fibre."],
    ["30–60 min before", "Quick top-up if needed: banana, toast + jam, or a gel."],
    ["Coffee ~45–60 min before", "Caffeine is a legit, legal boost before hard sessions and races."],
]
FUEL_POST = [
    ["Recovery window", "After long/quality runs: carbs + 20–30 g protein within ~60 min."],
    ["Rehydrate", "Replace ~1.25–1.5× fluid lost; add salt if you're a salty/heavy sweater."],
]
# Carbs DURING the run. The ceiling here is your gut, not your legs, and unlike most of
# this page it's a skill that has to be trained over months — which means it belongs in
# the plan from the first long run, not bolted on in race week.
FUEL_CARBS = [
    ["Under 75 min", "Nothing needed. Water only."],
    ["75–120 min", "30–40 g carbs/hr — one feed around 45 min, one around 90."],
    ["2:00–2:30", "50–60 g/hr, something every 25–30 min."],
    ["2:30 and beyond", "70–90 g/hr, every 20 min. Needs glucose AND fructose together — glucose alone saturates its transporter near 60 g/hr, however much you swallow."],
    ["Start at 40–45 min", "Not when you feel empty. Absorption is rate-limited, so once you're behind you cannot catch up — you can only slow down."],
    ["Train the gut", "Tolerance takes months, and it's pace-specific: carbs you handle fine at easy pace can come straight back up at MP. Build from 30–40 g/hr now toward 70–90 by the peak block."],
    ["Rehearse at race pace", "At least two long runs with MP segments AND full race fuelling. A gel at easy pace proves nothing about a gel at marathon pace."],
    ["Slower finish, more total fuel", "Per-hour rates don't change, but a 4:00 marathon is four hours of fuelling against three. Total need scales with time on feet, not distance."],
]
# Fluid and sodium are a separate problem from carbs and in heat they bite first.
# Cav only: his own weigh-ins. Jamie and Amber were being shown another runner's
# sweat rate as though it were theirs, which is worse than no number at all.
FUEL_FLUID_CAV = [
    ["DEW POINT SETS THE NUMBER, EFFORT BARELY MOVES IT", "1.9 L/hr in hot sun, ~1.48 L/hr in humid air, and in cool dry air ~0.85 L/hr easy (29 Nov) against ~0.87-1.03 L/hr at half-marathon effort (14 Dec). Those last two OVERLAP, which is the finding: cool dry air holds him near 1 L/hr almost regardless of how hard he runs, where humid air half again as much at a far easier effort. Pick the band by the air, not by the session."],
    ["Humid: 1.48 L/hr", "THE WARM-WEATHER PLANNING NUMBER, measured three times, not estimated. 18 Oct 2026, 19 km easy at 22°C/76%: 70.6 -> 69.3 kg having drunk 1.0 L = 2.3 L in 1.56 h. 20 Oct 2026, VO2 session at 17°C/86%, drank nothing: 70.6 -> 68.75 kg in 1.25 h. Both land on 1.48 L/hr. Use it for everything bar full sun."],
    ["1.9 L/hr is the hot-sun ceiling", "11 Oct 2026, 22 km at ~25°C in direct sun: 3.4 L in 1.77 h. Not the default any more — it is one end of the range. Reach for it only when a long run is in open sun above ~24°C."],
    ["Cool and dry: ~0.85 L/hr", "29 Nov 2026, 20 km easy at 8°C/68% RH — dew point 2.5°C, index 83F, the first genuinely dry air he has ever been measured in. 69.6 -> 68.3 kg having drunk 500 ml; less ~0.2 kg of excreta and ~0.25 kg of metabolic mass that gives 0.76-1.01 L/hr. ROUGHLY HALF the humid figure, and the first long run of the block to finish inside the 2% line."],
    ["What that corrected", "This page used to say cooler air did not lower his rate, because 17°C read the same as 22°C. But those sat at 86% and 76% RH — dew points 14.6 and 17.6°C. Neither was ever a dry-air test; they were mild wet air against warm wet air, which is why they matched. Caveat worth keeping: temperature and dew point move together across all four measurements, so which of the two drives it cannot be separated from his data."],
    ["Tokyo, restated", "Early March is ~8-12°C at dew points near 0-4°C — almost exactly the 29 Nov air, so treat that run as the hydration rehearsal. Scaling easy to marathon effort by his own humid-air ratio (1.48 easy against 1.66 hard) gives ~0.9-1.1 L/hr, i.e. 2.5-3.1 L across 2:48. At a tolerable 500-600 ml/hr he finishes 1.6-2.0% down. The old plan was built on 1.4 L/hr, which would have put him 3.3% down."],
    ["Knock ~10% off all three", "Roughly 0.2 kg of a 75-min hard session is metabolic mass — exhaled carbon, not water. True sweat is ~10% below these figures. It applies equally to every measurement, so the comparison between them still holds."],
    ["6 Dec 2026 - the DURATION lesson", "28.01 km easy in 2.46 h, mild damp evening air (~18°C at 18:00 falling to ~14°C by 20:20, showers about). CONDITIONS ARE ESTIMATED, not measured: the watch recorded no temperature and those figures come off a forecast page, with humidity and dew point unknown. 69.8 -> 67.55 kg having drunk NOTHING and eaten nothing. Less ~0.18 kg of metabolic mass (1,760 kcal at ~0.1 g/kcal) that is 2.07 L = 0.84 L/hr, or 0.76 L/hr if he also voided ~0.2 kg. So it CONFIRMS the cool-air rate rather than adding a new one - and it is the most trustworthy of the five measurements, because 2.46 h is the longest run weighed and weighing error matters least across the longest time."],
    ["But he finished 3.22% down - the worst of the block", "Worse than 20 Oct's 2.62% in genuinely humid air, and that is the point: THE LIMITER HERE WAS DURATION, NOT RATE. At 0.8 L/hr nothing goes wrong for 90 min and everything has gone wrong by 150. The cardiac drift says the same thing - identical pace and identical climb per 4 km block, HR 133.4 at 8-12 km rising to 145.2 at 24-28 km, +11.8 bpm, with his FASTEST block (5:06) in the middle at 139.4. That is not effort, it is plasma volume and an empty tank. Cool air lowers the rate; it does not buy a 2.5 h run on nothing. Any run past ~100 min needs fluid on it whatever the thermometer says."],
    ["It also sharpens the temp-vs-dew-point question, weakly", "The row above notes temperature and dew point had always moved together in his data, so neither could be isolated. 6 Dec partly breaks that: mild air at a MIDDLING dew point (~12-13°C if the humidity ran 75-85%) still produced the LOW rate, not the 1.48 L/hr that 18 Oct's 22°C/76% produced. That leans towards temperature being the stronger driver, or at least towards a dew point near 13°C not being enough on its own. WEAK - the conditions are estimated - so do not move the planning numbers on it. What it does justify: log temperature and humidity BY HAND at the start of every weighed long run from here, because the watch does not record them and the table is organised by air he is no longer measuring."],
    ["GELS ARE NOT THE PROBLEM - 12 Dec", "He volunteered, five days out from Sevilla, that he took SIS gels EVERY 40 MIN THROUGH HIS MARATHON (Zaragoza, 3:25:34) with no GI issue whatsoever. Two skipped long-run rehearsals had been read here as an open tolerance question; they were not. What this actually re-frames: every 40 min at ~22 g a sachet is only ~33 g carb/hr, and 2:48 wants 60-90 g/hr at 3:59/km - a pace 53 s/km faster than Zaragoza, where gut blood flow is lower. So the open question is RATE AT MP, not tolerance, and it is a question of practising MORE carb, not of finding out whether he can stomach any."],
    ["DRINKING AT MARATHON PACE IS THE REAL GAP - 14 Dec", "The mock half was ended as a performance by a side stitch, not by his legs: it began with the first fluid at 7 km and never cleared, gel 2 was abandoned because water was making him gag, and he finished saying the legs had more. Chain of causes: jam sandwich and coffee at 07:45 (~90 min before the gun, too close for bread), a 100 mg caffeine gel mid-warm-up on top of it, then ~300 ml swallowed over 7-9 km at 3:53/km. RULES FROM NOW: 150 ml maximum per drink, from km 1 rather than from thirst, sipped over 20-30 s with the head level; breakfast 2.5-3 h out; no coffee inside 3 h. A half can be run nearly dry. 42.2 km cannot, so this is now a bigger open question than the pace is."],
    ["Cool and dry AND hard: ~1.0 L/hr - MEASURED 14 Dec", "THE LAST EMPTY CELL IS FILLED. The mock half, 21.1 km at 3:54/km with HR 171, in cool dry air. 69.5 -> 67.8 kg naked both ends, drank 300 ml, ~1,700 kcal across the session is ~0.17 kg of metabolic mass. CAUTION ON THE PRE-WEIGH: he weighed BEFORE a pee and a small bowel movement, so 0.25-0.5 kg of that 1.7 kg never was fluid. True start ~69.0-69.25 kg, loss 1.3-1.45 kg, sweat 1.33-1.58 L over ~1.53 h on feet = 0.87-1.03 L/hr. Finished about 1.95% down, ON the 2% line rather than through it, having drunk only 200 ml/hr. THE LESSON FOR EVERY FUTURE WEIGH-IN: void FIRST, then weigh. The excreta term is the fuzziest in the whole calculation and it is free to eliminate."],
["WHAT 14 DEC MEANS FOR TOKYO", "2:48 is 2.8 h at ~1.0 L/hr in early-March Tokyo air: about 2.8 L of sweat across the race. Staying inside 2% (1.39 kg at 69.5 kg) therefore needs roughly 1.4 L drunk on the move, or 500 ml/hr - which at the 150 ml cap is one drink every 18-20 min, about every 4 km. On 14 Dec he managed 200 ml/hr in one 300 ml slug and it bought a stitch that lasted ten kilometres. That is a 2.5-fold increase to build, and it is the single biggest unsolved item in the block, bigger than the carb rate, because fluid is what carries the carbohydrate."],
    ["Carry enough to matter", "At 1.48 L/hr a 500 ml handheld is 20 minutes of fluid. Past 90 min in warmth you need a 1.5-2 L vest or a route that loops past a stash. Target 700-900 ml/hr: you will not match the loss, but ~50% replacement keeps you inside the 2% line."],
    ["In humid air you cannot drink your way even", "On 18 Oct he drank 640 ml/hr and still replaced only ~43% of the loss, finishing 1.84% down; on 20 Oct he drank nothing and finished 2.62% down. So for any warm or humid run: start topped up, accept ~2%, and do not chase replacement with a gut that has a GI-trouble history."],
    ["In cool dry air you nearly can", "The 29 Nov number changes the race plan, not the training. At ~0.9-1.1 L/hr, 500-600 ml/hr covers over half the loss instead of a third, and Tokyo becomes a race he can drink sensibly through. Sevilla confirms it. One guard: at 8°C the failure mode moves from the air to the clothing — the warm long-sleeve on 22 Oct measurably raised sweat production, so dress for km 10, not the start line."],
]
FUEL_FLUID = [
    ["Cool, 15–18°C", "300–400 ml/hr."],
    ["Warm, 22–25°C", "500–700 ml/hr."],
    ["Hot, ~25-30°C", "800–1,000 ml/hr — and accept you'll still finish down. In open sun, where his rate goes to 1.9 L/hr, even this is only half-replacement."],
    ["The 2% rule", "Lose more than 2% of body weight in fluid and both performance and heat regulation fall away sharply."],
    ["Don't overdrink either", "Large volumes of plain water in heat dilute blood sodium. That is genuinely dangerous, not merely suboptimal."],
    ["Sodium 500–1,000 mg/hr", "In heat. White crust on your cap or sunglasses and stinging eyes mean you're a salty sweater — work at the top of that range."],
    ["Heat distorts the data", "A run finishing above ~25°C measures heat tolerance, not fitness: HR sits 10–15 bpm higher for the same effort. Judge sessions, and time trials, on the cool ones."],
]
# Almost none of this needs branded product. Sucrose is glucose+fructose bonded 1:1,
# which is the ratio the expensive mixes are sold on.
FUEL_CHEAP = [
    ["Table sugar is the answer", "Sucrose IS glucose + fructose, bonded 1:1 — essentially the ratio brands charge a premium for, and it performs the same in head-to-head studies."],
    ["The recipe, per 500 ml", "1 tbsp sugar (~12 g) + ¼ tsp table salt (~590 mg sodium) + squash to make it drinkable. That is ~2.5%, deliberately weak. 2 tbsp plus a Powerade alongside caused nausea on 7 Oct 2026; halving it to one source at 2.5% was settled fine on 11 Oct. Build the concentration back up slowly from there, one change at a time."],
    ["Keep it at 6% or below", "Stronger than that in heat and it sits in your stomach instead of emptying into the gut."],
    ["What it costs", "About €0.03 per 25 g of carbohydrate, against €1.80–4.00 for a gel. A €1 bag of sugar covers most of a training block."],
    ["Cheap solid options", "Dates (~75 g carb/100 g — best value real food), jelly babies or Haribo, fig rolls, raisins, white bread and jam."],
    ["Flat Coca-Cola", "Late in long runs. Sugar plus caffeine, and it goes down when nothing else will."],
    ["Caffeine tablets", "Pennies against caffeinated gels. ~3 mg/kg an hour before a hard session or race."],
    ["Electrolyte on the cheap", "Oral rehydration sachets from any pharmacy (in Spain, ask for 'suero oral') — same ingredients as tablets at a fraction of the price."],
    ["Still buy one or two gels", "Try them once, so you know whether you can stomach what's on the course table when that's all there is."],
    ["Carrying it for nothing", "Loop the route past home or the car and stash a bottle — a 7 km loop run three times needs no kit at all. A 500 ml soft flask (~€10) is the only thing worth buying before you're running 30 km in heat."],
]
# BODY COMPOSITION, added 18 Nov 2026 — he asked how to get visible abs by Tokyo.
# The honest answer is that the plan already produces the deficit and the only real risk
# is overshooting it, so this block exists mainly to stop a cut happening in the peak
# block. Deliberately phrased as guard-rails rather than a diet: at 70.6 kg and ~11-12%
# the whole job is about 2 kg of fat, which is a ~175 kcal/day gap, while wks 24-30 add
# ~240 kcal/day of burn on their own.
FUEL_BODYCOMP = [
    ["The number you're chasing is small", "70.6 kg at ~11.5% is ~8.1 kg of fat. Visible abs is 9-10%, so it's ~2 kg — a ~175 kcal/day gap over 15 weeks. One beer."],
    ["The plan already contains it", "Wks 24-30 average 103 km/wk against ~79 now: +24 km/wk is ~240 kcal/day of extra burn. With your appetite, intake will not fully rise to meet it. Overshooting is the risk, not missing."],
    ["So do NOT add a deficit", "Early satiety + nausea + fat intolerance, vitamin D 31.7 in October (your annual PEAK), and an unresolved achilles. Under-fuelling 100 km/wk weeks is the likeliest way Tokyo ends outright — bone stress injury."],
    ["Alcohol is the only lever", "The one place with calories you won't miss. Also deep sleep, where tendon remodelling happens — worth it for the achilles alone, independently of body fat."],
    ["Protein up, calories flat", "1.8-2.2 g/kg = 130-155 g/day. This is what protects lean mass if the volume does create a deficit, and it changes how you look at a given weight. Milk and whey are assets here — liquid protein dodges the satiety problem."],
    ["Carbs stay exactly where they are", "Non-negotiable around Tue/Thu quality and the Sunday long run. If you want leaner easy days, do it by composition (less fat, which you tolerate badly anyway), never by cutting fuel from the hard ones."],
    ["Train the abs, not the fat", "At 11% it's mostly about the muscle being there. G7-G10 in the gym block: dead bug, Pallof press, hollow hold, side plank. Anti-extension beats crunches — the job is holding the pelvis still at 3:59/km."],
    ["Timing — now to wk 23 only", "The only safe window for an intentional nudge. Cap 0.25 kg/wk, never in the 3 days before quality."],
    ["Timing — wks 24-30: none", "Eat to the volume. Expect to lose weight anyway; if you don't, fine."],
    ["Timing — taper: absolutely not", "The taper loads 1-1.5 kg of glycogen and water and that is a performance ASSET. You will weigh more on race morning than in February and run faster. Don't fight it."],
    ["Weigh 3 mornings a week", "First thing, track the 7-day average not the daily number. Losing faster than 0.3 kg/wk in wks 24-30 means you're under-fuelling — eat more immediately. Past 68 kg before the taper, stop and say so."],
    ["Caveat", "Self-estimated body fat by eye runs 2-3 points optimistic. Nothing above changes; the abs just arrive in February rather than January."],
]
FUEL_ALC = [
    ["What it costs you", "Wrecks deep sleep, dehydrates, blunts recovery, raises next-day injury risk."],
    ["Timing rule", "If you drink, do it after a hard session / before a rest day — never before a long run, quality day or race."],
    ["Race week", "Minimise in the last 2 weeks; zero in race week."],
]
FUEL_DECIDE = [
    ["Hungover", "Skip quality & long runs (dehydration + poor coordination = injury). Full rest or an easy jog only if mild and rehydrated first. Reschedule the key session; don't cram it back."],
    ["Injured — niggle", "Pain that changes your stride or worsens as you run → STOP. 2–3 easy/off days now beats weeks off later. Sharp/one-sided/joint pain → rest & assess. Cross-train pain-free to keep fitness."],
    ["Injured — not improving", "Not better in a few days, or worse? See a physio early — don't 'test it' with a hard run."],
    ["Ill — neck rule", "Above the neck (runny nose, mild throat) → easy run usually OK. Below the neck (chest, fever, aches) → REST. NEVER run with a fever."],
    ["Wrecked / under-recovered", "Heavy legs, rising resting HR, poor sleep = under-recovery. Take the easy day easy or swap to rest. Missing one session to absorb training is smart."],
]


def warmup(niggle_note=None):
    """A ~8 min dynamic warm-up/activation routine to do before EVERY gym session — not a
    substitute for the strength blocks above, the thing that comes before them."""
    intro = ("Do this before every gym session (3-4x/week), before you touch a bar or a run. "
             "~8 minutes. Dynamic movement, not static stretching — static holds before training "
             "don't reduce injury risk the way people assume, and can blunt power output short-term. "
             "Consistency matters more than any single exercise here — this only works if it happens "
             "every time, not just when something already hurts.")
    if niggle_note:
        intro += f" {niggle_note}"
    return {"intro": intro, "headers": WARMUP_HEADERS, "rows": WARMUP_ROUTINE}


def fuel(football=False, volume_note="", bodycomp=False, sweat=None):
    decide = list(FUEL_DECIDE)
    if football:
        decide.append(["Big football week", "If a match or tournament ate your legs, downgrade the next run to easy/recovery and protect the long run. Two hard efforts a week total — matches included."])
    intro = ("You can't out-train poor fuelling, sleep or recovery" + (f" — {volume_note}" if volume_note else "") +
             ". Fuel the work, protect recovery, be smart about alcohol, and know when NOT to run. "
             "Fuelling a long run is a trained skill, not a race-day decision: the gut adapts over "
             "months, so practise it from the first long run rather than discovering your limits at 30 km.")
    return {
        "intro": intro,
        "sections": [
            {"title": "Daily diet · fuel the work", "headers": ["Topic", "Detail"], "rows": FUEL_DIET},
            {"title": "Before running · what & when", "headers": ["Topic", "Detail"], "rows": FUEL_PRE},
            {"title": "During the run · carbs", "headers": ["Duration / rule", "Detail"], "rows": FUEL_CARBS},
            {"title": "During the run · fluid & sodium", "headers": ["Conditions / rule", "Detail"],
             "rows": (sweat or []) + FUEL_FLUID},
            {"title": "Doing it cheaply · sugar beats gels", "headers": ["Topic", "Detail"], "rows": FUEL_CHEAP},
            {"title": "After · recover & rehydrate", "headers": ["Topic", "Detail"], "rows": FUEL_POST},
            {"title": "Alcohol · the honest version", "headers": ["Topic", "Detail"], "rows": FUEL_ALC},
            # Cav only: every row is keyed to his weight, his bloods and his peak block.
            # Nobody else in the dashboard asked, and the guard-rails would read as a
            # licence to diet if they turned up on a 44 km/wk plan.
            *([{"title": "Body composition · abs without a diet",
                "headers": ["Rule", "Detail"], "rows": FUEL_BODYCOMP}] if bodycomp else []),
            {"title": "Should I run today? · quick guide", "headers": ["Situation", "What to do"], "rows": decide},
        ],
    }


RESEARCH_NOTES = {
    "intro": "This plan isn't arbitrary — the phase structure, cut-back placement, hard/easy alternation and "
             "rest-day rules below are each grounded in specific training-science sources, reviewed 2026-07.",
    "sections": [
        {"title": "Phase structure (5 mesocycles)",
         "detail": "Base/Aerobic → Threshold intro → Lactate-Threshold + MP intro → Marathon-Specific (peak) → "
                    "Taper. This matches the consensus shape across Jack Daniels (Running Formula phases I–IV), "
                    "Pete Pfitzinger (Advanced Marathoning: Base / LT / Race-Prep / Taper), and Renato Canova's "
                    "funnel model (General → Fundamental → Special → Specific → short taper) — all converge on "
                    "4–5 phases for a build this long, with taper length staying fixed at 2–3 weeks regardless "
                    "of total plan length."},
        {"title": "Cut-back (deload) weeks",
         "detail": "Placed every ~3–6 weeks, cutting volume ~15–25%. Sourced from Pfitzinger's step-back weeks "
                    "and the broader coaching consensus (Laura Norris, RunnersConnect) of 15–33% volume drops "
                    "every 3–4 weeks to let fitness consolidate before the next load increase."},
        {"title": "Hard/easy long-run alternation (added 2026-07-16)",
         "detail": "Marathon-pace long runs now strictly alternate with easy long runs — no two hard long-run "
                    "weekends back-to-back, and the weekends either side of each tune-up half are forced easy. "
                    "Basis: single-run distance/intensity spikes are a stronger injury predictor than weekly-"
                    "volume jumps (JOSPT running-injury literature), and \"shock microcycles\" (stacking hard "
                    "efforts) are explicitly not recommended for sub-elite runners — steady progressive/"
                    "undulating loading with regular relief outperforms them for this population."},
        {"title": "Max 2 hard days per week",
         "detail": "Quality sessions are capped at two per week (e.g. Tue quality + EITHER Thu quality OR a hard "
                    "Sunday MP long run, never all three) — consistent with polarized/pyramidal training research "
                    "(Stephen Seiler) showing the bulk of volume should stay easy even as the marathon-specific "
                    "phase shifts intensity distribution from ~80/20 toward ~70/30 threshold-and-MP-heavy work."},
        {"title": "Rest days fixed to Monday + Saturday",
         "detail": "Runner preference, applied without compromising the two hard-day cap or long-run "
                    "alternation above."},
        {"title": "Marathon-pace (MP) progression timing",
         "detail": "MP segments enter the long run roughly 6–8 weeks before the peak-volume block, starting "
                    "short and building toward the largest MP-block long runs at peak — the standard Pfitzinger/"
                    "Hansons/Luke Humphrey pattern for when MP-specific work pays off without excess injury risk."},
        {"title": "Taper",
         "detail": "3-week taper, volume cut cumulatively (~roughly 75% → 50% → 30–35% of peak by race week), "
                    "intensity maintained and session frequency cut ≤20% — the most robust finding in the taper "
                    "literature (Mujika & Padilla's taper meta-analyses)."},
        {"title": "Altitude training — considered, not included",
         "detail": "Discussed 2026-07-16: a single week at altitude gives none of the hematological benefit "
                    "(EPO/red-cell-mass adaptations need a minimum ~3–4 weeks per Levine & Stray-Gundersen's "
                    "\"live high, train low\" research) and mostly adds hypoxic stress, poor sleep and slower "
                    "paces at the wrong moment. Verdict: skip a 1-week trip; a proper 3+ week camp placed in "
                    "the aerobic-base phase would be worth a separate conversation if it becomes an option."},
    ],
}

TIPS_COMMON = [
    ["Easy means EASY", "Most running should be conversational — even slower than feels 'proper'. That's where the engine is built."],
    ["The niggle rule", "Pain that changes your gait or worsens = stop. 2–3 easy/off days early beats 3 weeks off later."],
    ["Guard the long run", "The single most important marathon session — the last thing to sacrifice when the week gets messy."],
    ["Sleep is the #1 recovery tool", "7–9 h/night. Higher volume needs more recovery, not less."],
    ["Fuel the long ones", "Past 75 min take carbs on board and rehearse your race-day breakfast. Rates scale with duration — see Fuel & life for the full table."],
    ["Rotate 2 pairs of shoes", "Cuts injury risk, extends shoe life (~500–800 km). Buy race shoes by the tune-up and run 3–4 sessions in them."],
    ["Warm up the hard day", "10–15 min easy + a few strides before any tempo/threshold/VO2 work."],
    ["Respect cut-back weeks", "The down weeks are when fitness consolidates — don't 'top them up'."],
    ["Calibrate at the half", "The tune-up half sets your real race pace. Race the pace you EARNED, not the dream."],
    ["Start the race easy", "First few km should feel too easy. Hold back — the marathon starts at 30 km. Even pacing wins."],
    ["Race-day fuel clock", "Feed every 20–30 min from ~45 min in, with water — target 70–90 g carbs/hr over a marathon. Don't wait until you're empty."],
    ["Tokyo in early March", "~8–12°C, flat, fast — a great course. Dress for ~+10°C warmer than standing; throwaway layer at the start."],
    ["Nothing new two weeks out", "No new shoes, foods or bonus sessions. Lock the routine and trust the work."],
    ["Log everything", "Fill it in after each run — it keeps you honest and shows patterns before they become problems."],
]
