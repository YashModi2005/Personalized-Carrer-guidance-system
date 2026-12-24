"""The career coach: a rule-based chat about the student's own results.

It looks for key phrases, and for career names, and answers from the career list and
the student's profile. It is not a language model and says so when it has no answer.
"""
import json
import re
from typing import List, Optional

import database
from assessment import BUDGET, IMPROVE, STREAMS, STRENGTHS, VALUES
from careers import CAREERS, SUBJECTS
from guidance import evaluate, get_guidance, join, spoken
from schemas import CareerMatch, ChatMessage, ChatResponse, Guidance, Profile

# Checked from top to bottom, so specific topics come before broad ones.
INTENTS = [(name, re.compile(pattern, re.I)) for name, pattern in [
    ("crisis", r"\b(suicid\w*|kill myself|end my life|want to die|self.?harm|hurt myself|hopeless|depress\w*)\b"),
    ("interview_mode", r"\b(mock interview|(start|begin) (an |the |my )?interview|practi[cs]e (interview|questions?)|interview (practi[cs]e|questions?)|test me|quiz me)\b"),
    ("parents", r"\b(parents?|father|mother|mom|dad|papa|mummy|family)\b"),
    ("confused", r"\b(confus\w*|don'?t know|do not know|no idea|unsure|not sure|(can'?t|cannot|help me) (choose|decide))\b"),
    ("dislike", r"\b((don'?t|do not|didn'?t|never) (really )?(like|enjoy|want|love)|hate|dislike|not interested|bored of|not for me)\b"),
    ("interview_tips", r"\binterviews?\b"),
    ("backup", r"\b(back.?up|plan b|second option|fail\w*|if i (don'?t|do not|can'?t)|not (selected|clear\w*))\b"),
    ("fees", r"\b(fees?|costs?|afford\w*|scholarships?|budget|loans?|expensive|cheap\w*)\b"),
    ("marks", r"\b(marks?|percent\w*|cut.?offs?|eligib\w*|weak in|low score)\b"),
    ("stream", r"\b(streams?|subjects?|class 11|11th|pcm|pcb|science or commerce|arts or)\b"),
    ("exams", r"\b(exams?|entrance|tests?|neet|jee|cuet|clat|nda|nata|upsc)\b"),
    ("salary", r"\b(salar(y|ies)|pay|paid|money|package|earn\w*|income|lpa|ctc)\b"),
    ("time", r"\b(how long|years?|duration|age)\b"),
    ("today", r"\b(today|this week|right now|try|first step|start(ing)?|begin)\b"),
    ("roadmap", r"\b(road ?map|steps?|plan|how (do|can|to) i? ?(become|get)|what next|next|route|degree|colleges?|courses?)\b"),
    ("explanation", r"\b(why|reasons?|explain|how (does|did|do) (this|it|i|you) match|suits? me|good for me|right for me)\b"),
    ("compare", r"\b(compare|versus|vs|better|difference)\b"),
    ("alternatives", r"\b(other|another|alternatives?|different|else|similar|options?)\b"),
    ("improve", r"\b(gaps?|missing|lack\w*|improve|weak\w*|better at)\b"),
    ("skills", r"\b(skills?|learn|study|need to know)\b"),
    ("difficulty", r"\b(hard|difficult\w*|tough|easy|challeng\w*|problems?|risks?)\b"),
    ("top_match", r"\b(match\w*|careers?|paths?|recommend\w*|suggest\w*|results?|jobs?)\b"),
    ("greeting", r"^\W*(hi+|hello|hey|namaste|good (morning|afternoon|evening))\b"),
    ("thanks", r"\b(thanks?|thank you|great|ok(ay)?|cool)\b"),
    ("help", r"\b(help|what can you do|topics?|coach)\b"),
]]
# Other names students use for the careers in the list
NAMES = {
    "engineer in computers": "Software Developer", "software engineer": "Software Developer", "programmer": "Software Developer", "coder": "Software Developer",
    "doctor": "Doctor (MBBS)", "mbbs": "Doctor (MBBS)", "ca": "Chartered Accountant (CA)", "chartered accountant": "Chartered Accountant (CA)",
    "accountant": "Chartered Accountant (CA)", "company secretary": "Company Secretary (CS)", "ias": "Civil Servant (IAS / IPS)", "ips": "Civil Servant (IAS / IPS)",
    "civil servant": "Civil Servant (IAS / IPS)", "ssc": "Government Officer (SSC)", "government job": "Government Officer (SSC)",
    "teacher": "School Teacher", "professor": "College Professor", "counsellor": "School Counsellor", "pilot": "Commercial Pilot", "army": "Defence Officer",
    "navy": "Defence Officer", "air force": "Defence Officer", "soldier": "Defence Officer", "police": "Police Officer", "vet": "Veterinarian", "scientist": "Research Scientist",
    "air hostess": "Cabin Crew", "animator": "Animator / VFX Artist", "actor": "Actor / Theatre Artist", "film maker": "Film Maker / Video Editor",
    "video editor": "Film Maker / Video Editor", "businessman": "Entrepreneur", "own business": "Entrepreneur", "makeup artist": "Beauty and Hair Professional",
    "mechanic": "Automobile Technician", "farmer": "Agriculture Specialist", "singer": "Musician", "athlete": "Professional Athlete", "ui designer": "UI/UX Designer",
    "ux designer": "UI/UX Designer", "writer": "Content Writer", "advocate": "Lawyer", "gym trainer": "Fitness Trainer", "merchant navy": "Merchant Navy Officer",
    "nutritionist": "Dietitian", "cricketer": "Professional Athlete",
}
NAMES.update({title.lower(): title for title in CAREERS})
NAME_PATTERN = re.compile(r"(?<!\w)(" + "|".join(re.escape(n) for n in sorted(NAMES, key=len, reverse=True)) + r")s?(?!\w)", re.I)

QUESTION = re.compile(r"Question (\d+) of \d+")
STOP_INTERVIEW = re.compile(r"\b(end|stop|exit|quit|finish)\b", re.I)
MENU = ["Why this career?", "What should I do this week?", "Which exams do I need?", "Show other careers", "How do I talk to my parents?", "Start mock interview"]


def clean(message: str) -> str:
    return message.replace("\u2019", "'")


def detect_intent(message: str) -> str:
    return next((name for name, pattern in INTENTS if pattern.search(clean(message))), "unknown")


def named_careers(message: str) -> List[str]:
    return list(dict.fromkeys(NAMES[m.group(1).lower()] for m in NAME_PATTERN.finditer(clean(message))))


def bullets(items: List[str]) -> str:
    return "\n".join(f"- {i}" for i in items)


def interview_questions(career: dict) -> List[str]:
    strength = spoken(STRENGTHS[career["strengths"][0]])
    return [
        f"Why do you want to work as {'an' if career['title'][0] in 'AEIO' else 'a'} {career['title']}?",
        f"This work needs {strength}. Tell me about a time you used it.",
        f"What have you done so far to learn about {career['skills'][0].lower()}?",
        "Describe a problem that was hard to solve. How did you solve it?",
        "What do you think is the hardest part of this work, and how would you handle it?",
    ]


class CareerCoachAgent:
    def process_message(self, chat: ChatMessage, user_id: int) -> ChatResponse:
        intent = detect_intent(chat.message)
        if intent == "crisis":  # comes before everything else, even an interview
            return self._reply(intent, "I'm sorry you are going through this. I'm only a simple program, but real people can help right now. "
                               "In India you can call **Tele-MANAS on 14416**, free at any hour, or **Childline on 1098** if you are under 18. "
                               "If you are in danger, call **112**. Please also tell an adult you trust today.", [])

        profile = self._profile(chat.context, user_id)
        guidance = get_guidance(profile) if profile else None
        if guidance is None or not guidance.is_valid:
            return self._reply("no_profile", "I don't have your results yet. Please complete the career assessment first, then ask me again.", [])

        named = named_careers(chat.message)
        top = guidance.matches[0]
        previous = database.get_user_chats(user_id, limit=1, session_id=chat.session_id)
        asked = QUESTION.search(previous[-1]["response"]) if previous else None
        if asked:  # an interview is running, so this message is an answer
            if STOP_INTERVIEW.search(chat.message) and len(chat.message.split()) <= 4:
                return self._reply("interview_mode", "Interview ended. You can start it again at any time.", ["Interview tips", "What should I do this week?"])
            running = re.search(r"\(for (.+?)\)\n", previous[-1]["response"])
            return self._interview(running.group(1) if running and running.group(1) in CAREERS else top.title, int(asked.group(1)) + 1)
        if intent == "interview_mode":
            return self._interview(named[0] if named else top.title, 1)

        if len(named) > 1:
            return self._reply("compare", self._compare([evaluate(t, profile) for t in named[:3]]), ["Why this career?", "Show other careers"])
        focus = evaluate(named[0], profile) if named else top
        if named and intent in ("unknown", "top_match", "help", "greeting", "thanks", "confused"):
            intent = "about"
        text, suggestions = self._answer(intent, focus, guidance, profile)
        return self._reply(intent, text, suggestions)

    @staticmethod
    def _reply(intent, text, suggestions) -> ChatResponse:
        return ChatResponse(response=text, intent=intent, suggestions=suggestions)

    @staticmethod
    def _profile(profile: Optional[Profile], user_id: int) -> Optional[Profile]:
        """The profile on screen, or else the one from the student's last assessment."""
        if profile:
            return profile
        saved = database.get_latest_recommendation(user_id)
        return Profile(**json.loads(saved["profile_json"])) if saved and saved["profile_json"] else None

    def _interview(self, title: str, number: int) -> ChatResponse:
        questions = interview_questions(CAREERS[title])
        if number > len(questions):
            return self._reply("interview_mode", "That was the last question. I can't grade answers, so go through them with a teacher, a friend or someone in the field.",
                               ["Interview tips", "What should I do this week?"])
        intro = "Write your answer and I will ask the next question. I can't grade answers.\n\n" if number == 1 else ""
        return self._reply("interview_mode", f"{intro}Question {number} of {len(questions)} (for {title})\n\n**{questions[number - 1]}**", ["Skip to next", "End interview"])

    @staticmethod
    def _compare(careers: List[CareerMatch]) -> str:
        lines = [f"**{c.title}**: {c.level.lower()} match for you. {c.study_time}. Fees: {c.cost.lower()}. Rough starting pay: {c.pay.lower()}."
                 + (f" Watch out: {c.watch[0]}" if c.watch else "") for c in careers]
        best = max(careers, key=lambda c: (c.route_status != "closed", c.score))
        return f"{bullets(lines)}\n\nFrom your answers, **{best.title}** fits you better. Try both for a week before you decide."

    @staticmethod
    def _answer(intent: str, focus: CareerMatch, guidance: Guidance, profile: Profile):
        name, career = f"**{focus.title}**", CAREERS[focus.title]
        others = [m for m in guidance.matches if m.title != focus.title]
        blocked = f"\n\n**Important:** {focus.watch[0]}" if focus.route_status == "closed" else ""

        if intent == "about":
            text = f"{name}: {focus.about} From your answers it is a **{focus.level.lower()} match**."
            text += f"\n\nWhat fits:\n{bullets(focus.why)}" if focus.why else "\n\nNothing in your answers points strongly to it."
            text += f"\n\nWhat to think about:\n{bullets(focus.watch)}" if focus.watch else ""
            return text, [f"How do I become {focus.title}?", f"Which exams for {focus.title}?", "Show other careers"]
        if intent == "top_match":
            return f"Your closest match is {name} ({focus.level.lower()}). {guidance.summary}", ["Why this career?", "Show other careers", "What should I do this week?"]
        if intent == "explanation":
            text = f"{name} is a {focus.level.lower()} match for you."
            text += f"\n\n{bullets(focus.why)}" if focus.why else " Few of your answers point to it."
            text += f"\n\nWhat to think about:\n{bullets(focus.watch)}" if focus.watch else ""
            return text, ["Show other careers", "What should I do this week?"]
        if intent == "confused":
            return ("That is normal, and you don't have to decide today. Try this:\n\n"
                    f"1. This week, try one small thing: {focus.try_now[0].lower() + focus.try_now[1:]}.\n"
                    f"2. Next week, try one for {others[0].title}: {others[0].try_now[0].lower() + others[0].try_now[1:]}.\n"
                    "3. Write down which one you wanted to continue. That tells you more than any test.", ["Compare my top careers", "Show other careers"]) if others else (
                    f"That is normal. This week, try one small thing: {focus.try_now}.", ["Why this career?"])
        if intent == "parents":
            facts = [f"How you get there: {focus.route}.", f"Time: {focus.study_time}. Fees: {focus.cost.lower()}.", f"Rough starting pay: {focus.pay.lower()}. Check this with someone who does the work.",
                     f"Your second option: {focus.backup}."]
            fits = f"From your answers, {name} is a {focus.level.lower()} match for you.{blocked}\n\n"
            return (f"{fits}Parents usually worry about safety and money, so bring facts:\n\n{bullets(facts)}\n\n"
                    "Ask what worries them most and listen first. Then suggest that you all talk to a teacher or someone in the job.", ["What are the fees?", "What if I fail?"])
        if intent == "dislike":
            return ("That is useful to know. If you mean a career, press **Not for me** on it in your results and the list will change. "
                    "If you mean a subject or an activity, take the assessment again and rate it lower.", ["Show other careers", "Why this career?"])
        if intent in ("alternatives", "compare"):
            if not others:
                return f"{name} is the only career left in your results.", ["Why this career?"]
            if intent == "compare":
                return CareerCoachAgent._compare([focus, *others[:2]]), ["Why this career?", "What should I do this week?"]
            return "Your other matches:\n\n" + bullets([f"**{c.title}** ({c.level.lower()}): {c.about}" for c in others[:5]]), ["Compare my top careers", "Why this career?"]
        if intent == "backup":
            plan_b = evaluate(focus.backup, profile)
            return (f"If {name} does not work out, look at **{plan_b.title}**: {plan_b.about} It is a {plan_b.level.lower()} match for you. {plan_b.route}.\n\n"
                    "Apply for both at the same time, so one bad exam day does not cost you a year.", [f"Tell me about {plan_b.title}", "Which exams do I need?"])
        if intent == "fees":
            budget = f" You chose {BUDGET[profile.budget].lower()} as your budget." if profile.budget != "unsure" else ""
            return (f"Course fees for {name}: {focus.cost.lower()}.{budget} {career['note']}\n\nTo pay less, look at government colleges first, then at the National Scholarship Portal (scholarships.gov.in) and your state's scholarships."
                    "\n\nThe fee is a rough guide, so check each college's own page.", ["Which exams do I need?", "What if I fail?"])
        if intent == "marks":
            notes = [w for w in focus.watch if "%" in w]
            mine = f"You entered {profile.marks:g}%. " if profile.marks is not None else ""
            return (f"{mine}" + (bullets(notes) if notes else f"I don't know of a marks limit that blocks you from {name}. Good colleges still set their own cut-offs, so check them."), ["Which exams do I need?", "What if I fail?"])
        if intent == "stream":
            if profile.stage == "school":
                own = f" {name} needs {SUBJECTS[career['needs']][0]}."
                return guidance.stream_advice + ("" if focus.title == guidance.matches[0].title else own), ["Show other careers", "Which exams do I need?"]
            have = f" You chose {STREAMS[profile.stream]}." if profile.stream else ""
            return f"{name} needs {SUBJECTS[career['needs']][0]} in Class 11-12.{have}{blocked}", ["Show other careers", "Which exams do I need?"]
        if intent == "exams":
            if not focus.exams:
                return f"{name} has no national entrance exam. {focus.route}.{blocked}", ["What should I do this week?", "How long does it take?"]
            lines = [f"[{e}]({url})" if url else e for e, url in focus.exams.items()]
            return (f"Exams on the way to {name}. You may not need all of them:\n\n{bullets(lines)}\n\nRules and dates change every year, so check the official site.{blocked}", ["What if I fail?", "What are the fees?"])
        if intent == "salary":
            return (f"Rough starting pay for {name}: {focus.pay.lower()}. {career['note']}\n\nThis is a guess without an official source, and pay differs a lot by city and employer. Ask two people who do the work.",
                    ["What are the fees?", "Show other careers"])
        if intent == "time":
            return f"{name}: {focus.study_time[0].lower() + focus.study_time[1:]}. {focus.route}.{blocked}", ["Which exams do I need?", "What are the fees?"]
        if intent == "today":
            return bullets([f"**{s.when}:** {s.what}" for s in focus.plan[:2]]), ["Show my full plan", "Which exams do I need?"]
        if intent == "roadmap":
            return f"Your plan for {name}:\n\n" + "\n".join(f"{i}. **{s.when}:** {s.what}" for i, s in enumerate(focus.plan, 1)) + blocked, ["Which exams do I need?", "What are the fees?"]
        if intent == "improve":
            weak = sorted(career["strengths"], key=lambda s: profile.strengths[s])[:2]
            return f"These help most for {name}:\n\n" + bullets([f"**{spoken(STRENGTHS[s]).capitalize()}** (you rated it {profile.strengths[s]} of 5): {IMPROVE[s]}" for s in weak]), ["What skills do I need?", "What should I do this week?"]
        if intent == "skills":
            return f"For {name}, learn: {join(focus.skills)}.\n\nStart with one, and use it in a small project you can show.", ["How do I improve?", "What should I do this week?"]
        if intent == "difficulty":
            return (f"What to think about for {name}:\n\n{bullets(focus.watch)}" if focus.watch else f"I see no big obstacle between you and {name}. It still takes steady work: {focus.study_time[0].lower() + focus.study_time[1:]}.",
                    ["What if I fail?", "How do I improve?"])
        if intent == "interview_tips":
            return ("Three things that help in any interview:\n\n1. Read about the college or company and the role.\n2. Prepare two or three real examples: the situation, what you did, and the result.\n"
                    "3. Bring questions of your own.", ["Start mock interview"])
        if intent == "greeting":
            return f"Hello {profile.name}! Your closest match is {name}. Ask me about any of these, or name another career:", MENU
        if intent == "thanks":
            return "You're welcome. Is there anything else you want to know?", MENU
        if intent == "help":
            goals = f" I know your goals: {join([spoken(VALUES[v]) for v in profile.values])}." if profile.values else ""
            return f"I answer common questions about your results and about any of the {len(CAREERS)} careers I know.{goals} Try one of these:", MENU
        return "I don't have an answer to that. I am a simple program that knows a fixed set of questions, in English. Try one of these, or name a career:", MENU


coach_agent = CareerCoachAgent()
