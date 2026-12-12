from datetime import date
from urllib.parse import urlencode

import dash
import dash_mantine_components as dmc
from dash_iconify import DashIconify

from center_stats import event_season, load_placements
from store import load_tournaments

dash.register_page(__name__, path="/hall_of_fame/2026_tournaments")

def load_tournament_data():
    """Load and organize tournament data for 2026"""
    tournaments = load_tournaments()
    placements, _ = load_placements(tournaments)

    # Create tournament_id lookup from tournaments
    tournament_by_name_date = {
        (t["name"], t["date"]): t["tournament_id"]
        for t in tournaments
    }

    # Filter placements for 2026
    placements_2026 = [p for p in placements if event_season(p) == 2026]

    # Group by tournament (event name and date)
    tournament_groups = {}
    for placement in placements_2026:
        key = (placement["event"], placement["date"])
        if key not in tournament_groups:
            tournament_id = tournament_by_name_date.get(key)
            tournament_groups[key] = {
                "event": placement["event"],
                "date": placement["date"],
                "tournament_id": tournament_id,
                "masters": [],
                "challengers": []
            }
        
        if placement["type"] == "MASTER":
            tournament_groups[key]["masters"].append(placement)
        else:  # CHALLENGER
            tournament_groups[key]["challengers"].append(placement)

    # Sort tournaments by date (oldest first)
    return sorted(tournament_groups.values(), key=lambda x: x["date"])

tournaments_data = load_tournament_data()


def medal_color(place):
    """Return color for medal positions"""
    if place == 1:
        return "#FFD700"  # Gold
    elif place == 2:
        return "#C0C0C0"  # Silver
    elif place == 3:
        return "#CD7F32"  # Bronze
    return "#b8c7d9"  # Gray


def placement_badge(place):
    """Create a medal badge for a placement"""
    icon = "tabler:trophy-filled"
    color = medal_color(place)
    return dmc.ThemeIcon(
        DashIconify(icon=icon, width=28),
        size="lg",
        radius="md",
        color=color if place <= 3 else "gray",
        variant="light",
    )


def placement_item(placement):
    """Create a single placement item with player names (clickable)"""
    place = placement.get("place", 0)
    players = placement.get("players", [])
    team_name = placement.get("team_name")
    
    player_elements = []
    for player in players:
        player_id = player.get("player_id")
        player_name = player.get("name")
        
        if player_id:
            player_elements.append(
                dmc.Anchor(
                    player_name,
                    href=f"/stats/player_profiles?{urlencode({'player': player_id})}",
                    size="sm",
                    fw=600,
                    c="#00ffff",
                    underline="hover",
                )
            )
        else:
            player_elements.append(
                dmc.Text(player_name, size="sm", fw=600, c="#f7efe2")
            )
    
    return dmc.Group(
        [
            placement_badge(place),
            dmc.Stack(
                [
                    dmc.Group(player_elements, gap=4, wrap="wrap") if len(player_elements) > 1 else player_elements[0] if player_elements else dmc.Text("Unknown", size="sm", c="#b8c7d9"),
                    dmc.Text(team_name, size="xs", c="#b8c7d9") if team_name else None,
                ],
                gap=2,
            ),
        ],
        gap="md",
        align="flex-start",
        style={"flex": 1},
    )


def tournament_box(tournament_info):
    """Create a compact tournament box with info on left, placements on right"""
    event_name = tournament_info["event"]
    event_date = tournament_info["date"]
    tournament_id = tournament_info.get("tournament_id")
    
    all_placements = tournament_info.get("masters", []) + tournament_info.get("challengers", [])
    all_placements_sorted = sorted(all_placements, key=lambda x: x.get("place", 999))
    
    # Build the tournament link
    if tournament_id:
        tournament_link = f"https://championshub.app/mesbg/events/{tournament_id}"
        tournament_name_element = dmc.Anchor(
            event_name,
            href=tournament_link,
            target="_blank",
            size="sm",
            fw=700,
            c="cyan",
            underline="hover",
            style={"flex": 1},
        )
    else:
        tournament_name_element = dmc.Text(
            event_name,
            size="sm",
            fw=700,
            c="cyan",
            style={"flex": 1},
        )
    
    # Tournament info section (left) - wider now
    tournament_info_section = dmc.Stack(
        [
            tournament_name_element,
            dmc.Text(event_date, size="xs", c="#b8c7d9"),
        ],
        gap=4,
        style={"flex": "0 0 280px"},
    )
    
    # Placements section (right)
    placements_section = dmc.Stack(
        [placement_item(p) for p in all_placements_sorted],
        gap="sm",
        style={"flex": 1},
    )
    
    return dmc.Box(
        dmc.Group(
            [tournament_info_section, placements_section],
            gap="lg",
            align="flex-start",
            style={"width": "100%"},
        ),
        p="lg",
        style={
            "backgroundColor": "rgba(0, 0, 0, 0.5)",
            "borderColor": "rgba(0, 158, 224, 0.4)",
            "borderWidth": "2px",
            "borderRadius": "var(--mantine-radius-md)",
            "boxShadow": "0 0 10px rgba(0, 158, 224, 0.1)",
        },
    )


def section_title(title):
    """Create a section title"""
    return dmc.Text(
        title,
        size="lg",
        fw=700,
        c="cyan",
        mt="lg",
        mb="md",
    )


# Organize tournaments by type
masters_by_event = {}
challengers_by_event = {}

for t in tournaments_data:
    key = (t["event"], t["date"])
    
    if t.get("masters"):
        masters_by_event[key] = {
            "event": t["event"],
            "date": t["date"],
            "tournament_id": t.get("tournament_id"),
            "masters": t["masters"],
            "challengers": [],
        }
    
    if t.get("challengers"):
        challengers_by_event[key] = {
            "event": t["event"],
            "date": t["date"],
            "tournament_id": t.get("tournament_id"),
            "masters": [],
            "challengers": t["challengers"],
        }


# Build layout
def build_layout():
    sections = []
    
    # Title
    sections.append(
        dmc.Text(
            "2026 Tournaments",
            className="ranking-title",
            style={"fontSize": "40px", "marginBottom": "20px"},
        )
    )
    
    # Masters section
    if masters_by_event:
        sections.append(section_title("🏆 Masters"))
        sections.append(
            dmc.SimpleGrid(
                [tournament_box(t) for t in sorted(masters_by_event.values(), key=lambda x: x["date"])],
                cols={"base": 1, "sm": 1, "md": 2},
                spacing="md",
            )
        )
    
    # Challengers section
    if challengers_by_event:
        sections.append(section_title("⚔️ Challengers"))
        sections.append(
            dmc.SimpleGrid(
                [tournament_box(t) for t in sorted(challengers_by_event.values(), key=lambda x: x["date"])],
                cols={"base": 1, "sm": 1, "md": 2},
                spacing="md",
            )
        )
    
    return sections


layout = dmc.Box(
    build_layout(),
    style={"padding": "40px"},
)
