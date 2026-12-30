"""Original, fictional paper labs. All decisions are local and have no external effects."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Module:
    rank: str
    skill: str
    work: tuple
    diagram: tuple
    # Concept, everyday illustration, then transfer to a new situation.
    guide: tuple
    # Prompt, three options, correct index, reasoning.
    exam: tuple
    review: tuple


def lessons(*ids):
    return tuple("academy:" + i for i in ids)


def studio(*ids):
    return tuple("studio:" + i for i in ids)


MODULES = (
    Module("Rookie", "Protect personal data",
           lessons("cy-start", "cy-cia") + ("A public support ticket", "Permission and ethics"),
           ("Collect", "Reduce", "Share"),
           ("A person can be recognizable without their name. Start with what the recipient needs to do, then remove everything else.",
            "A repair desk needs to see a broken button. Crop the photo to the button. A bus pass on the desk could identify its owner.",
            "Check the whole export. A black rectangle on a slide may still leave the original text selectable underneath. Open the final copy and verify it."),
           ("A volunteer needs a headcount. What should you share?", ("A roster with initials", "The total number", "A screenshot of attendance"), 1,
            "A count answers the question without revealing which individuals attended."),
           ("Which item could identify someone even after their name is removed?", ("Their unique membership number", "The number of chairs", "The event duration"), 0,
            "A stable identifier can link records to a person.")),
    Module("Explorer", "Verify a request",
           lessons("cy-identity", "cy-accounts", "cy-phish") + ("Account security", "Recognizing phishing", "The invoice switch"),
           ("Pause", "Verify", "Report"),
           ("Treat the identity shown in a message and the identity of its sender as separate claims. Verify important changes through an independent route.",
            "A note on a locker says practice has moved and gives a number to call. Ask the coach through the team directory you already use.",
            "Even a familiar mailbox could be sending an unexpected request. Confirm the exact change and whether the person has authority to request it."),
           ("Which confirmation is independent of an unexpected message?", ("A reply to the same thread", "The phone number in its footer", "A call using a previously saved directory"), 2,
            "The sender cannot choose the number in a separate, trusted directory."),
           ("A familiar contact asks for an unusual change. What needs checking?", ("Only spelling", "Identity and authority for this change", "Whether the logo is sharp"), 1,
            "A convincing presentation does not establish permission.")),
    Module("Apprentice", "Trace a program",
           lessons("py-start", "py-variables", "py-input", "py-conditions") + studio("hello", "variables", "decisions"),
           ("Read", "Compare", "Branch"),
           ("Track a value and its type separately. A line that assigns a value changes what the next line sees. A comparison chooses the branch.",
            "A scoreboard shows 09. A printed label is text. A numeric counter can add one to nine to reach ten.",
            "Trace the boundary before and after a threshold. A rule using greater than excludes equality. Include the equal case in your tests."),
           ("If count is 3, which test is true?", ("count >= 3", "count > 3", "count < 3"), 0,
            "The equal sign includes the threshold itself."),
           ("In Python, what is the value of '2' + '3'?", ("5", "6", "The text '23'"), 2,
            "Adding two strings joins the text. Convert to numbers for arithmetic.")),
    Module("Guardian", "Locate a service fault",
           lessons("cy-network", "cy-click") + ("lab:network-journey", "Software updates", "An unexpected extension"),
           ("Lookup", "Connect", "Respond"),
           ("Finding an address, reaching the destination and receiving useful content are distinct outcomes. Mark the last confirmed successful step.",
            "A working address book helps a courier find the shop. The courier may still arrive when the shop is closed.",
            "Compare the same step across two observations. A cached copy might appear even when a fresh request fails. Specify which version you observed."),
           ("A fresh request reached the service. It replied ‘maintenance’. Which step clearly worked?", ("Every page loaded", "The request reached a responding service", "All stored data was checked"), 1,
            "A response confirms some connectivity but says little about the data behind the page."),
           ("A cached page is visible offline. What does that establish?", ("A local copy exists", "The server is online", "A fresh lookup succeeded"), 0,
            "Distinguish local evidence from a new exchange.")),
    Module("Investigator", "Reconstruct a timeline",
           lessons("cy-logs", "py-lists", "py-loops") + studio("lists", "loops") + ("The missing hour",),
           ("Source", "Align", "Compare"),
           ("Keep original timestamps and record any correction separately. Translate times to one reference before deciding which event came first.",
            "Two station clocks disagree by six minutes. Someone who arrived at 10:04 on the fast clock may have arrived before 10:00 on the correct one.",
            "If the possible time ranges overlap, do not force an order. Use a shared event identifier or an independent record to narrow the uncertainty."),
           ("A camera is four minutes fast and shows 21:02. What is the reference time?", ("21:06", "21:02", "20:58"), 2,
            "Subtract the known four-minute lead. Keep the original reading alongside the correction."),
           ("Two corrected times overlap within their error margins. Which conclusion holds?", ("The events were simultaneous", "Their order is still uncertain", "The first listed row came first"), 1,
            "The data supports more than one possible sequence.")),
    Module("Analyst", "Triage a queue",
           lessons("cy-risk", "py-dict", "py-functions") + studio("dict") + ("The sign-in alert",),
           ("Group", "Assess", "Prioritize"),
           ("Prioritize potential harm, scope and urgency. Separate confidence in an observation from the impact if it is true.",
            "Twenty reports of a squeaky door may all describe one fault. One report of a blocked emergency exit deserves fast attention.",
            "Count unique affected services as well as raw events. A burst of retries can distort volume. Record assumptions and set a time to reassess."),
           ("What would best measure the breadth of a service incident?", ("Distinct affected services", "Total retries", "Number of messages in chat"), 0,
            "Retries can multiply a single issue. Distinct affected services give a clearer measure of breadth."),
           ("A serious report has low confidence. What is the best next move?", ("Close it", "Declare it confirmed", "Prioritize a quick independent check"), 2,
            "Potential impact warrants attention while the facts remain uncertain.")),
    Module("Engineer", "Prove a recovery",
           lessons("cy-crypto", "py-strings", "py-errors") + ("Backups and recovery", "A green backup report"),
           ("Target", "Restore", "Validate"),
           ("Recovery has two clocks. The recovery point objective sets the tolerable age of lost changes. The recovery time objective sets the target for service restoration.",
            "A gallery can reopen in an hour yet lose yesterday’s edits. Reopening quickly and recovering recent work answer different questions.",
            "Compare a verified restore point with the time of disruption. In a separate test copy, check required records and functionality before declaring recovery."),
           ("Work stopped at 18:00. A verified copy is from 17:20. The data-loss target is 30 minutes. Result?", ("Meets it by 10 minutes", "Misses it by 10 minutes", "Depends only on restart speed"), 1,
            "The 40-minute gap exceeds the allowed 30 minutes."),
           ("Which checks that restored content is usable?", ("Open representative records in an isolated restored copy", "Read the backup job label", "Count notification emails"), 0,
            "Test actual usability against a known expectation.")),
    Module("Specialist", "Design access boundaries",
           lessons("cy-web", "py-tests", "py-project") + studio("count") + ("The shared folder",),
           ("Identity", "Resource", "Decision"),
           ("Write access rules in terms of who can do what to which record. The service checks the full rule for each operation. Deny when required information is missing.",
            "A library card proves membership. It does not authorize picking up every other member’s reserved books.",
            "For every allowed example include a disallowed counterpart. Change the owner, action or scope in a fictional test fixture. Verify the expected decision and unchanged data."),
           ("Which pair checks the ownership boundary for private notes?", ("Two reads by the owner", "Two different browser themes", "Owner allowed and unrelated member denied"), 2,
            "The second case checks isolation while keeping the resource and operation fixed."),
           ("A service cannot determine which team owns a private record. What should happen?", ("Allow any signed-in member", "Deny until scope is known", "Let the layout decide"), 1,
            "Unknown scope cannot establish permission.")),
    Module("Expert", "Coordinate an incident",
           lessons("cy-incident") + ("Incident response", "Triage the outage"),
           ("Scope", "Stabilize", "Recheck"),
           ("Separate observed impact from suspected cause. Give each corrective action an owner, a success measure and a condition for stopping.",
            "When a theatre loses sound, an engineer can switch to a tested spare while a producer updates the audience. They share a time for the next check.",
            "Compare a small recovery trial with a stable baseline. Verify the user-visible outcome and check for side effects before widening the change."),
           ("A trial restores one service and doubles errors on another. What next?", ("Pause expansion and consult the stop criteria", "Roll out everywhere", "Declare recovery"), 0,
            "A local improvement can mask harm elsewhere. Reassess the total effect."),
           ("Which update distinguishes evidence from speculation?", ("It was definitely the patch", "Everything is broken", "Uploads fail for one group. Cause under review. Next update at 15:00."), 2,
            "Bound the impact, label uncertainty and set expectations.")),
    Module("Master", "Defend a conclusion", (),
           ("Claim", "Challenge", "Revise"),
           ("Build a defensible incident brief. Link each claim to evidence, mark confidence and name a test that could change your conclusion.",
            "Three papers repeat one witness. Despite three headlines you still have only one observation. A timestamped receipt could offer an independent check.",
            "Separate the immediate event, contributing conditions and unrelated signals. Assign a follow-up owner and define how a future exercise will verify improvement."),
           ("Two reports repeat the same uncertain source. What would most strengthen your conclusion?", ("Count each retelling as new evidence", "Check an independent record and state remaining uncertainty", "Remove conflicting observations"), 1,
            "Independent corroboration changes confidence. Repetition alone does not."),
           ("Which follow-up is verifiable?", ("The owner will repeat a timed recovery drill on Friday against a 20-minute target", "Be more careful", "Assume the incident cannot recur"), 0,
            "A named responsibility, date and observable target make learning measurable.")),
)
