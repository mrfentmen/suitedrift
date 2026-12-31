# Private pilot facilitator guide

Recruit ten developers who already use coding assistants. Aim for five
who switch assistants and five who primarily use one. Do not publish the
repository or grant source access. Share only the relaycheck-pilot ZIP
with approved participants. It includes the Python package source in the wheel.
Keep this guide and all responses private.

## Invitation draft

Would you try a short offline test of RelayCheck? You will inspect a small
sample project after a teammate hands it over. Git and Python 3.11+ are
required. No account, real code or API key is needed. Nothing is uploaded.
You can stop at any time. If you choose, send the RESULT line and one thing
that slowed you down privately.

## Procedure

1. Record invitation, start and installation failure counts separately.
2. Use only the first attempt per participant. Do not coach or reveal answers.
3. Ask for optional feedback after the task. Record dropouts, missing replies
   and any help separately. The timer excludes installation and the reuse question.
4. Paste only voluntarily shared RESULT lines into a local file outside Git.
   Run Get-Content results.txt | python tools/pilot_summary.py in PowerShell
   or python tools/pilot_summary.py < results.txt on Linux or macOS.
   The script cannot identify duplicate people. Never mix automated runs into responses.

## Proposed decision rule

After ten first attempts, look for eight unaided correct answers, a median
of at most 120 seconds among correct answers, and six willing to try it again.
Treat missing answers as unknown and report the denominator. Investigate
installation failures before expanding. These thresholds are planning choices.
This exercise measures guided comprehension, not adoption or time saved.
If it goes well, follow up one week later to ask who actually reused it.
