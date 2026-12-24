"""The career coach: a rule-based chat that answers a fixed list of topics.

It looks for key phrases in the message and replies with facts about the student's
top match. It is not a language model and says so when it has no answer.
"""
import re
from typing import Optional

import database
from career_data import CAREER_METADATA
from matcher import get_career_guidance
from schemas import ChatMessage, ChatResponse, GuidanceResponse, UserAssessment

# Checked from top to bottom, so specific topics come before broad ones.
INTENTS = [(name, re.compile(pattern, re.I)) for name, pattern in [
    ("interview_mode", r"\b(mock interview|(start|begin) (an |the |my )?interview|practi[cs]e (interview|questions?)|interview (practi[cs]e|questions?)|test me|quiz me|ask me)\b"),
    ("dislike", r"\b((don'?t|do not|didn'?t|never) (really )?(like|enjoy|want|love)|hate|dislike|not interested|bored of)\b"),
    ("interview_tips", r"\binterviews?\b"),
    ("negotiate", r"\bnegotiat\w*"),
    ("salary", r"\b(salar(y|ies)|pay|paid|money|package|compensation|earn\w*|income|lpa|ctc)\b"),
    ("certificates", r"\b(cert\w*|courses?)\b"),
    ("portfolio", r"\b(portfolio|projects?|github|resume|cv)\b"),
    ("employers", r"\b(hire|hires|hiring|employers?|compan(y|ies)|recruiters?)\b"),
    ("daily_life", r"\b(daily|day to day|typical day|work.?life|balance|stress\w*|challeng\w*|working hours)\b"),
    ("difficulty", r"\b(how (long|hard|difficult|tough)|difficult\w*|months|years|duration)\b"),
    ("growth", r"\b(grow(ing|th|s)?|demand|outlook|scope|future|stable)\b"),
    ("explanation", r"\b(why|reasons?|explain|evidence|how (does|did|do) (this|it|i|you) match)\b"),
    ("alternatives", r"\b(other|another|alternatives?|different|else|second|similar|compare)\b"),
    ("skill_gap", r"\b(gaps?|missing|lack\w*|improve|weak\w*)\b"),
    ("roadmap", r"\b(road ?map|steps?|begin|start|plan|milestones?|how (do|can|to) i? ?become|what next|next)\b"),
    ("skills", r"\b(skills?|tools?|tech(nical)? stack|stack|learn|study|requirements?|need to know)\b"),
    ("roles", r"\b(roles?|positions?|titles?|jobs?)\b"),
    ("top_match", r"\b(match\w*|careers?|paths?|recommend\w*|suggest\w*|predict\w*|results?)\b"),
    ("greeting", r"^\W*(hi+|hello|hey|namaste|good (morning|afternoon|evening))\b"),
    ("thanks", r"\b(thanks?|thank you|great|ok(ay)?|cool)\b"),
    ("help", r"\b(help|what can you do|topics?|coach)\b"),
]]

QUESTION = re.compile(r"Question (\d+) of \d+")
STOP_INTERVIEW = re.compile(r"\b(end|stop|exit|quit|finish)\b", re.I)
DEFAULT_QUESTIONS = [
    "Tell me about a project you worked on and what your part was.",
    "Describe a problem that was hard to solve. How did you solve it?",
    "Why do you want to work in this field?",
]
ESTIMATE = "This is a rough US figure without a checked source, so look up current local numbers before you rely on it."
MENU = ["What's my top match?", "Show my roadmap", "What skills am I missing?", "Start mock interview", "Interview tips", "What is the salary?"]


def detect_intent(message: str) -> str:
    message = message.replace("\u2019", "'")
    return next((name for name, pattern in INTENTS if pattern.search(message)), "unknown")


def join(items) -> str:
    return ", ".join(items)


class CareerCoachAgent:
    def process_message(self, chat: ChatMessage, user_id: int) -> ChatResponse:
        guidance = self._guidance(chat.context, user_id)
        if guidance is None:
            return self._reply(
                "no_profile", "I don't have your results yet. Please complete the career assessment first, then ask me again.", [])

        top = guidance.career_details[0]
        previous = database.get_user_chats(user_id, limit=1, session_id=chat.session_id)
        asked = QUESTION.search(previous[-1]["response"]) if previous else None
        if asked:  # an interview is running, so this message is an answer
            if STOP_INTERVIEW.search(chat.message) and len(chat.message.split()) <= 4:
                return self._reply("interview_mode", "Interview ended. You can start it again at any time.", ["Interview tips", "Show my roadmap"])
            return self._interview(top.career_title, int(asked.group(1)) + 1)

        intent = detect_intent(chat.message)
        if intent == "interview_mode":
            return self._interview(top.career_title, 1)
        text, suggestions = self._answer(intent, guidance)
        return self._reply(intent, text, suggestions)

    @staticmethod
    def _reply(intent, text, suggestions) -> ChatResponse:
        return ChatResponse(response=text, intent=intent, suggestions=suggestions)

    @staticmethod
    def _guidance(profile: Optional[UserAssessment], user_id: int) -> Optional[GuidanceResponse]:
        """Results for the profile on screen, or else for the student's last saved assessment."""
        if profile is None:
            saved = database.get_latest_recommendation(user_id)
            if not saved:
                return None
            profile = UserAssessment(**{k: saved[k] for k in UserAssessment.model_fields})
        guidance = get_career_guidance(profile)
        return guidance if guidance.is_valid else None

    def _interview(self, career: str, number: int) -> ChatResponse:
        questions = CAREER_METADATA[career].get("interview_questions", DEFAULT_QUESTIONS)
        if number > len(questions):
            return self._reply(
                "interview_mode",
                "That was the last question. I can't grade answers, so go through them with a teacher, a friend or someone in the field.",
                ["Interview tips", "What skills am I missing?"])
        intro = (
            f"### Mock interview: {career}\nWrite your answer and I will ask the next question. I can't grade answers.\n\n"
            if number == 1 else ""
        )
        return self._reply(
            "interview_mode", f"{intro}Question {number} of {len(questions)}:\n\n**{questions[number - 1]}**",
            ["Skip to next", "End interview"])

    @staticmethod
    def _answer(intent: str, guidance: GuidanceResponse):
        top, others = guidance.career_details[0], guidance.career_details[1:]
        name = f"**{top.career_title}**"

        if intent == "top_match":
            return (f"Your closest match is {name} ({top.match_level.lower()} match). {top.why_it_matches}",
                    ["Why this career?", "Show other careers", "Show my roadmap"])
        if intent == "explanation":
            lines = "\n".join(f"- You wrote **{r.answer}** ({r.source.lower()}), which matches *{r.matches}*" for r in top.reasons)
            return (f"{name} came first because of what you typed:\n\n{lines}\n\n"
                    "The match compares your words with each career's description. It does not measure your ability.",
                    ["Show other careers", "What skills am I missing?"])
        if intent == "alternatives":
            if not others:
                return (f"{name} was the only career that matched your answers. Adding more interests or skills to the assessment will bring up others.",
                        ["Why this career?", "Show my roadmap"])
            lines = "\n".join(f"- **{c.career_title}** ({c.match_level.lower()} match): {c.why_it_matches}" for c in others[:4])
            return f"Your other matches are:\n\n{lines}", ["Why this career?", "What skills am I missing?"]
        if intent == "dislike":
            rest = f" Your other matches right now are {join(c.career_title for c in others[:3])}." if others else ""
            return (f"I can't remove something from your results in chat. Take the assessment again and leave out what you don't enjoy, and the matches will change.{rest}",
                    ["Show other careers", "Why this career?"])
        if intent == "skill_gap":
            if not guidance.skill_gap:
                return (f"You already listed every skill I recommend for {name}. Next, show them in a project.", ["Portfolio advice", "Start mock interview"])
            return (f"For {name}, you did not mention: **{join(guidance.skill_gap)}**. If you know some of them already, add them to your assessment.",
                    ["Show my roadmap", "What tools are used?"])
        if intent == "skills":
            return (f"For {name}, these matter most:\n\n- **Skills:** {join(top.recommended_skills)}\n- **Tools:** {join(top.tech_stack)}",
                    ["What skills am I missing?", "Show my roadmap"])
        if intent == "roadmap":
            steps = "\n".join(f"{i}. {step}" for i, step in enumerate(top.learning_roadmap, 1))
            return f"Steps towards {name}:\n\n{steps}", ["What skills am I missing?", "How hard is it?"]
        if intent == "roles":
            return f"With {name} you could apply for: {join(top.potential_jobs)}.", ["Who will hire me?", "What is the salary?"]
        if intent == "employers":
            return (f"Examples of employers for {name}: {join(top.top_employers)}. These are examples, not current openings.",
                    ["What jobs can I get?", "Interview tips"])
        if intent == "salary":
            return f"{name}: {top.salary_range} per year. {ESTIMATE}", ["How do I negotiate?", "Is this a growing field?"]
        if intent == "growth":
            return f"Outlook for {name}: {top.growth_outlook}. {ESTIMATE}", ["Who will hire me?", "What is the salary?"]
        if intent == "difficulty":
            return (f"Difficulty of entering {name}: {top.entry_difficulty}. I don't have a reliable time estimate, because it depends on where you start.",
                    ["Show my roadmap", "What skills am I missing?"])
        if intent == "daily_life":
            return (f"Work-life balance for {name}: {top.work_life_balance}.\n\n**Main challenges:** {top.core_challenges}",
                    ["What jobs can I get?", "How hard is it?"])
        if intent == "interview_tips":
            return ("Three things that help in any interview:\n\n1. Read about the company and the role.\n"
                    "2. Prepare two or three real examples: the situation, what you did, and the result.\n"
                    "3. Bring questions of your own.", ["Start mock interview", "Portfolio advice"])
        if intent == "negotiate":
            return ("Look up what the role pays in your city, give a range instead of one number, and support it with your skills and results. "
                    "Ask about benefits too, not only the salary.", ["What is the salary?", "Interview tips"])
        if intent == "portfolio":
            return ("Show three to five projects you can explain well. For each one, say what the problem was, what you did and what came out of it. "
                    f"For {name}, try to use some of these: {join(top.tech_stack)}.", ["What skills am I missing?", "Interview tips"])
        if intent == "certificates":
            return (f"I don't have a checked list of courses. Look for ones that teach the skills for {name}: {join(guidance.skill_gap or top.recommended_skills)}. "
                    "A certificate helps most when you also have a project that uses the skill.", ["What skills am I missing?", "Portfolio advice"])
        if intent == "greeting":
            return f"Hello! Your closest match is {name}. Ask me about any of these:", MENU
        if intent == "thanks":
            return "You're welcome. Is there anything else you want to know?", MENU
        if intent == "help":
            return "I answer a fixed set of questions about your career results. Pick one of these:", MENU
        return ("I don't have an answer to that. I can only answer a fixed set of questions about your results, in English. Try one of these:", MENU)


coach_agent = CareerCoachAgent()
