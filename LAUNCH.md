# RelayCheck v0.8.0 launch draft

You ran the tests. Your coding agent made one last edit. Which result can you still trust?

RelayCheck records a snapshot when a test command passes. Run
`relaycheck check` in the same Git worktree to see which files changed,
including edits you haven't committed. Run `relaycheck suggest` to trace a
changed Python, JavaScript or TypeScript file back to tests that import it.

The GitHub Action brings those suggestions to a job summary. It compares the
checked-out commit with a base commit and recommends the full suite when the
analysis is uncertain. Keep your regular CI tests running.

Try `python demo.py` from the [repository](https://github.com/youssef-ali-elfar/relaycheck)
with Git and Python 3.11+. The demo uses a temporary repository.

What change in your project would make you rerun the entire suite?
