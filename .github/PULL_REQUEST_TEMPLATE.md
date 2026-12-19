**Before:** what a user saw or ran into.

**After:** what they see now.

**Test:** the test that fails before this change and passes after it (`python -m unittest discover -s tests -v`).

- [ ] No personal paths, names or keys in the change (a test checks this too)
- [ ] Docs updated if a command or setting changed
- [ ] If `tools/make_animations.py` changed, the files in `docs/assets/` were regenerated
