# AEGIS AI · Academy preview

## First session

1. Choose **Personalize my plan** from Overview. Set your experience, coding comfort, interest, session length and preferred explanations. Your choices affect the pace, suggested order and field guide. You can skip this.
2. Choose **Start investigation** for the five-part Operation Midnight story, or **Open level** for the structured route. In a case, select evidence in the requested order, choose an interpretation and follow a lead. The lead changes the record you receive in the next chapter. Replay to take the other route.
3. In **Skill map**, explore any level. The padlock applies to its checkpoint. Pass each activity and the earlier checkpoints to unlock the next one. Use **Back to** after exercises to return to the level. Earlier passes still count in the same workspace.
4. Use **Quick quiz** to recall a skill, or **Ask mentor** to start from its field guide. Each starter works offline. Open-ended conversation needs an installed local Ollama model. Sharing the plan and review focus with a model is optional. Use invented examples only.
5. Check **My Progress** for earned badges and the completion record. Use **Settings & backup** before upgrades. End each session with **Quit AEGIS**.

## What counts

| Level | Applied skill | Field lab |
| --- | --- | --- |
| Rookie | Minimize shared information | The poster proof |
| Explorer | Verify an unusual request | The mysterious email |
| Apprentice | Trace a Python condition | The counter that lied |
| Guardian | Distinguish service and network problems | A silent kiosk |
| Investigator | Align clocks and records | The missing photograph |
| Analyst | Assess operational impact | Noise on the night shift |
| Engineer | Evaluate a recovery objective | The forgotten backup |
| Specialist | Check a fictional access policy | The borrowed badge |
| Expert | Plan a measured response | The unexplained outage |
| Master | Weigh independent evidence | Conflicting reports |

The rank names belong to this course. They do not certify job readiness. A checkpoint tests one application of a concept after its assigned work. The certificate records local completion of 24 lessons, 14 cases, 7 Python challenges, the network simulation, 10 field labs and 10 checkpoints. It has no external verifier. Studio checks expected output and selected executed constructs. These checks cannot prove a general solution.

Every unique course activity earns 10 XP, each field lab earns 25 and each checkpoint earns 40. The maximum is 1,110 XP. Daily questions and recall practice count toward the activity goal without increasing XP. Five minutes is a planning estimate per activity. There is no timer. The question rotates with the device date. A daily question and a quick quiz for the same skill count once on that date.

One missed day can bridge a streak once. A second gap starts a new streak. The review queue prioritizes topics with a mistake and schedules successful recalls at intervals of 1, 3, 7, 14 and then 30 days. Each missed activity has a direct retry link. Only passing that activity clears its link. A recall does not replace a failed course requirement.

The cases are fictional. No live systems are involved. For further reading on response and recovery, see [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final). The Reference Library contains additional sources.

## Windows packages

The unsigned Windows x64 installer offers a per-user installation and an optional Start menu shortcut. The portable ZIP runs after full extraction using **Start AEGIS.bat**. Both packages include Python and use the same separate preview data location as the 2.1 preview. The regular installation stays separate. Close other copies before starting. Windows may warn about unsigned software. Do not bypass security warnings. The source edition works with your own Python installation.

- The installer uses `%LOCALAPPDATA%\Programs\AEGIS Learning Studio\3.0.0-preview.1` and refuses an existing destination. To remove the app, close it and remove only that installation directory and its optional shortcut from the Start menu. Data and backups are separate.
- The preview uses `%LOCALAPPDATA%\AEGIS AI Preview\preview.sqlite3`. Back up in Settings. Close all AEGIS sessions before using **Restore preview backup.bat** or **Reset preview data.bat**. Both ask for confirmation. Review backups and any exported PDFs separately. Read [the data guide](../PRIVACY.md).
- No model comes with the installer. For optional conversation, use a trusted local Ollama installation. Review the [Ollama FAQ](https://docs.ollama.com/faq) for its local-only mode and retention settings.

## Build from source

On x64 Windows, use Python 3.11+ and the .NET Framework C# compiler. Get the 64-bit embedded archive from the [official CPython 3.14.11 files](https://www.python.org/downloads/release/python-31411/). The builder checks its SHA-256 before reading it. It packages a fixed list of app files, the unmodified runtime components, license and an adjusted module search path. Neither the runtime archive nor the compiled packages belong in Git.

```powershell
python -m unittest discover -s tests -v
node --check web/app.js
node --check web/journey.js
python -B packaging/windows.py C:\Downloads\python-3.14.11-embed-amd64.zip
```

The output goes to `dist`. Compare digests after transfer. A digest detects a changed file but does not authenticate its publisher. Sign and independently test installation before a public release.
