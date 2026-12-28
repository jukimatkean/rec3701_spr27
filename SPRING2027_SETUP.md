# REC3701 Soccer Simulation: Spring 2027 setup

This repo is a clean copy of the SPM261 Spring 2027 league (au-sm/spm261-spring27, v2027.1.48). It has no student data.
Site: https://jukimatkean.github.io/rec3701_spr27/ (repo jukimatkean/rec3701_spr27).

It has 25 placeholder teams (one per student), a 550-player pool (450 drafted + 100 free agents, season_seed 20273701), and the phase set to pre-draft.
REC3701 meets on Mondays. Season Jan 19 - May 13, 2027.

## League format
- Live Draft: Mon Jan 25 in class (9-player equal starter pack + 9 live rounds on /draft/).
- One game a week: 13 rounds on Mondays, Feb 1 - May 3. Every team plays 12 games (6 home, 6 away) against 12 different opponents and has 1 bye. Built by `engine/generate_schedule_weekly.py` (not generate_schedule.py, which makes a full 25-round round robin).
- Spring break Mar 15-21: no match Mon Mar 15. Mon May 10: no match (final standings).
- Trade sessions: Owners' Meetings Mon Feb 15, Mar 8, Apr 5; sessions close before Rounds 4, 7 and 10.
- Playoff qualifiers: top 10. Performance-clause targets at Round 13: strict top 8, standard top 15, loose top 23.

## Before the first class
1. **New Google Sheet and Apps Script.** Create a new Sheet (never reuse the SPM261 or SPM495 Sheet). Extensions > Apps Script, paste in `backend.gs`, then Deploy > New deployment > Web app (Execute as Me, access Anyone).
2. **Web App URL.** Paste the /exec URL into `assets/config.js` and `engine/pull_submissions.py` (both now say PASTE_REC3701_WEB_APP_URL_HERE). Until then the site shows "League opens soon".
3. **Students.** Put each owner's name in `data/league_config.json`. Put owners and PINs in the Sheet's Teams tab. Don't type real PINs into this repo, because it is public.
4. **Script Properties:** ADMIN_PIN, GEMINI_API_KEY (AI Coach / Assistant), optional CLAUDE_API_KEY, ADMIN_KEY.
5. **GitHub (repo owner jukimatkean):** Settings > Pages > Deploy from a branch > main / (root). Add the repo secret ADMIN_KEY. The `schedule:` lines in `.github/workflows/auto-resolve.yml` stay off.

## The app: install, login and the instructor page (new for Spring 2027)

The site is now an installable web app (PWA). Students open
`https://jukimatkean.github.io/rec3701_spr27/team/`, pick their team, type their
4-digit PIN **once**, and stay signed in on that device until the end of the
semester. The device keeps only a random session token, never the PIN.
Every form then submits for the signed-in team automatically (the team and
PIN boxes are hidden). The old team + PIN boxes still work as a fallback
whenever a student is not signed in.

Until the real Web App URL is in `assets/config.js`, the app shows a calm
"League opens soon" screen instead of the login form.

### Switch it on (Google Apps Script)
1. Open the Sheet > Extensions > Apps Script. Replace ALL code with the current `backend.gs` and save.
2. Project Settings (gear icon) > Script Properties > Add script property:
   - `ADMIN_PIN` = a PIN only you know (for the instructor page). Never type it into this repo.
   - optional `SEMESTER_END` = e.g. `2027-05-15`. Student sign-ins expire at the end of that day
     (default: 2027-05-31).
   - keep `GEMINI_API_KEY` (AI Coach) as before.
3. Put each owner's real 4-digit PIN in the Sheet's **Teams** tab, column `pin`. Format that column as
   Plain text (Format > Number > Plain text) so PINs like 0427 keep the leading zero.
   A team with a blank PIN cannot sign in at all.
4. Deploy > Manage deployments > edit (pencil) > Version: **New version** > Deploy. The /exec URL stays
   the same. (First time only: Deploy > New deployment > Web app, Execute as **Me**, Who has access
   **Anyone**, then paste the URL into `assets/config.js` and `engine/pull_submissions.py`.)
5. The **Sessions** tab (token | team_id | created | expires | revoked) is created automatically on the
   first sign-in. Do not share it: the tokens in it are live sign-ins. Typing TRUE in `revoked` signs
   that device out (takes effect within 5 minutes).

### Security rules built in
- 5 wrong PINs for one team (login or any PIN form) lock that team for 15 minutes. Same for the admin PIN.
- Sessions are checked on the server for every submission; a token only works for its own team.
- The admin PIN lives only in Script Properties.

### Instructor page
**Any team as the instructor:** on the normal login page (`/team/`) or any team + PIN form, pick any team and type your `ADMIN_PIN` instead of the team PIN. You are then signed in as that team. Sign out to switch teams.

`https://jukimatkean.github.io/rec3701_spr27/admin/` (not linked in the menus). Sign in with `ADMIN_PIN`.
It shows every team's lineup status for a round, how many devices are signed in, lockouts, and lets you
reset a team's PIN (this also signs that team's devices out) or sign all students out.

### Lineup deadline countdown
My Team counts down to the next match day in `data/season_calendar.json` (`match_day_schedule`). The
deadline time is `lineup_deadline_time` in that file if you add it (24-hour local time, e.g. `"09:30"`);
without it the app uses 08:00 on match day. Set it to match the time you actually resolve rounds.

### Notifications
In-app alerts (bell) and phone/desktop notifications fire only while the app is open or comes back to
the foreground (it re-checks the data every 3 minutes). There is no push server, so nothing arrives
while the app is closed.

### When you change the shell
If you edit `assets/app.css`, `assets/app.js`, `assets/myteam.js` or `sw.js`, bump `APP_VERSION` in
`engine/site_nav.py` and `VERSION` in `sw.js` to the same new value, then regenerate the pages. That
replaces the installed app's cached copy on students' phones.


## Admin key for the data-export workflow
In Script Properties add `ADMIN_KEY` with a new random value. Add the same value as the repo secret `ADMIN_KEY` in GitHub (Settings > Secrets > Actions). It is no longer written in backend.gs.
