"""Sample students written by hand. Each has answers and the careers a counsellor could reasonably suggest first."""
from assessment import QUIZ, STRENGTHS
from schemas import Profile


def student(stage, interests, strengths, values="", want="", stream=None, field=None, marks=70, study="10", budget="unsure", likes=""):
    """interests: a rating per letter, e.g. "R2 I5". Strengths likewise. Everything not named is 2 or 3."""
    by_type = {p[0]: int(p[1]) for p in interests.split()}
    rated = {**dict.fromkeys(STRENGTHS, 3), **{p[:-1]: int(p[-1]) for p in strengths.split()}}
    return Profile(name="Test", stage=stage, stream=stream, field=field, marks=marks, study=study, budget=budget, likes=likes,
                   quiz={i: by_type.get(t, 2) for i, t, _ in QUIZ}, strengths=rated, values=values.split()), want.split("|")


TUNING = {
    "class 10, loves computers and maths": student("school", "I5 R4 C3", "maths5 tech5 people2", "income freedom", "Software Developer|AI Engineer|Data Scientist|Cybersecurity Analyst|Robotics Engineer|Aerospace Engineer"),
    "class 10, wants to be a doctor": student("school", "I5 S5 R3", "science5 people5", "helping security", "Doctor (MBBS)|Nurse|Physiotherapist|Dentist|Pharmacist", likes="biology, helping sick people"),
    "class 12 commerce, careful with money": student("senior", "C5 E4 I3", "maths5 organise5", "income security", "Chartered Accountant (CA)|Banker|Company Secretary (CS)|Actuary|Financial Analyst", stream="COMM"),
    "class 12 arts, debates and politics": student("senior", "E5 A4 S3 I3", "language5 people4", "helping leading", "Lawyer|Civil Servant (IAS / IPS)|Journalist|Marketing Manager", stream="ARTS", likes="debate, politics"),
    "class 10, draws all day": student("school", "A5 R3", "design5 maths2", "creative freedom", "Graphic Designer|Animator / VFX Artist|Fashion Designer|Interior Designer|Product Designer|Photographer", likes="drawing, anime"),
    "class 12 biology, budget is small": student("senior", "S5 I4 C3", "people5 science4 organise4", "helping security", "Nurse|Medical Lab Technologist|Emergency Medical Technician|Pharmacist|Physiotherapist", stream="PCB", budget="low", marks=62),
    "class 10, fixes bikes, low marks": student("school", "R5 C3", "hands5 maths2 language2", "security freedom", "Automobile Technician|Electrician|Mechanical Engineer", marks=48, study="3", budget="low", likes="bikes"),
    "graduate in arts, likes teaching": student("college", "S5 A4 C3", "people5 language5", "helping balance", "School Teacher|Primary School Teacher|Special Educator|School Counsellor|Psychologist", field="arts"),
    "commerce graduate, wants a secure job": student("college", "C5 E3 S3", "organise5 maths4", "security balance", "Banker|Government Officer (SSC)|Company Secretary (CS)|Actuary|Chartered Accountant (CA)", field="commerce", study="3"),
    "class 12 PCM, space fan": student("senior", "I5 R4", "maths5 science5", "creative", "Aerospace Engineer|Astronomer|Robotics Engineer|Research Scientist", stream="PCM", marks=88, likes="space, rockets"),
    "class 10, footballer": student("school", "R5 S4 E4", "hands5 people4", "outdoors leading", "Sports Coach|Defence Officer|Police Officer|Fitness Trainer|Professional Athlete", likes="football", marks=58),
    "passed 12 arts, wants own business": student("passed12", "E5 C4 R3", "people5 organise4", "freedom income", "Entrepreneur|Sales Manager|Supply Chain Manager|Event Manager", stream="ARTS", study="3", budget="low"),
    "class 12 commerce, loves cooking": student("senior", "R5 A5 E3", "hands5 organise4", "creative freedom", "Chef", stream="COM", likes="cooking, baking"),
    "class 9, animals and nature": student("school", "R5 I5 S3", "science4 hands4", "outdoors helping", "Veterinarian|Agriculture Specialist|Forest Officer|Environmental Scientist", likes="animals, nature"),
    "engineer who prefers design": student("college", "A5 I4 S3", "design5 tech5", "creative balance", "UI/UX Designer|Game Developer|Product Designer|Animator / VFX Artist|Architect", field="tech"),
    "class 12 arts, writes stories": student("senior", "A5 I4 C2", "language5", "creative freedom", "Content Writer|Journalist|Translator", stream="ARTS", likes="writing, books"),
}

# Written after the rules and careers were final, and run once to measure them.
HOLDOUT = {
    "class 10, science topper, no idea what to do": student("school", "I5 S3 C3", "science5 maths5", "", "Research Scientist|AI Engineer|Biotechnologist|Data Scientist|Doctor (MBBS)|Chemical Engineer|Aerospace Engineer|Astronomer", marks=94),
    "class 11 commerce, stock market": student("senior", "C4 E4 I4", "maths5 tech4", "income", "Financial Analyst|Actuary|Chartered Accountant (CA)|Economist|Data Scientist", stream="COMM", likes="stock market, business news"),
    "class 12 biology, sports and helping": student("senior", "S5 R4 I4", "people5 hands4 science4", "helping", "Physiotherapist|Nurse|Emergency Medical Technician|Doctor (MBBS)", stream="PCB", likes="sports, fitness"),
    "class 9, singing and dancing": student("school", "A5 S3 E3", "hands4 people4", "creative freedom", "Musician|Actor / Theatre Artist", likes="singing, dance"),
    "class 12 arts, NCC cadet": student("senior", "R4 E5 S4", "hands5 people4 organise4", "leading outdoors security", "Defence Officer|Police Officer", stream="ARTS", likes="ncc, running", marks=65),
    "passed 12 PCM, wants to fly, money no problem": student("passed12", "R5 I4 E3", "science4 maths4 hands4", "income outdoors", "Commercial Pilot|Merchant Navy Officer|Aerospace Engineer|Mechanical Engineer", stream="PCM", budget="high", likes="flying, aeroplanes"),
    "class 10, builds circuits": student("school", "R5 I5 A2", "tech5 maths4 hands4", "creative", "Robotics Engineer|Electrical and Electronics Engineer|Mechanical Engineer|Aerospace Engineer|AI Engineer", likes="arduino, electronics"),
    "BA graduate, UPSC dream": student("college", "E5 S4 I4", "language5 organise5", "helping leading security", "Civil Servant (IAS / IPS)|Lawyer", field="arts", likes="current affairs, history"),
    "B.Sc biology graduate, likes lab work": student("college", "I5 R4 C4", "science5 organise4", "security", "Medical Lab Technologist|Forensic Scientist|Biotechnologist|Food Technologist|Research Scientist", field="bio", study="3"),
    "class 12 arts, clothes and style": student("senior", "A5 E4 R3", "design5 hands4", "creative", "Fashion Designer|Interior Designer|Beauty and Hair Professional|Graphic Designer|Photographer", stream="ARTS", likes="fashion, sewing"),
    "class 12 arts with maths, prices and politics": student("senior", "I5 C4 E3", "maths5 language4", "helping freedom", "Economist|Data Scientist|Actuary|Financial Analyst", stream="ARTSM", likes="economics, politics"),
    "class 10, quiet, loves books": student("school", "C5 S3 I3", "organise5 language4", "balance security", "Librarian|Government Officer (SSC)|Company Secretary (CS)|Translator", likes="reading, books"),
    "commerce graduate, talks to everyone": student("college", "E5 S4 C3", "people5 language5", "income freedom", "Sales Manager|HR Manager|Marketing Manager|Entrepreneur|Event Manager|Travel Consultant", field="commerce", study="3"),
    "class 12 PCM, buildings and sketching": student("senior", "A5 I4 R4", "design5 maths4", "creative", "Architect|Product Designer|Game Developer|UI/UX Designer", stream="PCM", likes="buildings, sketching", marks=72),
}
