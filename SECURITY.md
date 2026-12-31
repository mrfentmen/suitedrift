# Security reporting

## Report privately

If GitHub private vulnerability reporting is enabled, open this repository's **Security** tab and choose **Report a vulnerability**. Otherwise, contact the repository owner, **youssef-ali-elfar**, privately through your existing trusted channel. If you have no direct channel, ask the person who invited you to arrange a private introduction without including technical details.

Keep the report private. Avoid issues, pull requests, discussions, public posts, and public file uploads. Coordinate any disclosure with the owner.

## What helps investigation

- RelayCheck version or commit, operating system, Python and Git versions, and the affected interface.
- Expected behavior, observed impact, and minimal reproduction steps in a disposable repository with synthetic data.
- Redacted output only. Omit secrets, personal data, real project paths, command arguments containing sensitive values, and private source files.

If a credential was exposed, revoke or rotate it through its provider. Never send the credential with the report.

## Trust boundaries

`relaycheck run` executes the command you supply from the Git root with your permissions. Review the checkout and command first. Local records can contain paths, file fingerprints, timestamps, and command metadata. Anyone who can modify those records can affect the displayed result.

Treat filenames and tool output as untrusted data. Review what your MCP client forwards to external services and what CI summaries expose to repository readers. A matching snapshot cannot establish test coverage or authenticate a run. Keep independent CI checks enabled.

## History scan

The two entries in .gitleaksignore are exact historical fingerprints of the
same synthetic privacy-test string in tools/pilot_test.py, before and after
squash. It was never a credential. Do not ignore that file or rule globally.
Review new findings individually. Automated scanning cannot establish that
every sensitive detail has been removed.
