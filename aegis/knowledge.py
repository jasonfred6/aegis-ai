"""Small curated reference set; general AI answers are not fact-checked."""
import re
from .academy import PHISH, CLICK, CISA, NIST, PY

PHISH_TEXT = ("Phishing: a deceptive message or site impersonates a trusted party to lure "
              "someone into revealing information or taking an unsafe action. Verify suspicious "
              "requests using a known independent channel.")
CLICK_TEXT = ("Clickjacking: a misleading user interface causes an unintended interaction. "
              "For frame-based clickjacking, website owners can consider frame restrictions.")
COMPARE = (PHISH_TEXT + "\n\n" + CLICK_TEXT +
           "\n\nKey distinction: deceptive communication versus deceptive interaction. "
           "They are not synonyms, though techniques can overlap.")
REFERENCES = (
    ("Phishing vs clickjacking", COMPARE, PHISH + "\n" + CLICK),
    ("Authentication vs authorization",
     "Authentication verifies identity. Authorization determines permitted actions.", NIST),
    ("Encryption vs hashing",
     "Encryption transforms data with a key so authorized parties can recover it. Hashing yields a digest and is not encryption; a digest alone does not authenticate the source.", NIST),
    ("DNS vs HTTPS",
     "DNS resolves names to records, including addresses. HTTPS uses TLS to protect web communication in transit; it does not prove a site's claims are truthful.", NIST),
    ("MFA and account safety",
     "Multi-factor authentication uses different categories of evidence. Keep recovery codes private and verify unexpected requests independently.", CISA),
    ("Python fundamentals",
     "A variable refers to a value. A list is an ordered collection. A dictionary maps keys to values. A function groups reusable logic.", PY),
)

def normalize(text):
    return re.sub(r"[^a-z0-9]+", " ", text.casefold()).strip()

def reference_answer(text):
    """Exact, narrow educational intents only; never treat keywords as a safety filter."""
    q = normalize(text)
    if q in {"phishing vs clickjacking", "clickjacking vs phishing",
             "difference between phishing and clickjacking",
             "what is the difference between phishing and clickjacking",
             "what is the difference between clickjacking and phishing",
             "are phishing and clickjacking the same", "compare phishing and clickjacking"}:
        return "AEGIS curated reference (not generated)\n\n"+COMPARE+"\n\nSources:\n"+PHISH+"\n"+CLICK
    if q in {"what is phishing", "define phishing", "explain phishing", "phishing"}:
        return "AEGIS curated reference (not generated)\n\n"+PHISH_TEXT+"\n\nSource: "+PHISH
    if q in {"what is clickjacking", "define clickjacking", "explain clickjacking", "clickjacking"}:
        return "AEGIS curated reference (not generated)\n\n"+CLICK_TEXT+"\n\nSource: "+CLICK
    for title,body,source in REFERENCES[1:]:
        name=normalize(title)
        variants={name,"explain "+name,"what is "+name,"compare "+name.replace(" vs "," and "),
                  "what is the difference between "+name.replace(" vs "," and "),
                  "difference between "+name.replace(" vs "," and ")}
        if " vs " in name:
            a,b=name.split(" vs ")
            variants.update({b+" vs "+a,"difference between "+b+" and "+a,
                "what is the difference between "+b+" and "+a})
        if q in variants:
            return "AEGIS curated reference (not generated)\n\n"+body+"\n\nSource: "+source
    return None

def background(text):
    q = normalize(text)
    if re.search(r"\b(phishing|clickjacking)\b", q):
        return COMPARE+"\nSources: "+PHISH+"; "+CLICK
    matches=[body+" Source: "+source for title,body,source in REFERENCES[1:]
             if " vs " in normalize(title) and all(re.search(r"\b"+re.escape(term)+r"\b",q)
                  for term in normalize(title).split(" vs "))]
    return "\n".join(matches)
