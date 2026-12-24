"""The questions of the assessment. The website loads them from here, so both always agree."""

STAGES = {
    "school": "Class 8 to 10",
    "senior": "Class 11 or 12",
    "passed12": "Finished Class 12, not in college yet",
    "college": "In college or finished college",
}
STREAMS = {
    "PCM": "Science with Maths (PCM)", "PCB": "Science with Biology (PCB)", "PCMB": "Science with Maths and Biology (PCMB)",
    "COMM": "Commerce with Maths", "COM": "Commerce without Maths", "ARTSM": "Arts / Humanities with Maths", "ARTS": "Arts / Humanities without Maths",
}
FIELDS = {
    "tech": "Engineering or computers", "math": "Maths, physics or statistics", "bio": "Biology, chemistry or agriculture",
    "health": "Medical or health", "commerce": "Commerce or management", "arts": "Arts, languages or social science",
    "design": "Design, film or fine arts", "law": "Law", "other": "Something else",
}
STRENGTHS = {
    "maths": "Maths and numbers", "science": "Science subjects", "language": "Writing and speaking", "design": "Drawing and design",
    "tech": "Computers and gadgets", "people": "Understanding and helping people", "organise": "Planning and being organised",
    "hands": "Working with my hands and body",
}
IMPROVE = {
    "maths": "Do 20 minutes of maths every day, starting with the chapter you find hardest.",
    "science": "Revise one science chapter a week and explain it aloud in your own words.",
    "language": "Read one article a day and write five lines about it. Speak in class once a day.",
    "design": "Draw or design something small every day for a month and keep every version.",
    "tech": "Spend three hours a week on a free beginner course in coding or office software.",
    "people": "Join a club or volunteer, so that you work with new people every week.",
    "organise": "Write a weekly plan every Sunday and check on Saturday what you finished.",
    "hands": "Do something practical twice a week: sport, repair, cooking or a craft.",
}
VALUES = {
    "income": "Earning well", "security": "A secure job", "helping": "Helping people or society", "creative": "Making new things",
    "freedom": "Deciding for myself", "balance": "Time for family and hobbies", "leading": "Leading others", "outdoors": "Moving around, not sitting at a desk",
}
MAX_VALUES = 3
STUDY = {"3": "Up to 3 years", "5": "Up to 5 years", "10": "As long as it takes"}
BUDGET = {"low": "Up to ₹2 lakh", "medium": "Up to ₹10 lakh", "high": "More than ₹10 lakh", "unsure": "Not sure"}

TYPES = {
    "R": ("Doer", "practical work with tools, machines, plants or animals"),
    "I": ("Thinker", "finding out how things work"),
    "A": ("Creator", "making things and expressing ideas"),
    "S": ("Helper", "teaching, caring for and helping people"),
    "E": ("Leader", "leading, selling and starting things"),
    "C": ("Organiser", "order, numbers and careful work"),
}
# Four activities for each type, mixed so that neighbours differ. Answers go from 1 (hate it) to 5 (love it).
QUIZ = [
    ("R1", "R", "Repair a cycle, a fan or something else that is broken"),
    ("I1", "I", "Do an experiment to find out why something happens"),
    ("A1", "A", "Draw, paint or design something"),
    ("S1", "S", "Teach a younger child something new"),
    ("E1", "E", "Lead a team or organise an event"),
    ("C1", "C", "Keep a record of money spent and saved"),
    ("I2", "I", "Solve a hard maths or logic puzzle"),
    ("S2", "S", "Listen to a friend's problem and help them"),
    ("R2", "R", "Build a model, a circuit or a piece of furniture"),
    ("E2", "E", "Sell something or start a small business"),
    ("A2", "A", "Write a story, a poem or a script"),
    ("C2", "C", "Arrange files, notes or a timetable neatly"),
    ("S3", "S", "Look after someone who is ill or old"),
    ("I3", "I", "Read or watch something about space, nature or the human body"),
    ("C3", "C", "Check a document carefully for mistakes"),
    ("A3", "A", "Sing, dance, act or play an instrument"),
    ("R3", "R", "Grow plants or take care of animals"),
    ("E3", "E", "Speak in a debate and convince people"),
    ("I4", "I", "Look through facts or numbers to find a pattern"),
    ("A4", "A", "Make a video, a photo series or a poster"),
    ("C4", "C", "Put information into a table or spreadsheet"),
    ("R4", "R", "Work outdoors or with machines instead of at a desk"),
    ("S4", "S", "Volunteer at a hospital, school or NGO"),
    ("E4", "E", "Plan how to make a shop or brand more popular"),
]


def questions() -> dict:
    return {
        "stages": STAGES, "streams": STREAMS, "fields": FIELDS, "strengths": STRENGTHS, "values": VALUES, "max_values": MAX_VALUES,
        "study": STUDY, "budget": BUDGET, "quiz": [{"id": i, "text": text} for i, _, text in QUIZ],
    }
