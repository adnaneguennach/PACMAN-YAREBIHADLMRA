# Risk analysis

| Risk | Impact | Likelihood | Mitigation | Status |
|------|--------|------------|------------|--------|
| The maze generator fails or returns unusable data | A level cannot start | Low | Errors are caught by the main loop and printed without a traceback | Partly handled |
| Faulty or missing config file | Crash during the defense (the config is changed then) | High | Validation with defaults for a missing file; clamping of invalid values still to do | Open |
| Corrupt or unwritable highscore file | Crash at the end of a game | Medium | Corrupt files give an empty table; write errors are not caught yet | Open |
| Missing asset files | Crash while drawing | Medium | All assets are checked at startup | Handled |
| Maze larger than the screen | Level cannot be shown | Medium | Clear message; the default levels need a screen of about 1880x1000 px | Accepted (big screen) |
| Code not understood by every member | Failed defense | Medium | Peer review and walkthroughs of each module | Ongoing |
| Packaging differs per OS | Build not working on the reviewer's machine | Medium | PyInstaller spec at the root, `make package`; build on each OS | Open |
| Late discovery of subject requirements | Rework | Medium | Full review of the subject against the code | Done 2026-12-17 |
