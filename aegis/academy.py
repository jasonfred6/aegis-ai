"""Original, offline learning content. No code is executed by the Academy."""
from dataclasses import dataclass

PY = "https://docs.python.org/3/tutorial/"
NIST = "https://csrc.nist.gov/glossary"
PHISH = "https://csrc.nist.gov/glossary/term/phishing"
CLICK = "https://cheatsheetseries.owasp.org/cheatsheets/Clickjacking_Defense_Cheat_Sheet.html"
CISA = "https://www.cisa.gov/secure-our-world"
OWASP = "https://owasp.org/www-project-top-ten/"
CSF = "https://www.nist.gov/cyberframework"

@dataclass(frozen=True)
class Lesson:
    id: str
    path: str
    level: str
    title: str
    body: str
    example: str
    question: str
    options: tuple
    correct: int
    why: str
    source: str

def cyber(id, level, title, body, example, question, options, correct, why, source=NIST):
    return Lesson("cy-"+id, "Cybersecurity", level, title, body, example, question, options, correct, why, source)

def python(id, level, title, body, example, question, options, correct, why):
    return Lesson("py-"+id, "Python", level, title, body, example, question, options, correct, why, PY)

LESSONS = (
    cyber("start","Foundations","What is cybersecurity?",
        "Cybersecurity protects systems, information and people from harm. Defensive work includes preventing problems, noticing unusual activity and recovering safely. Always have explicit permission before working on a system.",
        "A school keeps marks private, accurate and available when teachers need them.",
        "Which goal is defensive cybersecurity?",("Reading someone else's private messages","Keeping school records accurate and private","Removing security controls without permission"),1,"Protection, not unauthorized access, is the goal."),
    cyber("cia","Foundations","The CIA triad",
        "Confidentiality limits who can read data. Integrity means data is correct and unaltered without permission. Availability means authorized users can reach what they need.",
        "A backup restores a missing homework file. A permission setting prevents others reading it.",
        "Which property does restoring a missing file mainly support?",("Confidentiality","Integrity","Availability"),2,"Availability is about access when needed."),
    cyber("network","Foundations","Networks and the internet",
        "A network connects devices. IP addresses identify endpoints at the network layer. DNS helps translate names to addresses. HTTPS protects a web connection in transit but does not establish that every claim on a website is true.",
        "You type a website name. DNS helps find its address, and your browser uses HTTPS when configured.",
        "What is DNS mainly for?",("Finding addresses associated with names","Encrypting stored photos","Guaranteeing a website is honest"),0,"DNS resolves names; it does not guarantee trust."),
    cyber("identity","Foundations","Identity and access",
        "Authentication checks who you are. Authorization decides what you're allowed to do. Least privilege means granting only the access needed for a task.",
        "A student can read their own grades. A teacher may update grades for their class after signing in.",
        "Which process decides whether the student can edit grades?",("Authentication","Authorization","Backup"),1,"Authorization determines permitted actions."),
    cyber("accounts","Foundations","Safer accounts",
        "Use unique passwords, a trusted password manager where appropriate, and multi-factor authentication. Keep recovery information private and verify unexpected requests through a known channel.",
        "A fictional account alert says a request was unexpected.",
        "What should you do?",("Share a recovery code","Accept every prompt","Reject it and check the account through its official app"),2,"A known official channel avoids trusting an unexpected request.",CISA),
    cyber("phish","Applied","Recognizing phishing",
        "Phishing is a deceptive communication that impersonates a trusted party to lure someone into revealing sensitive information or taking an unsafe action. Judge messages by evidence, not appearance alone.",
        "Fictional email: 'Urgent account verification'. The sender is unfamiliar and asks for a password.",
        "Which response is safest?",("Open the account from a known official address and report the message","Reply with your password","Trust the company logo"),0,"Verify independently rather than interacting with the suspicious request.",PHISH),
    cyber("click","Applied","Clickjacking is different",
        "Clickjacking is deceptive user-interface interaction: a person intends one action but unknowingly triggers another. Phishing is primarily deceptive communication; the two are distinct even when both involve websites. Frame restrictions can help defend against frame-based clickjacking.",
        "A fictional interface says 'View preview', but the actual action is different from what the user expects.",
        "What is the defining issue?",("A missing backup","An unintended action caused by misleading interface presentation","A slow internet connection"),1,"A mismatch between intended and actual interaction is the key distinction.",CLICK),
    cyber("risk","Applied","Risk and threat modeling",
        "An asset is something valuable. A threat is potential harm. A vulnerability is a weakness. Risk combines the likelihood and consequences of harm. Start with assets, then identify protections and remaining uncertainty.",
        "A class project folder is valuable. Accidental deletion is a threat; no backup increases exposure.",
        "Which is the asset?",("Accidental deletion","No backup","The class project folder"),2,"The asset is what we intend to protect."),
    cyber("crypto","Applied","Encryption, hashing and backups",
        "Encryption protects data confidentiality and can be reversed with the proper key. Hashing produces a digest and is not encryption. Backups support recovery; they should be protected and tested.",
        "A file digest changes after an edit. A saved encrypted backup needs its key to be read.",
        "Which concept supports checking if a file changed?",("Hash comparison","Screen brightness","Deleting the backup"),0,"Compare trusted digests to detect changes; a digest alone is not proof of origin."),
    cyber("logs","Applied","Reading logs",
        "Logs record events. A timestamp, event type and source help establish context. A single unusual event is an observation, not proof of compromise. Use corroborating evidence and avoid exposing private records.",
        "Fictional log: 09:00 sign-in failed; 09:03 sign-in success; 09:04 settings viewed.",
        "What can you conclude confidently?",("An attacker definitely succeeded","A failed sign-in and a later success were recorded","The account is definitely safe"),1,"State what the records show before making an inference."),
    cyber("web","Next steps","Defensive web security",
        "Web applications have trust boundaries. Server-side validation, authorization for every protected action, safe database APIs and security headers are examples of defensive design. Never assume that browser-side checks protect the server.",
        "A fictional homework portal must prevent students from editing grades that they cannot manage.",
        "Where should permission be enforced?",("Only in the visible button","Only in the page colors","On the server for each protected action"),2,"The server must enforce permissions independently of the interface.",OWASP),
    cyber("incident","Next steps","Incident response",
        "A defensive response includes preparing, detecting and analyzing, containing impact, recovering and learning. Preserve relevant evidence, follow your organization's process, and involve responsible administrators. Do not make major changes before understanding the consequences.",
        "A fictional school device reports several unexpected sign-in attempts.",
        "What is a useful first action?",("Record the alert and notify the responsible administrator","Publicly post account details","Delete every log"),0,"Document the observation and escalate appropriately.",CSF),
    python("start","Foundations","Your first Python program",
        "A program is a sequence of instructions. print displays a value. Text needs quotation marks, unlike a numeric literal. Read the code and predict its output before trying it in your own learning environment.",
        'print("Hello, AEGIS")',"What appears on screen?",("Hello, AEGIS","print","Nothing"),0,"print displays the text inside the quotes."),
    python("variables","Foundations","Variables and types",
        "A variable name refers to a value. Integers store whole numbers, strings store text, booleans represent True or False, and floats represent decimal numbers.",
        'score = 7\nname = "Asha"\nprint(score + 2)',"What is printed?",("72","9","Asha"),1,"score is an integer, so + performs addition."),
    python("input","Foundations","Input and conversion",
        "input returns text. int can convert valid integer text to a number. Convert carefully and handle invalid input later as you learn exceptions.",
        'age_text = "17"\nnumber = int(age_text)\nprint(number + 1)',"What is printed?",("171","17","18"),2,"int converts '17' to the integer 17."),
    python("conditions","Foundations","Decisions with if",
        "An if statement runs a block when a condition is true. elif checks another condition and else handles the remaining case. Indentation groups statements.",
        'score = 8\nif score >= 5:\n    print("Pass")\nelse:\n    print("Retry")',"What is printed?",("Pass","Retry","Both"),0,"8 is greater than or equal to 5."),
    python("lists","Foundations","Lists and indexes",
        "A list is an ordered, mutable collection. Indexing starts at zero. len counts items. append adds an item at the end.",
        'colors = ["blue", "mint", "gold"]\nprint(colors[1])',"What is printed?",("blue","mint","gold"),1,"Index 1 refers to the second item."),
    python("loops","Foundations","Loops",
        "A for loop visits items from an iterable. range(3) produces 0, 1 and 2, not 3. A while loop repeats as long as its condition remains true.",
        'total = 0\nfor n in range(3):\n    total += n\nprint(total)',"What is printed?",("0","6","3"),2,"The sum of 0, 1 and 2 is 3."),
    python("dict","Applied","Dictionaries",
        "A dictionary maps keys to values. Use a key to access its value; get can return a default if a key is missing.",
        'record = {"status": "ok", "count": 2}\nprint(record["status"])',"What is printed?",("ok","status","2"),0,"The status key maps to the string ok."),
    python("functions","Applied","Functions",
        "Functions group reusable logic. Parameters receive inputs; return sends a result to the caller. A returned value is not automatically displayed.",
        'def double(n):\n    return n * 2\nprint(double(4))',"What is printed?",("4","8","None"),1,"The function returns twice the input."),
    python("strings","Applied","Strings and text",
        "Text can be split, stripped and compared. lower creates a lowercase copy; strip removes leading and trailing whitespace. These methods do not mutate the original string.",
        'text = "  Alert  "\nprint(text.strip().lower())',"What is printed?",("  Alert  ","Alert","alert"),2,"Whitespace is removed and letters are converted to lowercase."),
    python("errors","Applied","Handling errors",
        "try groups code that may fail. except handles specified exceptions. Catch the expected exception rather than silently ignoring everything.",
        'try:\n    number = int("hello")\nexcept ValueError:\n    print("Invalid number")',"What is printed?",("Invalid number","hello","0"),0,"Invalid integer text raises ValueError."),
    python("tests","Next steps","Testing your logic",
        "A test checks an expected behavior with known inputs. Test normal cases, boundaries and invalid input. An assertion is useful while learning, but is not a substitute for validating untrusted input in production.",
        'def add(a, b):\n    return a + b\nassert add(2, 3) == 5',"What does this assertion check?",("The function uses the internet","The result of add(2, 3) is 5","All possible inputs are correct"),1,"A test checks the specific behavior it expresses."),
    python("project","Next steps","Mini project: summarize fictional events",
        "Combine lists, dictionaries, functions and loops. Work on synthetic records rather than real account data. First write a small counting function and test it on known samples.",
        'events = ["ok", "fail", "ok", "fail"]\ncount = 0\nfor event in events:\n    if event == "fail":\n        count += 1\nprint(count)',"How many failed events does the code count?",("4","0","2"),2,"There are two entries equal to fail."),
)
BY_ID = {item.id: item for item in LESSONS}
PATHS = ("Cybersecurity", "Python")

def key(lesson):
    return "academy:"+lesson.id

def track(path):
    return tuple(l for l in LESSONS if l.path == path)

def completed(progress, path=None):
    return sum(bool(progress.get(key(l), {}).get("passed")) for l in LESSONS if path is None or l.path == path)

def next_lesson(progress, path):
    return next((l for l in track(path) if not progress.get(key(l), {}).get("passed")), None)
