"""Offline pathway, retrieval practice and progress. No learner identity required."""
from datetime import date
import json

from .fieldwork import EPISODES, LABS, LEADS
from .missions import MODULES

KEY = "journey:1"
PREFS = {
    "experience": ("New to security", "Some experience", "Regular practice"),
    "coding": ("Never coded", "Know the basics", "Write programs"),
    "interest": ("Everyday safety", "Investigations", "Python", "Systems"),
    "minutes": ("5", "10", "15", "20"),
    "style": ("Plain language", "Everyday examples", "Technical detail"),
}
DEFAULTS = {k: v[0] for k, v in PREFS.items()}
DEFAULTS["share"] = False
INDEX = {key: i for i, lesson in enumerate(MODULES) for key in lesson.work}
SIZE = len(MODULES)
INTERVALS = (1, 3, 7, 14, 30)


def catalog():
    return {"prefs": PREFS, "episodes": EPISODES, "modules": [
        {"rank": m.rank, "skill": m.skill, "work": m.work, "diagram": m.diagram,
         "guide": m.guide, "exam": m.exam[:2], "review": m.review[:2],
         "lab": {"area": lab.area, "title": lab.title, "story": lab.story,
                 "task": lab.task, "cards": lab.cards, "count": len(lab.picks),
                 "options": lab.options, "ordered": lab.ordered, "hint": lab.hint,
                 "leads": [item[0] for item in LEADS.get(i, ())]}}
        for i, (m, lab) in enumerate(zip(MODULES, LABS))]}


def valid_profile(p):
    return (isinstance(p, dict) and set(p) == set(DEFAULTS)
            and type(p["share"]) is bool and all(p[k] in v for k, v in PREFS.items()))


def load(db):
    # Restored snapshots may be from a different version. Fail closed and
    # leave the original bytes intact instead of silently resetting progress.
    try:
        raw = db.get(KEY, "{}")
        if not isinstance(raw, str) or len(raw) > 32768:
            raise ValueError
        data = json.loads(raw)
        if not isinstance(data, dict) or not valid_profile(data.get("profile", DEFAULTS)):
            raise ValueError
        levels = data.setdefault("levels", [{} for _ in MODULES])
        if not isinstance(levels, list) or len(levels) != SIZE:
            raise ValueError
        for i, v in enumerate(levels):
            if not isinstance(v, dict):
                raise ValueError
            for flag in ("lab", "exam"):
                if type(v.get(flag, False)) is not bool:
                    raise ValueError
            if v.get("exam") and (not v.get("lab") or (i and not levels[i-1].get("exam"))):
                raise ValueError
            if v.get("lab") and not lab_open(i, levels):
                raise ValueError
            if v.get("lab") and i in LEADS and (type(v.get("lead")) is not int or v["lead"] not in (0, 1)):
                raise ValueError
            if type(v.get("interval", 0)) is not int or v.get("interval", 0) not in range(len(INTERVALS)):
                raise ValueError
            if type(v.get("misses", 0)) is not int or v.get("misses", 0) not in range(1000):
                raise ValueError
            allowed = (*MODULES[i].work, "review", "lab", "exam")
            wrong = v.get("retry", [])
            if (not isinstance(wrong, list) or len(wrong) > len(allowed)
                    or any(k not in allowed for k in wrong) or len(set(wrong)) != len(wrong)):
                raise ValueError
            if "due" in v:
                date.fromordinal(v["due"])
        if data.get("finished"):
            date.fromisoformat(data["finished"])
            if not levels[-1].get("exam"):
                raise ValueError
        if any(type(data.get(k, 0)) is not int for k in ("day", "daily", "streak")):
            raise ValueError
        if not isinstance(data.get("tasks", []), list):
            raise ValueError
        return data
    except (ValueError, TypeError, OverflowError, RecursionError):
        raise ValueError("Learning data unreadable. Keep this workspace and restore a trusted backup.") from None


def save(db, data):
    db.db.execute("INSERT OR REPLACE INTO workspace(key,value) VALUES(?,?)",
                  (KEY, json.dumps(data, separators=(",", ":"))))


def today():
    return date.today().toordinal()


def active(data, day, key):
    # A single rest day in each run can bridge two active days.
    prev = data.get("day", 0)
    if prev != day:
        gap = day - prev
        if gap == 2 and not data.get("rest"):
            data["rest"] = True
        elif gap != 1:
            data.update(streak=0, rest=False)
        data.update(day=day, tasks=[], streak=data.get("streak", 0) + 1)
    if key not in data["tasks"]:
        data["tasks"].append(key)


def schedule(level, day, passed, kind):
    """Only the corresponding exercise can clear an unresolved mistake."""
    retry = level.setdefault("retry", [])
    if not passed:
        if kind not in retry:
            retry.append(kind)
        level.update(due=day, misses=min(999, level.get("misses", 0)+1), interval=0)
        return False
    recovered = kind in retry
    if recovered:
        retry.remove(kind)
    if not retry and level.get("due", 0) <= day:
        step = level.get("interval", 0)
        level.update(due=day + INTERVALS[step], interval=min(step + 1, len(INTERVALS)-1))
    return recovered


def record(db, key, passed):
    """Existing exercise and review schedule use the same transaction."""
    with db.db:
        db.db.execute("BEGIN IMMEDIATE")
        db.db.execute("""
            INSERT INTO practice(topic, attempts, passed) VALUES(?,1,?)
            ON CONFLICT(topic) DO UPDATE SET attempts=attempts+1,
                passed=MAX(practice.passed, excluded.passed)
        """, (key, int(passed)))
        if key in INDEX:
            data, day = load(db), today()
            level = data["levels"][INDEX[key]]
            if schedule(level, day, passed, key):
                data["recovered"] = True
            if passed:
                active(data, day, key)
            save(db, data)


def lab_open(i, levels):
    if i not in EPISODES[1:]:
        return True
    return bool(levels[EPISODES[EPISODES.index(i)-1]].get("lab"))


def priority(key, profile):
    # Prerequisites stay intact. Interests reorder suggestions within a level.
    goal = profile["interest"]
    if key.startswith("studio:"):
        return 0 if goal == "Python" and profile["coding"] != PREFS["coding"][0] else 4
    if key.startswith("academy:py-"):
        return 1 if goal == "Python" or profile["coding"] == PREFS["coding"][0] else 3
    if key.startswith("lab:"):
        return 1 if goal == "Systems" else 3
    if not key.startswith("academy:"):
        return 1 if goal == "Investigations" or profile["experience"] == PREFS["experience"][2] else 3
    return 2


def snapshot(db, progress):
    data, day = load(db), today()
    levels = data["levels"]
    profile = data.get("profile", DEFAULTS)
    result, reviews = [], []
    xp = passed = labs = 0
    for i, (m, v) in enumerate(zip(MODULES, levels)):
        missing = [k for k in m.work if not progress.get(k, {}).get("passed")]
        missing.sort(key=lambda k: priority(k, profile))
        lab = bool(v.get("lab"))
        exam = bool(v.get("exam"))
        count = len(m.work) - len(missing)
        xp += count * 10 + 25 * lab + 40 * exam
        done = count + int(lab) + int(exam)
        lead = ""
        if i in EPISODES[1:] and lab_open(i, levels):
            prev = EPISODES[EPISODES.index(i)-1]
            lead = LEADS[prev][levels[prev]["lead"]][1]
        result.append({"done": done, "total": len(m.work)+2, "exam": exam, "lab": lab,
                       "open": lab_open(i, levels), "lead": lead, "choice": v.get("lead"),
                       "next": missing[0] if missing else None,
                       "unlocked": i == passed, "ready": i == passed and lab and not missing,
                       "retry": v.get("retry", []), "misses": v.get("misses", 0),
                       "due": date.fromordinal(v["due"]).isoformat() if "due" in v else ""})
        if v.get("due", day+1) <= day:
            reviews.append(i)
        passed += int(exam)
        labs += int(lab)
    reviews.sort(key=lambda i: (not levels[i].get("retry"), levels[i]["due"], i))
    gap = day - data.get("day", 0)
    streak = data.get("streak", 0) if 0 <= gap <= (1 if data.get("rest") else 2) else 0
    episode_count = sum(result[i]["lab"] for i in EPISODES)
    badges = [title for title, earned in (
        ("First step", xp > 0), ("Field researcher", labs >= 3),
        ("Night watch", episode_count == len(EPISODES)), ("On a roll", streak >= 3),
        ("Second look", data.get("recovered")), ("Path complete", passed == SIZE)) if earned]
    return {"profile": profile, "configured": "profile" in data, "levels": result,
            "passed": passed, "xp": xp, "streak": streak, "rest": bool(streak and data.get("rest")),
            "daily": day % SIZE, "dailyDone": data.get("daily") == day, "due": reviews,
            "activities": len(data.get("tasks", [])) if not gap else 0,
            "target": int(profile["minutes"]) // 5, "badges": badges,
            "episodes": episode_count, "labs": labs, "finished": data.get("finished", "")}


def update(db, request):
    with db.db:
        db.db.execute("BEGIN IMMEDIATE")
        data, day = load(db), today()
        op, i = request.get("op"), request.get("index")
        if op == "profile":
            p = request.get("profile")
            if not valid_profile(p):
                raise ValueError("Choose a valid learning preference.")
            data["profile"] = p
            save(db, data)
            return {"correct": True, "feedback": "Plan saved on this device."}
        if type(i) is not int or not 0 <= i < SIZE or op not in ("lab", "exam", "review", "daily"):
            raise ValueError("Choose an available activity.")
        choice, levels = request.get("choice"), data["levels"]
        if type(choice) is not int or not 0 <= choice < 3:
            raise ValueError("Choose an available response.")
        v, m, lab = levels[i], MODULES[i], LABS[i]
        if op == "lab":
            if not lab_open(i, levels):
                raise ValueError("Complete the previous chapter first.")
            picks = request.get("picks")
            if (type(picks) is not list or len(picks) != len(lab.picks)
                    or any(type(x) is not int or not 0 <= x < len(lab.cards) for x in picks)
                    or len(set(picks)) != len(picks)):
                raise ValueError("Check your evidence selection.")
            lead = request.get("lead")
            if i in LEADS and (type(lead) is not int or lead not in (0, 1)):
                raise ValueError("Choose a lead to follow.")
            evidence = tuple(picks) == lab.picks if lab.ordered else set(picks) == set(lab.picks)
            passed = evidence and choice == lab.answer
            feedback = lab.debrief if passed else ("Evidence fits. Reconsider your conclusion." if evidence else lab.hint)
            if passed:
                v["lab"] = True
                if i in LEADS:
                    v["lead"] = lead
        else:
            if op == "daily" and i != day % SIZE:
                raise ValueError("Today’s question has changed. Reopen the overview.")
            if op == "exam":
                progress = db.progress()
                if (not v.get("lab") or not all(l.get("exam") for l in levels[:i])
                        or not all(progress.get(k, {}).get("passed") for k in m.work)):
                    raise ValueError("Finish the earlier checkpoints and this level’s activities first.")
                question = m.exam
            else:
                question = m.review
            passed = choice == question[2]
            feedback = question[3] if passed else m.guide[0]
            if passed and op == "exam":
                v["exam"] = True
                if i == SIZE - 1:
                    data.setdefault("finished", date.fromordinal(day).isoformat())
            if passed and op == "daily":
                data["daily"] = day
        kind = "review" if op == "daily" else op
        if passed:
            active(data, day, kind + "/" + str(i))
        if schedule(v, day, passed, kind):
            data["recovered"] = True
        save(db, data)
        return {"correct": passed, "feedback": feedback}


def retry_title(index, key):
    # Only called with validated catalog identifiers.
    from .academy import BY_ID
    from .studio import CHALLENGE_MAP
    if key.startswith("academy:"):
        return BY_ID[key[8:]].title
    if key.startswith("studio:"):
        return CHALLENGE_MAP[key[7:]]["title"]
    return {"review": MODULES[index].skill, "lab": LABS[index].title,
            "exam": MODULES[index].rank + " checkpoint", "lab:network-journey": "Network lab"}.get(key, key)


def mentor(db, index=None):
    """Only fixed lesson text, bounded selections and computed topics. Never notes or code."""
    snap = snapshot(db, db.progress())
    p = snap["profile"]
    i = index if index is not None else min(snap["passed"], SIZE-1)
    m = MODULES[i]
    style = PREFS["style"].index(p["style"])
    focus = next((MODULES[j].skill for j in snap["due"]), m.skill)
    missed = "none pending"
    for j in snap["due"]:
        if snap["levels"][j]["retry"]:
            missed = retry_title(j, snap["levels"][j]["retry"][0])
            break
    strength = next((MODULES[j].skill for j, v in reversed(list(enumerate(snap["levels"]))) if v["exam"]), "none yet")
    guide = (m.guide[style] + "\n\n" + m.guide[(style+1) % 3] + "\n\nThink it through\n" + m.review[0])
    context = ""
    if p["share"]:
        context = (f"Learning profile: {p['experience']}, {p['coding']}. Goal: {p['interest']}. "
                   f"Prefer {p['style']}. Session target: {p['minutes']} minutes. Last checkpoint: {strength}. "
                   f"Review focus: {focus}. Recent difficulty: {missed}. Stage: {m.rank}. Ask one guiding question.")
    return guide, context
