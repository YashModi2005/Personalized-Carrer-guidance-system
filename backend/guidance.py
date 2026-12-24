"""Turns a student's answers into careers, reasons and a plan. Fixed rules, nothing is trained.

Three parts are compared with every career:
  interests  how closely the quiz pattern follows the career's Holland letters (half of the result)
  strengths  the student's own rating of the abilities the work needs
  goals      how many of the student's chosen goals the work usually meets
Words the student typed can add a little. Then the route is checked: class, subjects, years, money and marks.
"""
from math import sqrt
from typing import Dict, List, Optional, Tuple

from assessment import FIELDS, IMPROVE, QUIZ, STRENGTHS, TYPES, VALUES
from careers import ANY_STREAM_ROUTE, CAREERS, COST, EXAMS, EXAM_MINIMUM, PAY, STREAM_ADVICE, SUBJECTS
from schemas import CareerMatch, Fit, Guidance, InterestType, Profile, Step
from text_match import find_match, split_answers

RESULTS, BLOCKED_RESULTS = 6, 3
WEIGHTS = {"interests": 0.5, "strengths": 0.3, "goals": 0.2}
LETTER_WEIGHTS = (3, 2, 1)
TYPED_BONUS, MAX_TYPED = 6, 2
TOO_LONG, TOO_COSTLY = 12, 8     # points taken off when the route does not fit the student's limits
STRONG, GOOD = 80, 65
SAME_GROUP = 3                   # at most this many results from one field, so the student sees real alternatives
COST_ORDER = ["low", "medium", "high"]


# ------------------------------------------------------------- the three parts
def type_means(profile: Profile) -> Dict[str, float]:
    return {t: sum(profile.quiz[i] for i, letter, _ in QUIZ if letter == t) / 4 for t in TYPES}


def interest_fit(means: Dict[str, float], code: str) -> Optional[float]:
    """Correlation between the student's six interests and the career's, as 0 to 100."""
    mine = list(means.values())
    career = [LETTER_WEIGHTS[code.index(t)] if t in code else 0 for t in TYPES]
    a, b = sum(mine) / 6, sum(career) / 6
    spread = sqrt(sum((x - a) ** 2 for x in mine) * sum((y - b) ** 2 for y in career))
    if max(mine) - min(mine) < 0.5:
        return None  # all interests look the same, so they say nothing about direction
    return 50 * (1 + sum((x - a) * (y - b) for x, y in zip(mine, career)) / spread)


def strength_fit(profile: Profile, needed: List[str]) -> float:
    return sum(profile.strengths[s] - 1 for s in needed) / len(needed) * 25


def goal_fit(profile: Profile, offers: List[str]) -> Optional[float]:
    if not profile.values:
        return None
    return 100 * len(set(profile.values) & set(offers)) / len(profile.values)


# -------------------------------------------------------------------- the route
def route_check(profile: Profile, career: dict) -> Tuple[str, str, float, List[str]]:
    """Status, route text, years still needed, and warnings."""
    subjects, allowed = SUBJECTS[career["needs"]]
    if profile.stage == "college":
        if career["title"] in ANY_STREAM_ROUTE:
            route, years, warning = ANY_STREAM_ROUTE[career["title"]]
            return "open", route, years, [warning]
        if career["grad"] is None:
            return "closed", career["route"], career["years"], [f"This needs a new first degree, with {subjects} in Class 12."]
        fields, text, years = career["grad"]
        if fields != "ANY" and profile.field not in fields.split():
            good = " or ".join(FIELDS[f].lower() for f in fields.split())
            return "closed", text, years, [f"This usually needs a degree in {good}."]
        return "open", text, years, []
    if profile.stage == "school" or profile.stream in allowed:
        return "open", career["route"], career["years"], []
    if career["title"] in ANY_STREAM_ROUTE:
        route, years, warning = ANY_STREAM_ROUTE[career["title"]]
        return "open", route, years, [warning]
    if career["needs"] in ("PCM", "MATHS") and profile.stage == "senior":
        return "closed", career["route"], career["years"], [f"This needs {subjects} in Class 11-12. Ask your school soon whether you can still change or add a subject."]
    return "closed", career["route"], career["years"], [f"This needs {subjects} in Class 11-12."]


def second_option(profile: Profile, career: dict) -> str:
    """The first career in the chain of second options that is still open to this student."""
    seen = [career["title"]]
    while (title := CAREERS[seen[-1]]["backup"]) not in seen:
        if route_check(profile, CAREERS[title])[0] != "closed":
            return title
        seen.append(title)
    # The chain came back to a career already seen: take the best open career that fits otherwise.
    means = type_means(profile)
    still_open = [t for t in CAREERS if t not in seen and route_check(profile, CAREERS[t])[0] != "closed"]
    return max(still_open, key=lambda t: (interest_fit(means, CAREERS[t]["code"]) or 0) + strength_fit(profile, CAREERS[t]["strengths"]))


def limit_warnings(profile: Profile, career: dict, years: float) -> Tuple[List[str], float]:
    warnings, minus = [], 0
    if years > int(profile.study):
        warnings.append(f"It takes about {years:g} more years of study, longer than the {profile.study} years you chose.")
        minus += TOO_LONG
    # The cost is for the route after Class 12, so it does not apply to graduates taking the shorter way.
    if profile.stage != "college" and profile.budget in COST_ORDER and COST_ORDER.index(career["cost"]) > COST_ORDER.index(profile.budget):
        warnings.append(f"The fees are often {COST[career['cost']].lower()}, above your budget. Look for government colleges and scholarships.")
        minus += TOO_COSTLY
    if profile.marks is not None and profile.stage != "college":
        for exam in career["exams"]:
            least, where = EXAM_MINIMUM.get(exam, (0, ""))
            if profile.marks < least:
                warnings.append(f"{exam} needs at least {least}% {where} for the general category, a little less for reserved categories. You entered {profile.marks:g}%.")
        if "JEE Main" in career["exams"] and career["needs"] == "PCM" and profile.marks < 75:
            warnings.append("NITs normally ask for 75% in Class 12 (65% for SC/ST) or a place in the top 20 percentile of your board. Other engineering colleges take less.")
    if career["hard"]:
        warnings.append("Very few applicants get in, so keep a second option ready.")
    if career["note"]:
        warnings.append(career["note"])
    return warnings, minus


# ------------------------------------------------------------------ explanations
def spoken(text: str) -> str:
    """A label from the questions, turned from "my" into "your"."""
    return text.lower().replace("myself", "yourself").replace(" my ", " your ")


def a_type(letter: str) -> str:
    name = TYPES[letter][0]
    return f"{'an' if name[0] in 'AEIOU' else 'a'} {name}"


def join(items: List[str]) -> str:
    return items[0] if len(items) == 1 else f"{', '.join(items[:-1])} and {items[-1]}"


def reasons(profile: Profile, career: dict, typed: List[Tuple[str, str]]) -> Tuple[List[str], List[str]]:
    why, watch = [], []
    main = career["code"][:2]
    liked = [text.lower() for i, t, text in QUIZ if t in main and profile.quiz[i] >= 4]
    disliked = [text.lower() for i, t, text in QUIZ if t == main[0] and profile.quiz[i] <= 2]
    if liked:
        why.append(f"You would enjoy these activities: {'; '.join(liked[:3])}.")
    good = [spoken(STRENGTHS[s]) for s in career["strengths"] if profile.strengths[s] >= 4]
    if good:
        why.append(f"You rated yourself well in {join(good)}.")
    met = [spoken(VALUES[v]) for v in profile.values if v in career["values"]]
    if met:
        why.append(f"It can give you what you want: {join(met)}.")
    if typed:
        why.append(f"You wrote that you like {join([answer for answer, _ in typed])}.")
    if disliked:
        watch.append(f"You would not enjoy this, and it is part of the work: {'; '.join(disliked[:2])}.")
    weak = [spoken(STRENGTHS[s]) for s in career["strengths"] if profile.strengths[s] <= 2]
    if weak:
        watch.append(f"The work needs {join(weak)}, which you rated low. Your plan includes a way to improve.")
    return why, watch


def make_plan(profile: Profile, career: dict, route: str, backup: str, closed_because: str = "") -> List[Step]:
    links = {e: EXAMS[e] for e in career["exams"] if EXAMS[e]}
    if closed_because:
        return [
            Step(when="Start with what is open", what=f"Look at {backup}. You can apply for it from where you are now."),
            Step(when="What is missing", what=closed_because),
            Step(when="If you still want this career", what="Ask the college, and a school or open school such as NIOS, whether you can add what is missing and whether it will be accepted. Get the answer in writing before you pay for anything."),
            Step(when="Only if they say yes", what=f"The usual way in: {route}.", links=links),
        ]
    exams = join(career["exams"]) if career["exams"] else ""
    steps = [Step(when="This week", what=f"Try it out: {career['try_now'][0].lower() + career['try_now'][1:]}.")]
    weakest = min(career["strengths"], key=lambda s: profile.strengths[s])
    if profile.strengths[weakest] <= 3:
        steps.append(Step(when="This month", what=f"Get better at {spoken(STRENGTHS[weakest])}. {IMPROVE[weakest]}"))
    else:
        steps.append(Step(when="This month", what="Talk to two people who do this work. Ask what they like, what they dislike and how they started."))

    if profile.stage == "college":
        steps.append(Step(when="Next 6 months", what=f"{route}.", links=links))
        steps.append(Step(when="Alongside", what=f"Build these skills and one project or piece of experience that shows them: {join(career['skills'])}."))
    else:
        apply = f"Apply: {route}." + (f" Entrance: {exams}, depending on the college." if exams else "")
        if profile.stage == "school":
            text = f"Choose {STREAM_ADVICE[career['stream']]}."
            if career["needs"] != "ANY":
                text += f" You need {SUBJECTS[career['needs']][0]} for this career."
            elif career["stream"] != "ANY":
                text += " Other streams can get there too."
            if "Class 10" in career["route"]:
                text += " You can also start a diploma or ITI course after Class 10 instead of Class 11."
            steps.append(Step(when="Choosing for Class 11", what=text))
            steps.append(Step(when="Class 11 and 12", what=(f"Prepare for {exams} alongside school. " if exams else "") + f"Start learning: {join(career['skills'][:2])}.", links=links))
            steps.append(Step(when="After Class 12", what=apply))
        elif profile.stage == "senior":
            steps.append(Step(when="Until your Class 12 exams", what=(f"Check dates and rules for {exams}, and prepare alongside school. " if exams else "") + f"Start learning: {join(career['skills'][:2])}.", links=links))
            steps.append(Step(when="After Class 12", what=apply))
        else:
            steps.append(Step(when="Now", what=apply, links=links))
        steps.append(Step(when="During your course", what=f"Build these skills: {join(career['skills'])}. Do at least one internship or practical placement."))
    steps.append(Step(when="Second option", what=f"If this does not work out, look at {backup}."))
    return steps


# --------------------------------------------------------------------- results
def evaluate(title: str, profile: Profile) -> CareerMatch:
    """How one career fits this student."""
    career = CAREERS[title]
    parts = {
        "interests": interest_fit(type_means(profile), career["code"]),
        "strengths": strength_fit(profile, career["strengths"]),
        "goals": goal_fit(profile, career["values"]),
    }
    used = {k: v for k, v in parts.items() if v is not None}
    score = sum(WEIGHTS[k] * v for k, v in used.items()) / sum(WEIGHTS[k] for k in used)

    keywords = career["words"] + [career["title"]]
    typed = [(a, m) for a in split_answers(profile.likes) if (m := find_match(a, keywords))]
    score += TYPED_BONUS * min(len(typed), MAX_TYPED)

    status, route, years, route_warnings = route_check(profile, career)
    limits, minus = limit_warnings(profile, career, years)
    score -= minus
    why, watch = reasons(profile, career, typed)

    backup = second_option(profile, career)
    # A label needs support from the interests too, not only from goals and strengths.
    interests = parts["interests"]
    level = "Strong" if score >= STRONG and (interests or 0) >= 70 else "Good" if score >= GOOD and (interests is None or interests >= 55) else "Possible"
    return CareerMatch(
        title=title, group=career["group"], about=career["about"], level=level, score=round(score, 1),
        fit=Fit(**{k: None if v is None else round(v) for k, v in parts.items()}),
        why=why, watch=route_warnings + watch + limits, route_status=status, route=route,
        study_time="Can start right away" if years == 0 else f"About {years:g} more year{'s' if years != 1 else ''}" if profile.stage == "college" else f"About {years:g} year{'s' if years != 1 else ''} after Class 12",
        cost="Depends on the course" if profile.stage == "college" else COST[career["cost"]], pay=PAY[career["pay"]],
        exams={e: EXAMS[e] for e in career["exams"]}, skills=career["skills"], try_now=career["try_now"], backup=backup,
        plan=make_plan(profile, career, route, backup, route_warnings[0] if status == "closed" else ""),
    )


def pick(ranked: List[CareerMatch], limit: int) -> List[CareerMatch]:
    chosen, per_group = [], {}
    for match in ranked:
        if per_group.get(match.group, 0) < SAME_GROUP:
            per_group[match.group] = per_group.get(match.group, 0) + 1
            chosen.append(match)
        if len(chosen) == limit:
            break
    return chosen


def stream_advice(matches: List[CareerMatch]) -> str:
    """For students before Class 11: what the closest career needs, and what that means for the next four."""
    first, others = matches[0].title, [m.title for m in matches[1:5]]
    stream, needs = CAREERS[first]["stream"], CAREERS[first]["needs"]
    if stream == "ANY":
        strict = [t for t in others if CAREERS[t]["needs"] != "ANY"]
        text = f"Any stream works for {first}, so choose subjects you enjoy and score well in."
        return text + "".join(f" {t} needs {SUBJECTS[CAREERS[t]['needs']][0]}." for t in strict)
    chosen = "PCM" if stream == "SCI" else stream
    text = f"{STREAM_ADVICE[stream]} is the best choice for {first}" + (", because the subjects are required." if needs != "ANY" else ", but other streams can get there too.")
    lost = [t for t in others if chosen not in SUBJECTS[CAREERS[t]["needs"]][1]]
    kept = [t for t in others if t not in lost]
    if kept:
        text += f" It also keeps {join(kept)} open."
    if lost:
        text += f" It would close {join(lost)}."
    return text


def get_guidance(profile: Profile) -> Guidance:
    means = type_means(profile)
    flat_quiz = max(means.values()) - min(means.values()) < 0.5
    if flat_quiz and len(set(profile.strengths.values())) == 1 and not split_answers(profile.likes):
        return Guidance(is_valid=False, message="All your answers are almost the same, so we cannot see a direction. Go back and use the full range: mark what you would love and what you would hate.")

    ranked = sorted((evaluate(t, profile) for t in CAREERS if t not in profile.exclude), key=lambda m: (-m.score, m.title))
    matches = pick([m for m in ranked if m.route_status != "closed"], RESULTS)
    if not matches:
        return Guidance(is_valid=False, message="You have ruled out every career we know. Start a new assessment to see them again.")
    blocked = [m for m in ranked if m.route_status == "closed" and m.level != "Possible" and m.score > matches[-1].score][:BLOCKED_RESULTS]

    order = sorted(TYPES, key=lambda t: -means[t])
    if flat_quiz:
        summary = "You like many kinds of activities about equally, so these results rely more on your strengths and goals."
    else:
        summary = f"You are mostly {a_type(order[0])} and {a_type(order[1])}: you enjoy {TYPES[order[0]][1]}, and {TYPES[order[1]][1]}."
    return Guidance(
        summary=summary, stream_advice=stream_advice(matches) if profile.stage == "school" else "",
        interests=[InterestType(letter=t, name=TYPES[t][0], about=TYPES[t][1], score=round((means[t] - 1) * 25)) for t in order],
        matches=matches, blocked=blocked)
