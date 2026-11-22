UPLOAD TO BRANCH feature/mentor-rag (check the branch name first)

1. Everything in this folder EXCEPT the "pages" folder goes in the repo ROOT (next to app.py).
   Replace files when GitHub asks.
2. pages/2_Adulto.py goes inside the repo's "pages" folder.
3. Do NOT upload mentor_core.py or test_mentor_core.py (your own work).
4. Reboot the dev app, hard-refresh. You should see a new "Basics" tab (last tab).
5. In Codespace:  git pull   then   python -m pytest -q --ignore=test_mentor_core.py
   Expect: 271 passed.   Then:  python evaluate_family.py
