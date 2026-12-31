# Private beta 2 release review

- [x] Separate the distribution name relaycheck-cli from the unrelated relaycheck project.
- [x] Keep the CLI command relaycheck. Use a fresh environment to avoid entry point conflicts.
- [x] Keep package publication out of the CI workflow. CI artifacts are for invited testers.
- [ ] Confirm name availability and ownership immediately before publication. A registry 404 does not reserve a name.
- [ ] Confirm rights to all source and art. Proposed license for owner review is MIT. No license is granted by this checklist.
- [ ] Review Git authors, email addresses, branches, pilot notes, logs and artifacts before changing visibility.
- [ ] Confirm a private reporting channel. Replace any internal links in the public package description.
- [ ] Review dependency versions, action references and remaining scan findings before release.
- [ ] Recheck the wheel and source package from a clean virtual environment and inspect the rendered description on TestPyPI after separate approval.
- [ ] Get explicit owner authorization before publishing the repository, a package, a site or an announcement.

Use the latest successful main build. Verify its commit and download only its relaycheck-pilot artifact for Windows testers. Do not mix wheels and launchers from different beta builds.
