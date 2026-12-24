"""Careers with the Indian route into each one, written by hand.

code       Holland interest letters, strongest first (Realistic, Investigative, Artistic, Social, Enterprising, Conventional)
strengths  the abilities the work leans on most (keys of assessment.STRENGTHS)
values     what the work usually offers (keys of assessment.VALUES)
needs      Class 11-12 subjects that are required: a key of SUBJECTS
stream     what to pick in Class 11, if there is a choice
years      usual years of study or training after Class 12 before the first job
cost       "low" up to about 2 lakh rupees in total, "medium" 2 to 10 lakh, "high" above that, on a common affordable route
pay        key of PAY; a rough guess without an official source
grad       (degree fields, route, extra years) for students who are already in or past college; None means a new first degree
"""

SUBJECTS = {
    "ANY": ("any subjects", {"PCM", "PCB", "PCMB", "COMM", "COM", "ARTSM", "ARTS"}),
    "MATHS": ("Maths", {"PCM", "PCMB", "COMM", "ARTSM"}),
    "SCI": ("Physics and Chemistry, with Maths or Biology", {"PCM", "PCB", "PCMB"}),
    "PCM": ("Physics and Maths (usually with Chemistry)", {"PCM", "PCMB"}),
    "PCB": ("Physics, Chemistry and Biology", {"PCB", "PCMB"}),
}
STREAM_ADVICE = {
    "PCM": "Science with Maths (PCM)", "PCB": "Science with Biology (PCB)", "SCI": "Science (PCM or PCB)",
    "COMM": "Commerce with Maths", "COM": "Commerce", "ARTS": "Arts / Humanities", "ANY": "any stream you do well in",
}
PAY = {"A": "Under ₹3 lakh a year", "B": "₹3 to 6 lakh a year", "C": "₹6 to 10 lakh a year", "D": "Over ₹10 lakh a year"}
COST = {"low": "Up to about ₹2 lakh", "medium": "About ₹2 to 10 lakh", "high": "Over ₹10 lakh"}

# Official sites. Exam rules change every year, so the app always links to them.
EXAMS = {
    "JEE Main": "https://jeemain.nta.nic.in", "JEE Advanced": "https://jeeadv.ac.in", "NEET UG": "https://neet.nta.nic.in",
    "CUET UG": "https://cuet.nta.nic.in", "CLAT": "https://consortiumofnlus.ac.in", "NATA": "https://www.nata.in",
    "NIFT entrance": "https://www.nift.ac.in", "NID DAT": "https://admissions.nid.edu", "UCEED": "https://www.uceed.iitb.ac.in",
    "NDA": "https://upsc.gov.in", "CDS": "https://upsc.gov.in", "AFCAT": "https://afcat.edcil.co.in",
    "UPSC Civil Services": "https://upsc.gov.in", "UPSC Forest Service": "https://upsc.gov.in", "SSC CGL": "https://ssc.gov.in",
    "IBPS PO": "https://www.ibps.in", "CA Foundation": "https://www.icai.org", "CSEET": "https://www.icsi.edu",
    "ACET": "https://www.actuariesindia.org", "NCHM JEE": "https://exams.nta.nic.in/nchm-jee/", "IISER IAT": "https://iiseradmission.in",
    "CAT": "https://iimcat.ac.in", "CTET": "https://ctet.nic.in", "UGC NET": "https://ugcnet.nta.nic.in",
    "IMU CET": "https://www.imu.edu.in", "DGCA licence exams": "https://www.dgca.gov.in", "FTII entrance": "https://ftii.ac.in",
    "NSD entrance": "https://nsd.gov.in", "AAI ATC exam": "https://www.aai.aero", "your state's nursing entrance": None,
    "your state's police exam": None, "your state's agriculture entrance": None, "your state's paramedical admission": None, "ITI admission": "https://dgt.gov.in",
}
# Lowest Class 12 marks for the general category; reserved categories usually need less.
# Checked in December 2026 against published admission rules.
EXAM_MINIMUM = {
    "NEET UG": (50, "in Physics, Chemistry and Biology"), "CLAT": (45, "in Class 12"), "NATA": (45, "in Class 12"),
}

# Another way in that accepts every stream: (route, years, warning)
# Nursing: indiannursingcouncil.org/eligibility-criteria, read in December 2026.
ANY_STREAM_ROUTE = {
    "Nurse": ("GNM nursing diploma (3 years), then a post-basic B.Sc if you want a degree", 3,
              "B.Sc Nursing needs Physics, Chemistry and Biology. The GNM diploma takes any stream with English and 40% in Class 12, but prefers science, and some states add rules."),
}

CAREERS = {}


def add(title, group, about, code, strengths, values, needs, stream, years, cost, pay, exams, route, grad,
        try_now, skills, words, backup, hard=False, note=""):
    CAREERS[title] = dict(
        title=title, group=group, about=about, code=code, strengths=strengths.split(), values=values.split(), needs=needs,
        stream=stream, years=years, cost=cost, pay=pay, exams=exams, route=route, grad=grad, try_now=try_now,
        skills=skills, words=words, backup=backup, hard=hard, note=note)


ANY = "ANY"

# ---------------------------------------------------------------- Technology
add("Software Developer", "Technology", "Builds apps, websites and the systems behind them.", "IRC", "tech maths", "income freedom balance",
    "ANY", "PCM", 3, "medium", "B", ["JEE Main", "CUET UG"], "B.Tech in computer science (needs PCM), or BCA / B.Sc IT, which many colleges open to every stream",
    (ANY, "Learn one language well, build three projects, then apply for junior jobs or do an MCA", 1),
    "Make a small calculator or quiz game with free Python lessons", ["Python or Java", "Data structures", "Git", "Problem solving"],
    ["coding", "programming", "computer", "apps", "website", "software", "javascript", "python", "java"], "Cloud and Network Engineer")
add("AI Engineer", "Technology", "Builds programs that learn from data, such as chatbots and image recognition.", "IRC", "maths tech", "income creative freedom",
    "PCM", "PCM", 4, "medium", "C", ["JEE Main", "JEE Advanced"], "B.Tech in computer science or AI, then projects or an M.Tech",
    ("tech math", "Study statistics and machine learning, build two real projects, or do an M.Tech / M.Sc in AI", 2),
    "Train a small image recogniser with Google's free Teachable Machine", ["Python", "Statistics", "Linear algebra", "Machine learning"],
    ["artificial intelligence", "machine learning", "ai", "robots", "coding", "deep learning", "python"], "Software Developer", hard=True)
add("Data Scientist", "Technology", "Finds patterns in data that help people decide what to do.", "ICR", "maths tech", "income balance freedom",
    "MATHS", "PCM", 4, "medium", "C", ["CUET UG", "JEE Main"], "B.Sc / B.Stat in statistics or data science, or a B.Tech",
    ("tech math commerce", "Learn SQL, Python and statistics, build a portfolio, or do an M.Sc in data science", 2),
    "Collect a month of your own data, such as study hours, and chart it in a spreadsheet", ["Statistics", "Python", "SQL", "Explaining charts"],
    ["data", "statistics", "analysis", "excel", "sql", "python", "numbers"], "Financial Analyst")
add("Cybersecurity Analyst", "Technology", "Protects computers and networks from attacks.", "ICR", "tech maths", "income security",
    "ANY", "PCM", 3, "medium", "B", ["JEE Main", "CUET UG"], "B.Tech or BCA / B.Sc IT, plus security certificates",
    (ANY, "Learn networking and Linux, earn an entry security certificate, then apply for security support jobs", 1),
    "Play a beginner capture-the-flag puzzle on picoCTF", ["Networking", "Linux", "Security basics", "Attention to detail"],
    ["hacking", "security", "computer", "networking", "linux"], "Cloud and Network Engineer")
add("Cloud and Network Engineer", "Technology", "Sets up and looks after servers, networks and online services.", "RIC", "tech organise", "income security",
    "ANY", "PCM", 3, "medium", "B", ["JEE Main", "CUET UG"], "B.Tech, BCA / B.Sc IT, or a polytechnic diploma after Class 10",
    (ANY, "Learn Linux and networking and earn an entry cloud certificate", 1),
    "Set up a home network or an old computer with Linux", ["Networking", "Linux", "Cloud basics", "Troubleshooting"],
    ["computer", "networking", "hardware", "servers", "linux", "cloud"], "Electrician")
add("UI/UX Designer", "Technology", "Designs apps and websites that are easy and pleasant to use.", "AIS", "design tech people", "creative income balance",
    "ANY", "ANY", 3, "medium", "B", ["UCEED", "NID DAT", "CUET UG"], "B.Des, or any degree with a strong portfolio",
    (ANY, "Learn Figma, redesign three real apps as case studies, and apply with that portfolio", 1),
    "Pick an app that annoys you and draw a better version of one screen", ["Figma", "User research", "Visual design", "Clear writing"],
    ["design", "figma", "apps", "website", "drawing", "photoshop"], "Graphic Designer")
add("Game Developer", "Technology", "Makes video games: the code, the rules and the worlds.", "IAR", "tech design maths", "creative freedom",
    "ANY", "PCM", 3, "medium", "B", ["JEE Main", "CUET UG"], "B.Tech, or a B.Sc / B.Des in game development",
    (ANY, "Learn Unity or Godot and publish two small games", 1),
    "Make a tiny game in Scratch or Godot", ["Unity or Godot", "C# or C++", "Game design", "Teamwork"],
    ["games", "gaming", "video games", "unity", "coding", "animation", "c++"], "Software Developer")

# --------------------------------------------------------------- Engineering
add("Mechanical Engineer", "Engineering", "Designs and improves machines, vehicles and factories.", "RIC", "maths science hands", "security income",
    "PCM", "PCM", 4, "medium", "B", ["JEE Main", "JEE Advanced"], "B.Tech in mechanical engineering, or a polytechnic diploma after Class 10 followed by a B.Tech",
    ("tech", "Add CAD skills, then apply for company, PSU (through GATE) or M.Tech openings", 1),
    "Take apart an old fan or cycle and draw how it works", ["CAD software", "Physics", "Problem solving", "Workshop skills"],
    ["machines", "cars", "engines", "physics", "maths", "repair", "automobile", "science"], "Automobile Technician")
add("Civil Engineer", "Engineering", "Plans and builds roads, bridges, buildings and water systems.", "RIE", "maths science organise", "security outdoors leading",
    "PCM", "PCM", 4, "medium", "B", ["JEE Main", "JEE Advanced"], "B.Tech in civil engineering, or a polytechnic diploma after Class 10 followed by a B.Tech",
    ("tech", "Get site experience, then try state engineering service, GATE or private firms", 1),
    "Build a bridge from paper or ice-cream sticks and test how much it holds", ["AutoCAD", "Structures", "Site planning", "Teamwork"],
    ["buildings", "construction", "bridges", "roads", "physics", "maths"], "Interior Designer")
add("Electrical and Electronics Engineer", "Engineering", "Works on power systems, circuits, chips and devices.", "RIC", "maths science tech", "security income",
    "PCM", "PCM", 4, "medium", "B", ["JEE Main", "JEE Advanced"], "B.Tech in electrical or electronics engineering, or a polytechnic diploma after Class 10 followed by a B.Tech",
    ("tech", "Pick power, chips or embedded systems, build one project in it, and try GATE or company jobs", 1),
    "Build a simple circuit with a battery, a switch and LEDs", ["Circuits", "Physics", "Programming basics", "Testing"],
    ["electronics", "circuits", "electricity", "arduino", "physics", "maths", "gadgets"], "Electrician")
add("Aerospace Engineer", "Engineering", "Designs aircraft, rockets, drones and satellites.", "IRC", "maths science", "creative income",
    "PCM", "PCM", 4, "medium", "C", ["JEE Main", "JEE Advanced"], "B.Tech in aerospace engineering, for example at an IIT or IIST",
    ("tech", "Do an M.Tech in aerospace through GATE", 2),
    "Build and test paper gliders, changing one thing at a time", ["Physics", "Maths", "CAD software", "Programming"],
    ["space", "rockets", "aeroplanes", "drones", "isro", "physics", "maths"], "Mechanical Engineer", hard=True)
add("Chemical Engineer", "Engineering", "Turns raw materials into fuel, medicines, food and plastics safely and at scale.", "IRC", "science maths", "security income",
    "PCM", "PCM", 4, "medium", "B", ["JEE Main", "JEE Advanced"], "B.Tech in chemical engineering",
    ("tech", "Try GATE for public-sector companies or an M.Tech", 1),
    "Make a natural indicator from red cabbage and test things at home", ["Chemistry", "Maths", "Process safety", "Problem solving"],
    ["chemistry", "maths", "factory", "science"], "Food Technologist")
add("Robotics Engineer", "Engineering", "Builds machines that sense, move and do work by themselves.", "RIA", "tech maths hands", "creative income",
    "PCM", "PCM", 4, "medium", "B", ["JEE Main", "JEE Advanced"], "B.Tech in robotics, mechatronics or electronics",
    ("tech", "Build a robot project and do an M.Tech in robotics", 2),
    "Build a line-following robot, or simulate one free in Tinkercad", ["Programming", "Electronics", "Mechanics", "Teamwork"],
    ["robots", "robotics", "arduino", "electronics", "machines", "coding", "drones"], "Electrical and Electronics Engineer")

# -------------------------------------------------------------------- Health
add("Doctor (MBBS)", "Health", "Finds out what is wrong with patients and treats them.", "ISR", "science people", "helping income security",
    "PCB", "PCB", 6, "medium", "C", ["NEET UG"], "MBBS through NEET (5.5 years with internship), then often a specialisation",
    None, "Ask a local doctor what a normal day looks like, and take a first-aid course", ["Biology", "Staying calm", "Listening", "Long study hours"],
    ["biology", "medicine", "hospital", "doctor", "human body", "neet", "health"], "Nurse", hard=True,
    note="Government seats are cheap but very hard to get. Private MBBS can cost far more than ₹10 lakh.")
add("Dentist", "Health", "Treats teeth and gums, often in an own clinic.", "IRS", "science hands people", "helping freedom income",
    "PCB", "PCB", 5, "medium", "B", ["NEET UG"], "BDS through NEET (5 years with internship)",
    None, "Try fine handwork such as clay carving, and visit a dental clinic", ["Biology", "Steady hands", "Patience", "Talking with patients"],
    ["biology", "teeth", "medicine", "health", "neet"], "Medical Lab Technologist", hard=True, note="Private colleges can cost over ₹10 lakh.")
add("Nurse", "Health", "Cares for patients every day and works closely with doctors.", "SIC", "people science organise", "helping security",
    "PCB", "PCB", 4, "medium", "B", ["your state's nursing entrance"], "B.Sc Nursing (4 years), or the GNM diploma (3 years)",
    None, "Help care for someone who is ill at home, or volunteer at a health camp", ["Patient care", "Biology", "Communication", "Staying calm"],
    ["hospital", "care", "biology", "medicine", "health", "helping", "patients"], "Emergency Medical Technician")
add("Pharmacist", "Health", "Prepares medicines and explains how to use them safely.", "ICS", "science organise", "security helping balance",
    "SCI", "SCI", 4, "medium", "B", ["CUET UG"], "D.Pharm (2 years) or B.Pharm (4 years), often through a state entrance exam",
    None, "Read three medicine labels and find out what each ingredient does", ["Chemistry", "Accuracy", "Customer care", "Record keeping"],
    ["medicine", "chemistry", "biology", "health", "pharmacy"], "Medical Lab Technologist")
add("Physiotherapist", "Health", "Helps people move again after injury or illness.", "SIR", "people science hands", "helping freedom balance",
    "PCB", "PCB", 5, "medium", "B", ["NEET UG"], "BPT (4 to 5 years with internship). NEET is set to be required for admissions from 2027-28",
    None, "Learn how the main muscles work and visit a physiotherapy clinic", ["Anatomy", "Patience", "Exercise planning", "Communication"],
    ["sports", "fitness", "biology", "health", "injury", "helping", "yoga"], "Fitness Trainer")
add("Veterinarian", "Health", "Treats animals on farms, in clinics and in zoos.", "IRS", "science hands", "helping outdoors security",
    "PCB", "PCB", 6, "medium", "B", ["NEET UG"], "B.V.Sc (5.5 years with internship), through NEET or a state veterinary entrance",
    None, "Volunteer at an animal shelter", ["Biology", "Animal handling", "Observation", "Patience"],
    ["animals", "dogs", "pets", "biology", "farm", "wildlife"], "Agriculture Specialist", hard=True)
add("Medical Lab Technologist", "Health", "Tests blood and other samples so doctors can treat patients correctly.", "IRC", "science organise hands", "security helping balance",
    "SCI", "PCB", 3, "low", "A", ["your state's paramedical admission"], "DMLT (2 years) or B.Sc MLT (3 to 4 years)",
    ("bio health", "Do a post-graduate diploma in lab technology", 1),
    "Use a school microscope to look at pond water or onion cells", ["Lab work", "Accuracy", "Biology", "Record keeping"],
    ["biology", "lab", "science", "chemistry", "health"], "Pharmacist")
add("Emergency Medical Technician", "Health", "Gives first care in an ambulance and gets patients to hospital.", "SRI", "people hands science", "helping outdoors security",
    "ANY", "PCB", 2, "low", "A", ["your state's paramedical admission"], "A diploma or certificate in emergency medical care (6 months to 2 years)",
    (ANY, "Do a short emergency medical technician certificate", 1),
    "Take a Red Cross or St John first-aid course", ["First aid", "Staying calm", "Physical fitness", "Teamwork"],
    ["first aid", "ambulance", "hospital", "helping", "health"], "Nurse")
add("Dietitian", "Health", "Plans what people should eat for their health or sport.", "SIE", "science people", "helping balance freedom",
    "SCI", "PCB", 5, "medium", "B", ["CUET UG"], "B.Sc in nutrition and dietetics, then an M.Sc or PG diploma. Some home-science colleges accept other streams",
    ("bio health", "Do an M.Sc or PG diploma in dietetics", 2),
    "Track a week of your meals and plan a healthier one on the same budget", ["Nutrition", "Biology", "Listening", "Meal planning"],
    ["food", "nutrition", "health", "cooking", "fitness", "biology"], "Food Technologist")
add("Psychologist", "Health", "Helps people with thoughts, feelings and behaviour.", "SIA", "people language science", "helping freedom balance",
    "ANY", "ARTS", 5, "medium", "B", ["CUET UG"], "BA / B.Sc in psychology, then a master's. Clinical work needs further licensed training",
    (ANY, "Do an MA / M.Sc in psychology; some universities accept any degree through an entrance exam", 2),
    "Keep a notebook on why people act the way they do, and read one beginner's psychology book", ["Listening", "Research methods", "Empathy", "Report writing"],
    ["psychology", "mind", "mental health", "people", "helping", "behaviour", "listening"], "School Counsellor")

# ------------------------------------------------------------------- Science
add("Research Scientist", "Science", "Asks new questions in physics, chemistry or biology and tests the answers.", "IRA", "science maths", "creative freedom",
    "SCI", "SCI", 9, "low", "B", ["IISER IAT", "CUET UG", "JEE Advanced"], "B.Sc or BS-MS at an IISER or university, then a PhD, which normally pays a stipend",
    ("math bio tech", "Do an M.Sc, then a PhD through the CSIR-UGC NET or GATE", 5),
    "Pick a question, run a small experiment at home and write up what you found", ["Experiment design", "Maths", "Reading papers", "Patience"],
    ["science", "physics", "chemistry", "biology", "experiments", "research", "lab"], "College Professor", hard=True)
add("Biotechnologist", "Science", "Uses living cells to make medicines, better crops and tests.", "IRC", "science organise", "creative helping",
    "SCI", "PCB", 5, "medium", "B", ["CUET UG", "JEE Main"], "B.Sc or B.Tech in biotechnology, usually followed by a master's",
    ("bio", "Do an M.Sc in biotechnology", 2),
    "Extract DNA from a banana with salt, soap and alcohol", ["Lab work", "Biology", "Statistics", "Record keeping"],
    ["biology", "genetics", "dna", "lab", "science", "chemistry"], "Medical Lab Technologist")
add("Astronomer", "Science", "Studies stars, planets and the universe.", "IRA", "maths science tech", "creative freedom",
    "PCM", "PCM", 9, "low", "B", ["IISER IAT", "JEE Advanced", "CUET UG"], "B.Sc in physics, then an M.Sc and a PhD",
    ("math tech", "Do an M.Sc in physics or astronomy, then a PhD through JEST or NET", 6),
    "Track the moon or Jupiter for a month with the free Stellarium app", ["Physics", "Maths", "Programming", "Patience"],
    ["space", "stars", "astronomy", "planets", "physics", "telescope"], "Data Scientist", hard=True)
add("Forensic Scientist", "Science", "Studies evidence from crime scenes in a lab.", "IRC", "science organise", "helping security",
    "SCI", "SCI", 5, "medium", "B", ["CUET UG"], "B.Sc in forensic science or chemistry / biology, then an M.Sc",
    ("bio math", "Do an M.Sc in forensic science", 2),
    "Lift fingerprints from a glass with powder and tape", ["Chemistry", "Attention to detail", "Report writing", "Lab work"],
    ["crime", "detective", "chemistry", "biology", "lab", "science"], "Medical Lab Technologist")
add("Environmental Scientist", "Science", "Studies air, water, forests and climate, and how to protect them.", "IRS", "science language", "outdoors helping",
    "SCI", "SCI", 5, "medium", "B", ["CUET UG"], "B.Sc in environmental science, then an M.Sc",
    ("bio math tech", "Do an M.Sc in environmental science", 2),
    "Measure the waste your home makes for a week and cut it by a quarter", ["Field work", "Data analysis", "Report writing", "Chemistry"],
    ["environment", "nature", "climate", "wildlife", "pollution", "science", "geography"], "Agriculture Specialist")
add("Actuary", "Business and Finance", "Uses maths to work out risk for insurance and pensions.", "CIE", "maths organise", "income security balance",
    "MATHS", "COMM", 5, "low", "C", ["ACET", "CUET UG"], "Clear ACET after Class 12, then pass the actuarial papers alongside a maths, statistics or commerce degree",
    ("math commerce tech", "Clear ACET and start on the actuarial papers", 3),
    "Work out how likely it is to roll two sixes, then test it 100 times", ["Probability", "Statistics", "Excel", "Self-study"],
    ["maths", "statistics", "insurance", "numbers", "probability"], "Financial Analyst", hard=True)

# -------------------------------------------------- Agriculture and environment
add("Agriculture Specialist", "Agriculture and Food", "Helps farmers grow more with better seeds, soil and methods.", "RIE", "science hands people", "outdoors helping security",
    "SCI", "PCB", 4, "low", "B", ["CUET UG", "your state's agriculture entrance"], "B.Sc in agriculture. Agriculture subjects in Class 12 are accepted too",
    ("bio", "Do an M.Sc in agriculture, or try state agriculture officer and bank agriculture officer exams", 2),
    "Grow two pots of the same plant with different soil and compare them", ["Soil and crops", "Field work", "Biology", "Talking with farmers"],
    ["farming", "agriculture", "plants", "gardening", "nature", "biology"], "Food Technologist")
add("Food Technologist", "Agriculture and Food", "Makes packaged food safe, tasty and long-lasting.", "IRC", "science organise", "security creative",
    "SCI", "SCI", 4, "medium", "B", ["CUET UG", "JEE Main"], "B.Tech or B.Sc in food technology",
    ("bio tech", "Do an M.Sc in food technology", 2),
    "Compare how long bread lasts when it is stored in three different ways", ["Chemistry", "Quality testing", "Lab work", "Food safety rules"],
    ["food", "cooking", "chemistry", "science", "biology"], "Chef")
add("Forest Officer", "Agriculture and Food", "Protects forests and wildlife and leads field staff.", "RES", "science organise hands", "outdoors security leading",
    "SCI", "SCI", 4, "low", "C", ["UPSC Forest Service"], "A degree with a science subject, agriculture or engineering, then the UPSC Forest Service or a state forest exam",
    ("bio math tech", "Prepare for the UPSC Forest Service or a state forest service exam", 2),
    "Join a nature walk and list the birds and trees you can name", ["Ecology", "Physical fitness", "Leadership", "General knowledge"],
    ["forest", "wildlife", "animals", "nature", "trekking", "environment"], "Environmental Scientist", hard=True)

# ------------------------------------------------------- Business and finance
add("Chartered Accountant (CA)", "Business and Finance", "Checks accounts, handles tax and advises companies on money.", "CEI", "maths organise", "income security",
    "ANY", "COM", 5, "low", "C", ["CA Foundation"], "CA Foundation after Class 12, then Intermediate, practical training and the Final",
    (ANY, "Graduates with enough marks can skip Foundation and join CA Intermediate directly", 3),
    "Keep your family's accounts for one month and find where money can be saved", ["Accounting", "Tax", "Excel", "Self-discipline"],
    ["accounts", "accounting", "commerce", "tax", "money", "finance", "business"], "Banker", hard=True)
add("Company Secretary (CS)", "Business and Finance", "Makes sure a company follows the law and its own rules.", "CEI", "organise language", "security income balance",
    "ANY", "COM", 4, "low", "B", ["CSEET"], "CSEET after Class 12, then the Executive and Professional levels with training",
    (ANY, "Many graduates can join the CS Executive level directly", 3),
    "Write proper minutes of a class or club meeting", ["Company law", "Clear writing", "Organisation", "Attention to detail"],
    ["law", "commerce", "business", "accounts", "rules"], "Lawyer")
add("Banker", "Business and Finance", "Helps people and businesses with accounts, loans and savings.", "CES", "maths people organise", "security balance",
    "ANY", "COM", 3, "low", "B", ["IBPS PO"], "Any degree, then the IBPS or SBI officer or clerk exams",
    (ANY, "Prepare for the IBPS or SBI officer or clerk exams", 1),
    "Compare the interest on savings accounts at three banks", ["Quick maths", "Customer service", "Computer basics", "General awareness"],
    ["bank", "money", "commerce", "accounts", "finance", "government job"], "Government Officer (SSC)")
add("Financial Analyst", "Business and Finance", "Studies companies and markets to advise where to invest.", "CIE", "maths tech", "income",
    "ANY", "COMM", 4, "medium", "B", ["CUET UG", "CAT"], "B.Com, BBA or economics, then an MBA in finance or the CFA programme",
    (ANY, "Do an MBA in finance through CAT, or start the CFA programme", 2),
    "Follow three companies in the news for a month and note why their prices moved", ["Excel", "Accounting", "Reading company reports", "Presentation"],
    ["stock market", "shares", "finance", "money", "commerce", "economics", "business", "numbers"], "Banker")
add("Economist", "Business and Finance", "Studies how people, companies and countries use money and resources.", "ICE", "maths language", "helping freedom",
    "MATHS", "COMM", 5, "low", "B", ["CUET UG"], "BA / B.Sc in economics (Maths is needed at most good universities), then a master's",
    ("commerce math arts", "Do an MA in economics, then try the Indian Economic Service or research jobs", 2),
    "Track the price of five vegetables for a month and explain the changes", ["Statistics", "Writing", "Excel", "Current affairs"],
    ["economics", "money", "politics", "current affairs", "maths", "commerce"], "Financial Analyst")
add("Entrepreneur", "Business and Finance", "Starts and runs a business of their own.", "ERC", "people organise", "freedom income leading creative",
    "ANY", "ANY", 3, "low", "A", ["CUET UG"], "Any degree works. BBA or B.Com teaches the basics, and working in the field first helps most",
    (ANY, "Test your idea with ten paying customers before you spend much money", 0),
    "Sell something small, such as snacks or crafts, and write down every cost", ["Selling", "Basic accounts", "Leading people", "Handling risk"],
    ["business", "startup", "own business", "shop", "money", "selling"], "Sales Manager", note="Income is not fixed, and many new businesses close. Keep savings or a second income at the start.")
add("Marketing Manager", "Business and Finance", "Works out what customers want and how to reach them.", "EAC", "language people", "creative income leading",
    "ANY", "ANY", 5, "medium", "B", ["CUET UG", "CAT"], "BBA or any degree, then an MBA in marketing",
    (ANY, "Do an MBA through CAT, or start in a marketing or sales job", 2),
    "Pick an advert you like and list why it works", ["Clear writing", "Market research", "Presentation", "Digital tools"],
    ["marketing", "advertising", "brands", "business", "social media"], "Digital Marketer")
add("HR Manager", "Business and Finance", "Hires people, trains them and sorts out problems at work.", "SEC", "people organise language", "helping balance security",
    "ANY", "ANY", 5, "medium", "B", ["CUET UG", "CAT"], "BBA or any degree, then an MBA in human resources",
    (ANY, "Do an MBA in HR, or start as a recruiter", 2),
    "Settle a disagreement between friends by hearing both sides", ["Listening", "Labour law basics", "Organisation", "Interviewing"],
    ["people", "management", "business", "psychology", "teamwork"], "School Counsellor")
add("Management Consultant", "Business and Finance", "Solves business problems for many different companies.", "EIC", "maths language people", "income leading",
    "ANY", "PCM", 6, "high", "D", ["CAT", "CUET UG"], "A strong degree in any field, then usually an MBA from a top institute",
    (ANY, "Aim for a top MBA through CAT, with good work experience", 2),
    "Take a local shop's problem and suggest three fixes with costs", ["Problem solving", "Excel", "Presentation", "Business basics"],
    ["business", "strategy", "management", "case studies", "economics"], "Marketing Manager", hard=True)
add("Supply Chain Manager", "Business and Finance", "Gets goods from factory to shop on time and at low cost.", "ECR", "organise maths", "security income leading",
    "ANY", "ANY", 3, "medium", "B", ["CUET UG", "CAT"], "BBA in logistics or any degree; an MBA helps for senior roles",
    (ANY, "Do a logistics certificate, or an MBA in operations", 1),
    "Find out how milk or vegetables reach your local shop, step by step", ["Planning", "Excel", "Negotiation", "Problem solving"],
    ["logistics", "business", "management", "transport"], "Sales Manager")
add("Sales Manager", "Business and Finance", "Finds customers, understands their needs and closes deals.", "ESC", "people language", "income freedom leading",
    "ANY", "ANY", 3, "low", "B", ["CUET UG"], "Any degree; BBA or B.Com is common",
    (ANY, "Start as a sales executive in a product you believe in", 0),
    "Help at a shop for a day and note what makes people buy", ["Speaking", "Listening", "Negotiation", "Not giving up"],
    ["selling", "business", "talking", "people", "property"], "Travel Consultant")

# --------------------------------------------------------- Law and government
add("Lawyer", "Law and Government", "Advises people on the law and argues their case.", "EIA", "language people", "income helping freedom",
    "ANY", "ARTS", 5, "medium", "B", ["CLAT", "CUET UG"], "5-year BA LLB or BBA LLB through CLAT or a university entrance",
    (ANY, "3-year LLB after any degree", 3),
    "Join a debate, or watch a Supreme Court hearing online", ["Reading closely", "Arguing clearly", "Writing", "Research"],
    ["law", "debate", "politics", "justice", "reading", "history"], "Company Secretary (CS)")
add("Civil Servant (IAS / IPS)", "Law and Government", "Runs districts and departments, or leads the police, for the government.", "ESI", "language organise people", "helping security leading",
    "ANY", "ARTS", 5, "low", "D", ["UPSC Civil Services"], "Any degree, then the UPSC Civil Services exam. Most people need more than one attempt",
    (ANY, "Prepare for the UPSC exam for a year or more, alongside a backup job or state service exam", 2),
    "Read a newspaper for 20 minutes a day and write five lines about one story", ["General knowledge", "Essay writing", "Decision making", "Patience"],
    ["ias", "ips", "upsc", "government job", "politics", "history", "current affairs", "social service"], "Government Officer (SSC)", hard=True)
add("Government Officer (SSC)", "Law and Government", "Works in a central government office, such as tax, audit or administration.", "CSE", "organise maths language", "security balance",
    "ANY", "ANY", 4, "low", "B", ["SSC CGL"], "Any degree, then the SSC CGL exam. SSC CHSL is open after Class 12",
    (ANY, "Prepare for SSC CGL and similar exams for six months to a year", 1),
    "Solve one free SSC practice paper and see which part you enjoy", ["Quick maths", "Reasoning", "English", "General awareness"],
    ["government job", "ssc", "office", "railway", "administration"], "Banker", hard=True)
add("Police Officer", "Law and Government", "Prevents crime, investigates cases and keeps people safe.", "ERS", "hands people organise", "helping security outdoors leading",
    "ANY", "ANY", 3, "low", "B", ["your state's police exam"], "Constable after Class 12, or sub-inspector after any degree, through a state exam with a fitness test",
    (ANY, "Prepare for the sub-inspector exam, including the running and fitness tests", 1),
    "Start running three times a week and time yourself", ["Physical fitness", "Staying calm", "Law basics", "Speaking with people"],
    ["police", "crime", "fitness", "ips", "government job", "uniform", "ncc"], "Defence Officer")

# ------------------------------------------------------ Defence and transport
add("Defence Officer", "Defence and Transport", "Leads soldiers, sailors or air crew in the armed forces.", "ERS", "hands people organise", "security leading outdoors helping",
    "ANY", "PCM", 4, "low", "D", ["NDA", "CDS", "AFCAT"], "NDA after Class 12. The Army is open to all streams; the Navy and Air Force need Physics and Maths",
    (ANY, "Apply through CDS or AFCAT, then the SSB interview", 1),
    "Join NCC or a sports team, and practise running and push-ups", ["Physical fitness", "Leadership", "Maths and English", "Staying calm"],
    ["army", "navy", "air force", "defence", "ncc", "uniform", "sports", "nda"], "Police Officer", hard=True,
    note="All entries have strict age limits (for NDA about 16½ to 19½ years) and a medical test. Check them early.")
add("Commercial Pilot", "Defence and Transport", "Flies passenger or cargo aircraft.", "RIE", "science maths hands", "income outdoors",
    "PCM", "PCM", 2, "high", "D", ["DGCA licence exams"], "DGCA papers, a medical test and 200 hours at a flying school. Physics and Maths can be cleared later through open schooling",
    (ANY, "If you had Physics and Maths in Class 12, take the medical test first and then join a flying school", 2),
    "Try a free flight simulator and learn what each main instrument does", ["Physics", "Quick decisions", "English", "Staying calm"],
    ["flying", "aeroplanes", "pilot", "aviation", "travel"], "Air Traffic Controller",
    note="Training often costs more than ₹40 lakh. Do the DGCA medical test before you pay any fees.")
add("Air Traffic Controller", "Defence and Transport", "Guides aircraft so they take off, fly and land safely.", "ICR", "maths organise language", "security income",
    "PCM", "PCM", 4, "medium", "C", ["AAI ATC exam"], "B.Sc with Physics and Maths or a B.Tech, then the Airports Authority exam",
    ("tech math", "Prepare for the Airports Authority junior executive exam", 1),
    "Watch live flights on a tracking site and work out how they are kept apart", ["Concentration", "Clear speech", "Physics", "Quick decisions"],
    ["aviation", "aeroplanes", "airport", "physics", "maths"], "Government Officer (SSC)", hard=True)
add("Merchant Navy Officer", "Defence and Transport", "Sails and runs cargo ships around the world.", "RCE", "hands science organise", "income outdoors leading",
    "PCM", "PCM", 4, "high", "C", ["IMU CET"], "B.Sc nautical science or B.Tech marine engineering through IMU CET, with a medical and eyesight test",
    ("tech", "Mechanical engineers can do a one-year marine engineering course", 1),
    "Learn five knots and read about a cadet's life at sea", ["Navigation", "Physical fitness", "Teamwork", "Mechanics"],
    ["ships", "sea", "travel", "navy", "machines"], "Mechanical Engineer", note="You are away from home for months at a time.")
add("Cabin Crew", "Defence and Transport", "Looks after passengers' safety and comfort on flights.", "ESA", "people language", "outdoors income",
    "ANY", "ANY", 1, "low", "B", [], "Apply to airlines after Class 12; the airline trains you. A paid course is not required",
    (ANY, "Apply directly to airline recruitment days", 0),
    "Practise a safety announcement in English and Hindi", ["Spoken English", "Customer care", "First aid", "Grooming"],
    ["travel", "aviation", "airport", "people", "hospitality"], "Hotel Manager")

# --------------------------------------------------------- Education and social
add("Primary School Teacher", "Education and Social Work", "Teaches young children to read, count and get along.", "SAC", "people language", "helping security balance",
    "ANY", "ANY", 2, "low", "A", ["CTET"], "D.El.Ed (2 years) after Class 12, or a 4-year integrated B.Ed, then CTET or a state TET",
    (ANY, "Do a D.El.Ed, then CTET or a state TET. Check your state's rule before choosing a B.Ed for Classes 1 to 5", 2),
    "Teach a younger child one topic and see if they can explain it back", ["Patience", "Storytelling", "Lesson planning", "Speaking clearly"],
    ["teaching", "children", "kids", "school", "stories"], "Special Educator")
add("School Teacher", "Education and Social Work", "Teaches one or two subjects in Classes 6 to 12.", "SIA", "language people", "helping security balance",
    "ANY", "ANY", 4, "low", "B", ["CUET UG", "CTET"], "4-year integrated B.Ed, or a degree in your subject and then a B.Ed, then CTET or a state TET",
    (ANY, "Do a B.Ed, then CTET or a state TET", 2),
    "Help a classmate with your best subject once a week", ["Your subject", "Explaining simply", "Patience", "Class control"],
    ["teaching", "school", "history", "science", "maths", "english", "geography", "reading"], "Primary School Teacher")
add("College Professor", "Education and Social Work", "Teaches at a college and does research in one subject.", "ISA", "language science", "freedom security helping",
    "ANY", "ANY", 7, "low", "C", ["CUET UG", "UGC NET"], "Bachelor's and master's in one subject, then UGC NET and usually a PhD",
    (ANY, "Do a master's in your subject, then UGC NET", 4),
    "Read beyond the textbook on one topic and give a ten-minute talk", ["Deep subject knowledge", "Research", "Writing", "Public speaking"],
    ["teaching", "research", "reading", "history", "literature", "science", "philosophy"], "School Teacher", hard=True)
add("Special Educator", "Education and Social Work", "Teaches children with disabilities in the way that suits each child.", "SAI", "people language", "helping security",
    "ANY", "ANY", 3, "low", "A", [], "A Rehabilitation Council of India (RCI) approved diploma or B.Ed in special education",
    (ANY, "Do an RCI-approved B.Ed in special education", 2),
    "Volunteer at an inclusive school, or learn 20 signs of Indian Sign Language", ["Patience", "Observation", "Creative teaching", "Working with parents"],
    ["teaching", "children", "helping", "disability", "psychology"], "Primary School Teacher")
add("School Counsellor", "Education and Social Work", "Helps students with stress, studies and choices.", "SAI", "people language", "helping balance",
    "ANY", "ARTS", 5, "low", "B", ["CUET UG"], "BA in psychology or social work, then a master's or a diploma in guidance and counselling",
    (ANY, "Do an MA in psychology or a PG diploma in guidance and counselling", 2),
    "Listen to a friend for ten minutes without giving advice", ["Listening", "Psychology basics", "Keeping secrets", "Clear speaking"],
    ["helping", "listening", "psychology", "students", "people", "mental health"], "Social Worker")
add("Social Worker", "Education and Social Work", "Helps families and communities get support and solve problems.", "SEI", "people organise language", "helping outdoors",
    "ANY", "ARTS", 3, "low", "A", ["CUET UG"], "Bachelor of Social Work (BSW), then often a master's (MSW)",
    (ANY, "Do an MSW, or join an NGO fellowship", 2),
    "Volunteer with a local NGO for a weekend", ["Listening", "Organising people", "Local languages", "Report writing"],
    ["helping", "ngo", "social service", "community", "volunteering", "poor"], "School Counsellor")
add("Librarian", "Education and Social Work", "Organises books and digital information and helps people find it.", "CSI", "organise language", "balance security",
    "ANY", "ARTS", 4, "low", "A", ["CUET UG"], "Any degree, then a Bachelor of Library Science (1 year)",
    (ANY, "Do a Bachelor of Library Science", 1),
    "Sort your family's books or files with a system someone else can follow", ["Organisation", "Computer basics", "Helping readers", "Cataloguing"],
    ["books", "reading", "library", "quiet"], "Government Officer (SSC)")

# ------------------------------------------------------------ Design and arts
add("Architect", "Design and Arts", "Designs buildings that are safe, useful and good to look at.", "AIR", "design maths", "creative freedom income",
    "PCM", "PCM", 5, "medium", "B", ["NATA", "JEE Main"], "B.Arch (5 years) through NATA or JEE Main Paper 2",
    None, "Measure your room and draw its plan to scale", ["Drawing", "3D software", "Maths", "Working with clients"],
    ["buildings", "drawing", "design", "houses", "sketching", "maths"], "Interior Designer")
add("Interior Designer", "Design and Arts", "Plans rooms, colours, furniture and light.", "AER", "design people organise", "creative freedom",
    "ANY", "ANY", 3, "medium", "A", ["NID DAT", "CUET UG"], "B.Des or a diploma in interior design (1 to 4 years)",
    (ANY, "Do a one-year interior design diploma and build a portfolio", 1),
    "Plan a new layout for one room and move the furniture", ["Drawing", "Space planning", "3D software", "Budgeting"],
    ["design", "decoration", "drawing", "home", "colours"], "Graphic Designer")
add("Graphic Designer", "Design and Arts", "Makes logos, posters, packaging and social media art.", "ARC", "design tech", "creative freedom",
    "ANY", "ANY", 3, "low", "A", ["NID DAT", "UCEED"], "B.Des, BFA or a design diploma. A good portfolio matters most",
    (ANY, "Learn the main design tools and build a ten-piece portfolio", 1),
    "Redesign a local shop's sign or menu", ["Design software", "Typography", "Colour", "Listening to clients"],
    ["drawing", "design", "photoshop", "canva", "posters", "art", "painting"], "Animator / VFX Artist")
add("Fashion Designer", "Design and Arts", "Designs clothes and accessories and gets them made.", "AER", "design hands", "creative freedom",
    "ANY", "ANY", 4, "high", "B", ["NIFT entrance", "NID DAT"], "B.Des in fashion at NIFT, NID or another college",
    (ANY, "Do a master's or a one-year diploma in fashion", 2),
    "Turn an old piece of clothing into something new", ["Sketching", "Sewing", "Fabrics", "Trend research"],
    ["fashion", "clothes", "sewing", "style", "drawing", "design"], "Beauty and Hair Professional")
add("Product Designer", "Design and Arts", "Designs everyday objects, from chairs to phones.", "ARI", "design hands maths", "creative income",
    "ANY", "ANY", 4, "medium", "B", ["UCEED", "NID DAT"], "B.Des in product or industrial design at an IIT, NID or other college",
    (ANY, "Do an M.Des through CEED", 2),
    "Pick an object that is annoying to use and make a cardboard model of a better one", ["Sketching", "3D modelling", "Materials", "User research"],
    ["design", "drawing", "making things", "inventing", "gadgets"], "UI/UX Designer", hard=True)
add("Animator / VFX Artist", "Design and Arts", "Brings characters and effects to life for films, adverts and games.", "ARI", "design tech", "creative",
    "ANY", "ANY", 3, "medium", "A", ["NID DAT", "UCEED"], "B.Des / B.Sc in animation, or a diploma with a strong showreel",
    (ANY, "Do an animation diploma and make a one-minute showreel", 1),
    "Make a ten-second animation in the free program Blender or on paper", ["Drawing", "Blender or Maya", "Storytelling", "Patience"],
    ["animation", "cartoons", "anime", "drawing", "films", "video games", "vfx"], "Graphic Designer")
add("Photographer", "Design and Arts", "Takes pictures for weddings, news, products or nature.", "ARE", "design people", "creative freedom outdoors",
    "ANY", "ANY", 1, "low", "A", [], "Short courses or a BFA; assisting a working photographer is the quickest way in",
    (ANY, "Assist a professional and build a portfolio", 0),
    "Take 20 photos of one object with your phone and pick the best three", ["Light and framing", "Photo editing", "Dealing with clients", "Pricing"],
    ["photography", "photos", "camera", "videos", "travel", "nature"], "Film Maker / Video Editor", note="Income is uneven, especially in the first years.")
add("Musician", "Design and Arts", "Performs, records or teaches music.", "AES", "hands people", "creative freedom",
    "ANY", "ARTS", 3, "low", "A", ["CUET UG"], "A degree or diploma in music, with regular training and performances",
    (ANY, "Keep a steady job or teach music while you build an audience", 1),
    "Record one song and ask three people for honest feedback", ["Daily practice", "Performing", "Recording", "Networking"],
    ["music", "singing", "guitar", "songs", "piano", "tabla", "dance"], "School Teacher", note="Income is uneven. Teaching music is a common way to earn steadily.")
add("Actor / Theatre Artist", "Design and Arts", "Plays characters on stage, in films or online.", "AES", "language people hands", "creative freedom",
    "ANY", "ARTS", 3, "low", "A", ["NSD entrance", "FTII entrance"], "Any degree with theatre experience, then NSD, FTII or another acting school",
    (ANY, "Join a theatre group and try for NSD or FTII", 2),
    "Join your school or local drama group for one play", ["Voice and movement", "Memorising", "Confidence", "Handling rejection"],
    ["acting", "drama", "theatre", "films", "dance"], "Film Maker / Video Editor", hard=True, note="Few actors earn a steady living, so plan a second income.")
add("Beauty and Hair Professional", "Design and Arts", "Styles hair, skin and make-up, often in an own salon.", "AES", "hands people design", "creative freedom",
    "ANY", "ANY", 1, "low", "A", ["ITI admission"], "An ITI cosmetology course or a private diploma, possible from Class 10",
    (ANY, "Do a certified make-up or hair course", 1),
    "Do a friend's hair or make-up for a function and take before-and-after photos", ["Hair and skin care", "Hygiene", "Customer care", "Running a salon"],
    ["makeup", "beauty", "hair", "fashion", "style", "mehndi"], "Entrepreneur")

# --------------------------------------------------------------------- Media
add("Journalist", "Media and Language", "Finds out what is happening and reports it truthfully.", "AIE", "language people", "helping freedom outdoors",
    "ANY", "ARTS", 3, "medium", "A", ["CUET UG"], "BA in journalism and mass communication, or any degree and then a PG diploma, for example at IIMC",
    (ANY, "Do a PG diploma in journalism, for example at IIMC", 1),
    "Interview someone in your area and write a 300-word news story", ["Clear writing", "Asking questions", "Checking facts", "Video basics"],
    ["news", "writing", "current affairs", "politics", "reporting", "journalism"], "Content Writer")
add("Content Writer", "Media and Language", "Writes articles, scripts and web pages.", "AIC", "language tech", "creative freedom balance",
    "ANY", "ARTS", 3, "low", "A", ["CUET UG"], "Any degree; English, journalism or mass communication helps",
    (ANY, "Publish ten good samples online and apply with them", 0),
    "Write a 300-word blog post and cut it to 200 words", ["Clear writing", "Editing", "Research", "Search basics"],
    ["writing", "blog", "stories", "poems", "reading", "english", "books"], "Translator")
add("Film Maker / Video Editor", "Media and Language", "Plans, shoots and edits films, series and online videos.", "AER", "design tech people", "creative freedom",
    "ANY", "ANY", 3, "medium", "A", ["FTII entrance", "CUET UG"], "A degree or diploma in film or mass communication; your own videos matter most",
    (ANY, "Learn a professional editing program and build a showreel", 1),
    "Shoot and edit a one-minute film with your phone", ["Editing software", "Storytelling", "Camera work", "Working to deadlines"],
    ["films", "movies", "videos", "youtube", "editing", "camera"], "Photographer")
add("Digital Marketer", "Media and Language", "Promotes products through search, social media and email.", "EAI", "language tech", "creative freedom balance",
    "ANY", "ANY", 3, "low", "A", ["CUET UG"], "Any degree plus free or low-cost certificates and practice",
    (ANY, "Take free certificates and run a small real campaign", 0),
    "Run a social media page on something you like for a month and track what works", ["Writing", "Data basics", "Social media tools", "Search basics"],
    ["social media", "instagram", "youtube", "marketing", "advertising", "business"], "Content Writer")
add("Translator", "Media and Language", "Turns speech or writing from one language into another.", "ASC", "language organise", "freedom balance",
    "ANY", "ARTS", 4, "low", "B", ["CUET UG", "SSC CGL"], "A degree in a language, then a translation diploma. The government hires translators through SSC",
    (ANY, "Do a PG diploma in translation", 1),
    "Translate a short story and ask a fluent speaker to check it", ["Two or more languages", "Accuracy", "Cultural knowledge", "Typing"],
    ["languages", "english", "hindi", "foreign language", "reading", "sanskrit"], "Content Writer")
add("Event Manager", "Media and Language", "Plans weddings, concerts, exhibitions and company events.", "ECS", "organise people", "creative leading freedom",
    "ANY", "ANY", 3, "low", "A", ["CUET UG"], "BBA or a diploma in event management; helping at real events counts most",
    (ANY, "Join an event company as a coordinator", 0),
    "Organise a small event at school and keep to a budget", ["Planning", "Negotiation", "Budgeting", "Staying calm"],
    ["events", "weddings", "parties", "organising", "festivals"], "Hotel Manager")

# ---------------------------------------------------------------- Hospitality
add("Chef", "Hospitality and Travel", "Creates dishes and runs a kitchen.", "RAE", "hands organise", "creative freedom",
    "ANY", "ANY", 3, "medium", "A", ["NCHM JEE"], "B.Sc in hospitality through NCHM JEE, or a culinary diploma or ITI course",
    (ANY, "Do a one-year culinary diploma, or start as a kitchen trainee", 1),
    "Cook a full meal for your family from one new cuisine", ["Cooking", "Working fast", "Hygiene", "Costing dishes"],
    ["cooking", "food", "baking", "kitchen", "restaurant"], "Food Technologist")
add("Hotel Manager", "Hospitality and Travel", "Runs a hotel's rooms, staff and service.", "ESC", "people organise language", "leading outdoors",
    "ANY", "ANY", 3, "medium", "A", ["NCHM JEE"], "B.Sc in hospitality and hotel administration through NCHM JEE",
    (ANY, "Join a hotel management trainee programme", 1),
    "Host guests at home and plan everything from arrival to goodbye", ["Customer care", "Spoken English", "Team leading", "Problem solving"],
    ["hotel", "hospitality", "travel", "people", "tourism"], "Travel Consultant")
add("Travel Consultant", "Hospitality and Travel", "Plans trips and leads or books tours.", "ESC", "people organise language", "outdoors freedom",
    "ANY", "ANY", 3, "low", "A", ["CUET UG"], "BBA or BA in tourism, or a diploma. Tour guides need a government licence",
    (ANY, "Do a short tourism certificate and start at a travel company", 1),
    "Plan a three-day trip in your state with a fixed budget", ["Geography", "Customer care", "Booking systems", "Languages"],
    ["travel", "tourism", "geography", "history", "culture", "trekking"], "Event Manager")

# --------------------------------------------------------------------- Sports
add("Sports Coach", "Sports and Fitness", "Trains players or teaches physical education.", "SRE", "hands people", "helping outdoors leading",
    "ANY", "ANY", 4, "low", "B", ["CUET UG"], "B.P.Ed or a B.Sc in physical education, or an NIS coaching diploma",
    (ANY, "Do a B.P.Ed or an NIS coaching diploma", 2),
    "Coach younger children in your sport for a month", ["Your sport", "Fitness training", "Motivating people", "First aid"],
    ["sports", "cricket", "football", "fitness", "games", "running", "kabaddi", "badminton"], "Fitness Trainer")
add("Professional Athlete", "Sports and Fitness", "Competes at state, national or international level.", "RES", "hands", "outdoors freedom",
    "ANY", "ANY", 3, "low", "A", [], "Join an academy or a Sports Authority of India centre early. Sports quotas help with college and government jobs",
    (ANY, "This path nearly always starts in school. Look at coaching or sports management too", 1),
    "Ask a qualified coach for an honest view of your level", ["Daily training", "Fitness", "Diet", "Mental strength"],
    ["sports", "cricket", "football", "athletics", "running", "badminton", "kabaddi"], "Sports Coach", hard=True, note="Very few players earn a living from sport. Keep studying alongside it.")
add("Fitness Trainer", "Sports and Fitness", "Helps people get fit and healthy in a gym, studio or online.", "SRE", "hands people", "helping freedom outdoors",
    "ANY", "ANY", 1, "low", "A", [], "A certified trainer or yoga course (a few months)",
    (ANY, "Take a recognised trainer certificate", 0),
    "Make a four-week fitness plan for yourself and follow it", ["Exercise technique", "Anatomy basics", "Motivating people", "First aid"],
    ["gym", "fitness", "yoga", "sports", "dance", "health"], "Sports Coach")

# ------------------------------------------------------------- Skilled trades
add("Electrician", "Skilled Trades", "Installs and repairs wiring, solar panels and equipment.", "RCI", "hands tech", "security freedom",
    "ANY", "ANY", 2, "low", "A", ["ITI admission"], "ITI electrician trade (2 years), possible from Class 10, then an apprenticeship",
    (ANY, "Do an ITI trade or a solar installer certificate", 1),
    "Learn how a home fuse box works from an electrician. Do not open one alone", ["Wiring", "Safety rules", "Reading diagrams", "Customer care"],
    ["electricity", "repair", "machines", "wiring", "solar", "gadgets"], "Automobile Technician")
add("Automobile Technician", "Skilled Trades", "Services and repairs bikes, cars and electric vehicles.", "RCI", "hands tech", "security freedom",
    "ANY", "ANY", 2, "low", "A", ["ITI admission"], "ITI motor mechanic trade (2 years), possible from Class 10, or a polytechnic diploma",
    (ANY, "Do a manufacturer's service training or an electric vehicle course", 1),
    "Help service a bike and learn the name of every part you touch", ["Engine basics", "Diagnostics", "Tools", "Electric vehicles"],
    ["cars", "bikes", "engines", "repair", "machines", "automobile"], "Electrician")
