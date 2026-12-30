"""Offline exercises. All records and organizations are fictional."""
from .lessons import LESSONS

TICKET = "A public support ticket"


def ticket_feedback(marks, choice):
    if (not isinstance(marks, list) or len(marks) > 4 or
            any(type(n) is not int or not 0 <= n < 4 for n in marks)):
        raise ValueError("Choose lines from this ticket.")
    selected = set(marks)
    if not selected:
        return "Start with the ticket. Mark the lines Jay should keep private."
    if 2 not in selected:
        return "Which line tells strangers how to contact Jay? Mark it too."
    if 3 not in selected:
        return "You caught the email. What could the attached browser session reveal?"
    if selected & {0, 1}:
        return "You found both private details. Keep the app version and the timeout so the developer can reproduce the issue."
    if choice != ITEMS[TICKET][5]:
        return "Your highlights are right. Choose the answer that keeps both of those details private."
    return ""

CASES = [
    ("The sign-in alert", "Identity",
     "A student asks whether this alert proves someone got into their account.",
     "08:02   Laptop A     Sign-in successful\n08:07   Device B     Password accepted\n08:07   Device B     Second factor denied\n08:08   Device B     Session not issued",
     "Which conclusion fits the evidence?",
     ["Device B opened the account.", "The password may be exposed. Device B was denied a session.", "There is nothing to review."], 1,
     "Separate password verification from session creation. The records show the second check blocked this attempt. If the student did not initiate it, review sessions and change the password through the official account page.",
     "Look for the event that grants access, not just the first check."),
    ("The invoice switch", "Phishing",
     "A supplier appears to have changed their payment details. Review the message before the team approves anything.",
     "From: Harbour Supplies <orders@harbour.example>\nReply-To: changes@billing.example\nRequest: Replace our payment details today.\nNote: Please do not call our office.",
     "What would you do first?",
     ["Reply to the message for confirmation.", "Accept the change based on the display name.", "Pause the change and call a known supplier contact."], 2,
     "The reply address differs and the message discourages verification. Neither detail alone proves fraud. Use an independently maintained contact, document the result and follow approval procedures.",
     "Which communication channel is independent of this message?"),
    ("The shared folder", "Access control",
     "The robotics club needs to publish a schedule. Only two coordinators should edit it.",
     "Resource:  workshop schedule\nCurrent:   Anyone with link • Editor\nRequired:  Club members • Viewer\n           Coordinators • Editor",
     "Which change best matches the requirement?",
     ["Remove public editing and assign the two group roles.", "Make everyone an editor.", "Give the coordinators the owner's password."], 0,
     "Least privilege means granting the minimum access needed. Check inherited sharing as well, then verify the result with a viewer account.",
     "Match each group's job to the smallest useful permission."),
    ("A green backup report", "Recovery",
     "A help desk needs to recover a project. The recovery objective allows at most one day of lost work.",
     "Mon 18:00   Backup complete • restore verified\nTue 18:00   Backup complete • restore failed\nWed 12:00   Recovery requested",
     "What can the report establish?",
     ["Tuesday is definitely usable.", "Only Monday is verified, and it is 42 hours old.", "All copies are unusable."], 1,
     "Monday at 18:00 to Wednesday at noon is 42 hours. A copy job can succeed even if a restore fails. Preserve the available copies, investigate the failure and report the gap.",
     "Count hours from the last verified restore point."),
    (TICKET, "Privacy",
     "Review this fictional ticket before sharing it with an external maintainer.",
     "App: Calendar demo 2.1\nError: Sync timed out after 30 seconds\nAccount: learner@example.invalid\nAttachment: full browser session export",
     "Which version should go into a public issue?",
     ["Post the complete export.", "Remove only the account name.", "Share the version, error and sanitized reproduction steps."], 2,
     "Session exports can include tokens and personal data. Reproduce with dummy data and share the smallest useful example. Keep sensitive reports in an approved private channel.",
     "What does the maintainer need to reproduce the timeout?"),
    ("The missing hour", "Log analysis",
     "Two systems disagree on when a file was restored. Both clocks are accurate.",
     "Audit log     09:15 UTC      Restore started\nSupport log   14:47 UTC+05:30 Restore finished\nAudit log     09:19 UTC      Verification passed",
     "After normalizing the time zones, what happened?",
     ["Restore finished at 09:17 UTC, before verification.", "Restore lasted over five hours.", "Verification came before the restore."], 0,
     "Subtract five hours and thirty minutes from 14:47. The three records now form a consistent timeline. Preserve original time zones alongside normalized timestamps in a report.",
     "Convert the middle timestamp to UTC first."),
    ("An unexpected extension", "Device safety",
     "A classmate wants a browser extension for a simple timer.",
     "Purpose: count down 25 minutes\nPermissions requested:\n  - Read and change data on all sites\n  - Access browsing history\nPublisher: unverified",
     "Which decision minimizes unnecessary access?",
     ["Allow it once and leave it installed.", "Use a built-in timer and skip the permissions.", "Assume a large permission list means better quality."], 1,
     "A timer can work without reading web pages. Excessive permissions increase exposure even when there is no evidence of abuse.",
     "Compare the timer's job with the access requested."),
    ("Triage the outage", "Incident response",
     "The library portal is unavailable. Write the first status update from these observations.",
     "10:02   Three users report timeouts\n10:04   Health check failed\n10:05   Maintenance calendar empty\n10:06   Cause under investigation",
     "Which update is accurate?",
     ["All user data was stolen.", "No one is affected.", "The portal is unavailable to several users. The cause is unknown."], 2,
     "Report confirmed impact, separate hypotheses and give a time for the next update. Lack of planned maintenance does not establish a cause.",
     "Which claims have a supporting observation?"),
]

# Stable keys keep progress and private notes attached to their exercise.
ITEMS = {}
for title, body, question, choices, answer, why in LESSONS:
    ITEMS[title] = ("Foundations", body, "", question, choices, answer, why, "")
for title, area, body, evidence, question, choices, answer, why, hint in CASES:
    ITEMS[title] = (area, body, evidence, question, choices, answer, why, hint)


def next_topic(progress):
    return next((name for name in ITEMS if not progress.get(name, {}).get("passed")), None)

