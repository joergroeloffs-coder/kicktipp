"""Erstellt die taeglichen Tipp-Vorschlaege als Text fuer eine E-Mail.

Da der automatische Kicktipp-Login an Cloudflares Bot-Schutz scheitert,
wird hier NICHTS mehr bei Kicktipp eingetragen -- stattdessen werden die
anstehenden Spiele der 1. Bundesliga (naechste paar Tage) neu berechnet
und als einfache Liste ausgegeben, die der Nutzer selbst bei Kicktipp
eintraegt."""
from __future__ import annotations

import datetime as dt

from src.openliga import LEAGUES, get_season_matches, get_table, get_upcoming_matches
from src.predictor import predict_score
from src.teamnames import names_match

WITHIN_DAYS = 4
EMAIL_LEAGUES = ["bl1"]
# Teams ausserhalb der 1. Bundesliga, deren Spiele trotzdem in die Mail sollen.
EXTRA_TEAMS = ["Holstein Kiel", "FC St. Pauli"]


def _wanted(match) -> bool:
    if match.league in EMAIL_LEAGUES:
        return True
    return any(
        names_match(team, match.home_team) or names_match(team, match.away_team)
        for team in EXTRA_TEAMS
    )


def main() -> int:
    leagues = list(LEAGUES.keys())
    upcoming = [m for m in get_upcoming_matches(leagues, within_days=WITHIN_DAYS) if _wanted(m)]

    if not upcoming:
        print("Keine anstehenden Spiele in den naechsten "
              f"{WITHIN_DAYS} Tagen gefunden.")
        return 0

    all_matches_by_league = {league: get_season_matches(league) for league in leagues}
    table_by_league = {league: get_table(league) for league in leagues}

    for match in upcoming:
        all_matches = all_matches_by_league[match.league]
        table = table_by_league[match.league]
        home_goals, away_goals = predict_score(
            all_matches, match.home_team, match.away_team, match.kickoff, table=table
        )
        kickoff_local = match.kickoff.astimezone()
        print(
            f"{kickoff_local:%a %d.%m. %H:%M} | {LEAGUES[match.league]:14s} | "
            f"{match.home_team} {home_goals}:{away_goals} {match.away_team}"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
