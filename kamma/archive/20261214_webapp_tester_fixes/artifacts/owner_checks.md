# Owner checks (the agent cannot do these)

Start the local server: `cd <repo root> && just webapp`

1. Phone (same network, `http://<laptop-ip>:8080`). Confirms picks 1, 2, 4.
   - Tap the envelope: the Email updates form opens on the first tap. Tap again: the same tab is reused. Do NOT submit the form.
   - Tap the RSS icon: it opens one tab and a second tap reuses it.
   - Tap "?": the Velthuis help still shows.
   - All four tabs are visible, with the icons on a row above them. Check at 320px and 375px widths if you can.
   - Tap targets: tabs, "?", entry buttons and footer links feel big enough (pick 1). If not, say so and the minimum can go up.
2. GoldenDict. Confirms picks 1 and 3. Add `http://127.0.0.1:8080/gd?search=%GDWORD%` as a website source, look up "mettā".
   - Open "declension" on a long entry: it scrolls into view.
   - The entry buttons look as before (compact).
   - The result rows have the "►" link and it still works (pick 3).
3. Desktop browser. Confirms pick 1 (tabs 28px) and F2. Tab through the page in light and dark: a blue ring shows on the tabs, search box, buttons and links.
4. Pick 5 (tester folder in git): the tester folder was removed from the repo. Its reports and tests are in this thread's `artifacts/web-agent-testers/`. The ignore lines for `runs/`, `run/`, `report/` stay for the next run.
5. Pick 6: the home page has no contact link. To restore one, link `https://docs.dpdict.net/contact/`.
