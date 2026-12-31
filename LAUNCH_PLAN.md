# RelayCheck • First 100 genuine stars

**Private working draft.** Nothing is scheduled. Keep the repository and
pilot feedback private until the owner explicitly approves publication.
The first 100 stars are a target. The stronger signal is a developer
choosing to use RelayCheck again on a second change.

## Start with the private pilot

1. Invite ten consenting developers in two groups of five, including at least two
   who switch between coding agents. Give each the offline ZIP and its
   instructions without coaching them through the answer.
2. Ask for the optional RESULT line and one friction point. Keep responses
   private. Count invites, completions, correct answers and stated reuse
   separately. Report the median task time excluding installation.
3. If fewer than eight of ten finish correctly, fix the biggest source of
   confusion and repeat with new volunteers. Ask two willing participants
   to try a second change in a disposable project. Record actual reuse
   separately from intent. Pause for any false MATCH or privacy issue.

## Before changing visibility

- Get the owner's decision on licensing and permission to publish. Review
  the complete Git history, workflow logs, artifacts, issues and package
  metadata for secrets, private paths and pilot data.
- Check [CI](https://github.com/youssef-ali-elfar/relaycheck/actions)
  on the exact candidate. Rehearse the README from a clean checkout and
  record a short terminal demo with invented data. Show a passing run,
  an edit, the stale path and a suggested test. Include the full-suite
  fallback in the documentation.
- After approval and the visibility change, verify the
  [repository](https://github.com/youssef-ali-elfar/relaycheck) and
  [issues page](https://github.com/youssef-ali-elfar/relaycheck/issues)
  while signed out. Confirm the demo works without an account. Adapt the
  drafts below to the actual public revision before using any of them.

## Milestones and decisions

| Genuine stars | Next experiment | Evidence to collect |
| --- | --- | --- |
| 0–10 | Publish the GitHub introduction and one LinkedIn version with the demo after approval. | Three independent demo runs and the first confusing step. |
| 10–25 | Fix the most repeated complaint. Share a technical write-up in one relevant community that permits project posts. | Two reports from real repositories, including language and failure mode. |
| 25–50 | Document one reproducible limitation with a minimal example. Submit to Show HN once the demo is directly usable. | Three confirmed repeat users and one independently reproduced issue. |
| 50–100 | Publish a follow-up showing a fix and invite a small contribution with a test fixture. | Five confirmed repeat users, unresolved false matches and external contributions. |

At each milestone, record the date, total stars, net change, unique visitors,
unique cloners, referral sources and voluntary reports. Use
[GitHub traffic](https://github.com/youssef-ali-elfar/relaycheck/graphs/traffic)
for the same observation window each time. A clone does not prove use.
If visits grow without demo completions, improve setup before adding channels.
If suggestions miss a dependency, collect a sanitized example and investigate.

Use one LinkedIn language per audience. Check each community's current rules
before posting. Disclose authorship, answer questions in the original thread
and avoid mass messages, duplicate submissions, star exchanges, incentives
and requests for coordinated votes. Get approval for each external post.

## GitHub introduction draft

**RelayCheck beta • Does that passing result still apply?**

I built RelayCheck for the moment when one developer or coding agent hands
work to another. It compares the current Git worktree with a snapshot from
a successful command, including edits that haven't been committed.

With Git and Python 3.11+, run `python demo.py` from the
[checkout](https://github.com/youssef-ali-elfar/relaycheck). It uses a temporary
repository. Look at the difference between the last run and the current files.

A match cannot verify coverage or environment changes. If you find a
misleading result, please [share a minimal example](https://github.com/youssef-ali-elfar/relaycheck/issues/new)
with synthetic paths and no credentials.

## LinkedIn draft • English

Your tests pass. Then you change one line and hand the work to a coding
agent. The last result still looks green. Does it apply to the current files?

That gap is why I built RelayCheck. It records a snapshot after a successful
command. The next person can see which files changed and follow an import
path to a test worth running first.

Static imports miss some runtime dependencies. I still run the full suite in CI.

Try the temporary demo with `python demo.py` from the checkout.
What do you check before trusting another developer's test run?

https://github.com/youssef-ali-elfar/relaycheck

## LinkedIn draft • Egyptian Arabic

تخيّل إن التستات كلها عدّت، وبعدها عدّلت سطر وسلّمت الشغل لزميلك أو
لـ AI agent. إزاي يعرف إن آخر نتيجة لسه تنطبق على الكود اللي قدامه؟

عشان كده عملت RelayCheck. بعد ما الأمر ينجح، الأداة بتحفظ بصمة للملفات
عندك. لو عدّلت حاجة، بتوريك إيه اللي اتغيّر حتى لو لسه ما عملتش commit،
وبتقترح تبدأ بأنهي تست وبتوضّح علاقته بالملف اللي عدّلته.

الاقتراحات مبنية على الـ imports، فممكن تفوّت حاجات بتحصل وقت التشغيل.
عشان كده لسه بشغّل كل التستات في الـ CI.

لو عندك Git وPython 3.11 أو أحدث، نزّل الريبو وشغّل `python demo.py`.
التجربة بتشتغل في ريبو مؤقت. إيه أول حاجة بتراجعها لما تستلم شغل من حد؟

https://github.com/youssef-ali-elfar/relaycheck

## Reddit draft

**Title** — How do you catch stale local test results between coding sessions?

I built [RelayCheck](https://github.com/youssef-ali-elfar/relaycheck) to
explore a small problem. A commit SHA stays the same when someone edits a
file locally after the tests pass. My CLI hashes tracked and nonignored
untracked files before and after a command. A later check lists changed paths.

Reading the whole worktree costs time. Ignored files and environment changes
are outside the comparison. I would like feedback on that tradeoff, especially
from people working in large repositories. What would you want measured
before using this in your workflow?

The checkout includes a disposable demo. Run `python demo.py` with Git and
Python 3.11+.

## Show HN draft

**Title** — Show HN: RelayCheck – See what changed since your local tests passed

**URL** — https://github.com/youssef-ali-elfar/relaycheck

**First comment** — I built this for handoffs in a shared Git worktree.
Run `python demo.py` from the checkout with Git and Python 3.11+. It creates a
temporary repository and shows how a passing result can become stale.

RelayCheck compares file hashes and keeps separate baselines for named
suites. It also traces static imports in Python, JavaScript and TypeScript
to suggest tests. A match says nothing about coverage or changes to the
environment. I'm interested in cases where a dependency is invisible to
static imports and the tool should recommend the full suite.
