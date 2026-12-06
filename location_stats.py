from datetime import date

from download_data import SEASON_2027_START, START_DATE


LOCATION_EVENT_COUNTS = {
    "Warszawa": 16,
    "Wrocław": 15,
    "Bielsko-Biała": 16,
    "Kraków": 15,
    "Poznań": 13,
    "Trójmiasto": 13,
    "Rzeszów": 13,
    "Katowice": 13,
    "Łódź": 11,
    "Kielce": 10,
    "Bydgoszcz": 11,
    "ONLINE": 8,
    "Białystok": 3,
    "Rybnik": 4,
    "Lublin": 5,
    "Szczecin": 2,
}

LOCATION_CITY_GROUPS = {
    "Warszawa": ("Warszawa", "Legionowo", "Piaseczno", "Pruszków", "Płock"),
    "Wrocław": ("Wrocław", "Jelenia Góra"),
    "Bielsko-Biała": ("Bielsko-biała", "Kozy", "Pszczyna", "Żywiec"),
    "Kraków": ("Kraków", "Nowy Sącz", "Wieliczka"),
    "Poznań": (
        "Poznań", "Budzyń", "Gniezno", "Gorzów Wielkopolski",
        "Zielona Góra", "Świebodzin", "Złotów",
    ),
    "Trójmiasto": ("Trójmiasto", "Gdańsk", "Gdynia", "Koszalin", "Olsztyn", "Ostróda", "Rumia"),
    "Rzeszów": ("Rzeszów", "Dębica", "Tarnów"),
    "Katowice": (
        "Katowice", "Chorzów", "Częstochowa", "Gliwice",
        "Jastrzębie-Zdrój", "Sosnowiec", "Tychy", "Zabrze",
    ),
    "Łódź": ("Łódź",),
    "Kielce": ("Kielce",),
    "Bydgoszcz": ("Bydgoszcz", "Grudziądz", "Toruń"),
    "ONLINE": ("ONLINE",),
    "Białystok": ("Białystok", "Ełk"),
    "Rybnik": ("Rybnik", "Zawadzkie"),
    "Lublin": ("Lublin", "Chełm", "Puławy", "Świdnik"),
    "Szczecin": ("Szczecin",),
}

CITY_TO_LOCATION = {
    city.casefold(): location
    for location, cities in LOCATION_CITY_GROUPS.items()
    for city in cities
}


def build_location_player_counts(tournaments):
    players_by_location = {location: set() for location in LOCATION_EVENT_COUNTS}
    for tournament in tournaments:
        tournament_date = date.fromisoformat(tournament["date"])
        if not START_DATE <= tournament_date < SEASON_2027_START:
            continue

        city = (tournament.get("city") or {}).get("name") or ""
        location = CITY_TO_LOCATION.get(city.strip().casefold())
        if location is None:
            raise ValueError(
                f"2026 season tournament {tournament.get('tournament_id')} "
                f"has no map location for city {city!r}"
            )

        if tournament.get("tournament_type") in {"LOKAL", "ONLINE"}:
            players_by_location[location].update(tournament.get("player_ids") or [])

    return {location: len(player_ids) for location, player_ids in players_by_location.items()}
