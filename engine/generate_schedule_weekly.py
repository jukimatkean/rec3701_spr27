"""
REC3701: one game a week. Builds data/schedule.json as a PARTIAL round robin
that fits the 13 match Mondays:

- 25 teams, 13 rounds, every team plays exactly GAMES (12) games against 12
  different opponents, 6 at home and 6 away, and has exactly 1 bye.
- Built from 13 of the 25 rounds of the standard circle round robin (picked with
  the league's season_seed so the dropped games fall in different rounds). In those
  rounds 13 teams already have their one bye and 12 games; the other 12 teams
  have 13 games, so one game between two of those 12 teams is dropped for
  each pair (a perfect matching, spread over the rounds). That
  gives the 12 teams their single bye.
- Home/away: each team has an even number of games, so an Euler-circuit
  orientation gives every team exactly 6 home and 6 away.

Run once before Draft Day (re-running gives the same schedule).
Usage: python3 engine/generate_schedule_weekly.py
"""
import json
import os
import random
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(__file__))
from simulate import round_robin_schedule  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROUNDS = 13


def drop_matching(ids, full):
    """Teams with no bye in these rounds have 13 games; pair them up (a perfect
    matching over games they play each other) with at most one dropped game per
    round. Returns the set of dropped games, or None."""
    games = defaultdict(int)
    for rnd in full:
        for h, a in rnd:
            games[h] += 1
            games[a] += 1
    extra = sorted(t for t in ids if games[t] == len(full))
    edge_round = {frozenset(e): r for r, rnd in enumerate(full) for e in rnd}
    best = []

    def search(left, used):
        if best:
            return
        if not left:
            best.append(used)
            return
        t = left[0]
        for u in left[1:]:
            r = edge_round.get(frozenset((t, u)))
            if r is None or r in [x[0] for x in used]:
                continue
            search([x for x in left if x not in (t, u)], used + [(r, frozenset((t, u)))])
    search(extra, [])
    return {e for _, e in best[0]} if best else None


def main():
    with open(os.path.join(BASE, "data", "league_config.json")) as f:
        config = json.load(f)
    ids = [t["team_id"] for t in config["teams"]]
    n = len(ids)
    allr = round_robin_schedule(ids)
    rng = random.Random(config.get("season_seed", 1))
    drop = None
    for _ in range(5000):
        # 13 of the 25 round-robin rounds, kept in order
        full = [allr[i] for i in sorted(rng.sample(range(len(allr)), ROUNDS))]
        drop = drop_matching(ids, full)
        if drop:
            break
    if not drop:
        raise SystemExit("no fair schedule found")

    rounds = [[(h, a) for h, a in rnd if frozenset((h, a)) not in drop] for rnd in full]

    # Euler orientation: every team 6 home / 6 away
    adj = defaultdict(list)
    edges = []
    for r, rnd in enumerate(rounds):
        for h, a in rnd:
            k = len(edges)
            edges.append([h, a, r])
            adj[h].append(k)
            adj[a].append(k)
    used = [False] * len(edges)
    ptr = defaultdict(int)
    for start in ids:
        stack = [start]
        while stack:
            v = stack[-1]
            while ptr[v] < len(adj[v]) and used[adj[v][ptr[v]]]:
                ptr[v] += 1
            if ptr[v] == len(adj[v]):
                stack.pop()
                continue
            k = adj[v][ptr[v]]
            used[k] = True
            h, a, r = edges[k]
            w = a if h == v else h
            edges[k][0], edges[k][1] = v, w      # walk direction v -> w: v hosts
            stack.append(w)
    by_round = defaultdict(list)
    for h, a, r in edges:
        by_round[r].append({"home_id": h, "away_id": a})
    schedule = [{"round": r + 1, "fixtures": sorted(by_round[r], key=lambda x: min(x["home_id"], x["away_id"]))}
                for r in range(ROUNDS)]
    with open(os.path.join(BASE, "data", "schedule.json"), "w") as f:
        json.dump(schedule, f, indent=2)

    home = defaultdict(int)
    played = defaultdict(int)
    for rnd in schedule:
        for fx in rnd["fixtures"]:
            home[fx["home_id"]] += 1
            played[fx["home_id"]] += 1
            played[fx["away_id"]] += 1
    print(f"schedule.json OK: {ROUNDS} rounds, {n} teams, games per team {sorted(set(played.values()))}, "
          f"home games {sorted(set(home.values()))}, matches per round {[len(r['fixtures']) for r in schedule]}")


if __name__ == "__main__":
    main()
