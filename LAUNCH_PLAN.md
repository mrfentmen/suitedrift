# SuiteDrift community feedback

[Beta 3](https://github.com/youssef-ali-elfar/suitedrift/releases/tag/v0.9.0b3) is available under MIT. [Watch the walkthrough](https://youssef-ali-elfar.github.io/suitedrift/#video) or [run the demo](README.md#run-the-demo).

## Try a second change

1. In a disposable Git project, run a passing suite through SuiteDrift.
2. Edit an imported source file without committing. Run `suitedrift check` and `suitedrift suggest`.
3. Compare the suggested tests with the ones you expected. Run the full suite to check for missed failures.
4. Repeat with a config file or a dynamically loaded dependency. Did the recommendation change?

## What to report

[Open an issue](https://github.com/youssef-ali-elfar/suitedrift/issues) with a minimal synthetic example, operating system, language, expected result and actual result. Mention whether the tool helped you decide what to run on the second change.

If an in-scope file changed and you saw MATCH, include the smallest reproduction you can share. Remove private paths, source code and credentials. Follow [the security policy](SECURITY.md) for sensitive reports.
