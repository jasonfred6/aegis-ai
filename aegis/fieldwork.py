"""Ten fictional simulations. No addresses, external files or real targets."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Lab:
    area: str
    title: str
    story: str
    task: str
    cards: tuple
    picks: tuple
    options: tuple
    answer: int
    hint: str
    debrief: str
    ordered: bool = False


LABS = (
    Lab("Privacy", "The poster proof",
        "Mira needs to check the date and venue on a public exhibition poster. The designer sent the entire production sheet.",
        "Build the smallest useful proof. Pick two fields to keep.",
        ("Artist’s personal mobile", "Opening · Friday 19:00", "Staff shift list", "Venue · North Gallery"),
        (1, 3), ("Share only the verified crop", "Attach the editable production sheet", "Post the full sheet in a group"),
        0, "Which two details did Mira actually ask for?",
        "The crop answers both questions. Check the exported result for hidden layers or comments before sharing."),
    Lab("Inbox", "The mysterious email",
        "23:04 · North Gallery. It is opening night tomorrow. Mira gets a message apparently from Jo asking her to move the archive before midnight. Jo is on the night shift.",
        "Which two observations make independent confirmation particularly important?",
        ("The sign-off says Jo", "The reply address differs from the staff directory", "The request skips the usual review", "The gallery logo looks familiar"),
        (1, 2), ("Approve it because the logo matches", "Check with Jo through the staff directory", "Ask the same mailbox to confirm"),
        1, "Separate decoration from the destination and the process.",
        "Jo confirms the move was never requested. Mira reports the message. While they talk, a photograph disappears from the gallery display. Is it connected?"),
    Lab("Python", "The counter that lied",
        "Jo’s display says three photos need review. Trace this rule on paper. The starting count is zero.\n\nfor score in [7, 8, 5, 9]:\n    if score >= 8:\n        count = count + 1",
        "Select the two iterations that actually change the count.",
        ("Pass 1 · score 7", "Pass 2 · score 8", "Pass 3 · score 5", "Pass 4 · score 9"),
        (1, 3), ("The final count is 4", "The final count is 1", "The final count is 2"),
        2, "Equality passes the condition. Keep a running total after each row.",
        "The totals are 0, 1, 1, 2. The code and display disagree. Check whether they used the same input before blaming either."),
    Lab("Systems", "A silent kiosk",
        "A kiosk cannot show the programme. The technician needs the chain of events for one fresh request. The ticket also includes yesterday’s cached result.",
        "Rebuild the fresh request in order. Leave out the stale record.",
        ("09:03:05 · Service returns maintenance notice", "Yesterday · Local preview opened", "09:03:01 · Name mapped to an address", "09:03:03 · Connection established"),
        (2, 3, 0), ("The name lookup failed", "The service responded with a maintenance notice", "The entire building is offline"),
        1, "Start at the earliest event from today. A message from the destination means the request got that far.",
        "Address lookup and connection succeeded. The notice explains the visible symptom. The reason for maintenance still needs confirmation.", True),
    Lab("Forensics", "The missing photograph",
        "23:16 · The frame is blank. The wall display runs five minutes fast. The archive and catalogue use gallery time. Mira needs a single timeline for photo 17.",
        "Select three events for photo 17 in corrected time order.",
        ("Display 23:17 · Frame 17 goes blank", "Archive 23:09 · Photo 17 read successfully", "Catalogue 23:11 · Photo 17 hidden from public view", "Archive 23:08 · Photo 71 renamed"),
        (1, 2, 0), ("The photo was certainly erased", "Jo deleted it", "Visibility changed before the frame went blank"),
        2, "Subtract five minutes from the display time. Check both digits of the photo number.",
        "The blank frame occurred at 23:12. The catalogue change came first. Mira finds an old label on the photo. It reads ‘hold for review’."),
    Lab("SOC", "Noise on the night shift",
        "A security operations centre (SOC) receives 42 alerts. The gallery has a small night team. Review the two signals with the strongest evidence of current user impact.",
        "Select two signals that directly show service disruption.",
        ("Thirty retries succeeded on a test kiosk", "Ticket desks cannot issue passes", "A training screen has an old logo", "Two entrances report blocked queues"),
        (1, 3), ("Prioritize ticket access and check the scope", "Handle the loudest alert first", "Announce a confirmed breach"),
        0, "An alert counter and an affected person measure different things.",
        "The desks and entrances corroborate a disruption. They do not establish its cause. Assign an owner to check access and an update time for staff."),
    Lab("Recovery", "The forgotten backup",
        "23:24 · Jo finds a recovery drive. The catalogue was frozen at 23:20. A usable copy must be no more than 15 minutes old at the freeze and contain the photo index.",
        "Choose the two records that together verify one eligible copy.",
        ("Blue · Copy made at 23:10", "Gold · Copy made at 23:00", "Gold · Index opens in test restore", "Blue · Index opens with photo 17 in test restore"),
        (0, 3), ("Replace the live catalogue now", "Keep Blue isolated for comparison", "Trust Gold because its job ran first"),
        1, "Match labels across records. The oldest acceptable time is 23:05.",
        "Blue is ten minutes old and testable. Its index shows photo 17 was already flagged for review. Now all the public screens have gone dark."),
    Lab("Cloud access", "The borrowed badge",
        "A hosted gallery has separate workspaces for North and South. A North reviewer may view North drafts only. The service denies requests with unknown scope.",
        "Choose both rows that violate the stated policy.",
        ("North reviewer · view North · allowed", "North reviewer · edit North · allowed", "North reviewer · view South · allowed", "No team · view South · denied"),
        (1, 2), ("Grant every reviewer edit access", "Remove the team field", "Require the right action and matching team for every decision"),
        2, "Check the verb and the team separately. Both must match.",
        "One decision grants an extra action. Another crosses a workspace boundary. Keep both as regression tests alongside an allowed view and an unknown-team denial."),
    Lab("Response", "The unexplained outage",
        "23:32 · After a display update all six screens are blank. The archive remains available. Mira has an approved, reversible fallback for one screen.",
        "Order the three response steps. Exclude the action that would erase useful history.",
        ("Check a real slide and compare error counts", "Clear all previous records", "Record the affected screens and current version", "Apply the approved fallback to one screen"),
        (2, 3, 0), ("Expand only after the trial meets its safety checks", "Change all screens immediately", "Tell everyone the archive is gone"),
        0, "Capture baseline, make a bounded change, then measure the outcome.",
        "The trial succeeds and the team follows its recovery plan. Five photos return, but number 17 stays hidden. Jo’s report blames the email. Mira disagrees.", True),
    Lab("Case review", "Conflicting reports",
        "23:52 · The team must brief the curator. Jo sees one coordinated incident. Mira suspects independent events. Find the strongest support for distinct reasons behind the missing photo and the wider outage.",
        "Choose two independent observations that explain the different symptoms.",
        ("A headline repeats Jo’s theory", "A curator’s signed review note matches the hold on photo 17", "A second post quotes the headline", "In rehearsal the new display version fails with an unrelated sample album"),
        (1, 3), ("Claim the message caused every failure", "Report separate supported explanations and leave the email link unproven", "Dismiss the email as harmless"),
        1, "Trace each claim back to its original source. A quote of a quote adds no independent observation.",
        "00:00 · The screens light up. Photo 17 stays private pending review. The display team owns a repeat rehearsal before the next update. Mira follows up on the message separately. You protected the opening without inventing a culprit."),
)

EPISODES = (1, 4, 6, 8, 9)
# Either lead is safe. Each produces a different record in the following episode.
LEADS = {
    1: (("Follow Mira’s catalogue trail", "Mira sends a catalogue export. The hold was applied to item 17, not item 71."),
        ("Follow Jo’s display trail", "Jo compares the wall clock with the reference clock. The display is five minutes ahead.")),
    4: (("Ask Jo to check timing", "Jo marks the cutoff in the log. Only copies from 23:05 onwards qualify."),
        ("Ask Mira to check contents", "Mira finds a restore note confirming that Blue contains a readable index for photo 17.")),
    6: (("Assign a screen observer", "Jo has marked a known good slide for a before-and-after comparison."),
        ("Assign an archive observer", "Mira confirms the archive stayed available throughout the display failure.")),
    8: (("Interview the curator", "Mira finds the original review note. The curator put 17 on hold for a permissions check."),
        ("Revisit the rehearsal", "Jo finds an earlier display failure with an album that never contained photo 17.")),
}
