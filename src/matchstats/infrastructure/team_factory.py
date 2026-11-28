"""Baut die Verfahren der Teamzuordnung (eine Stelle für Messung und Lauf).

Jede Funktion liefert (Instanz, Name); der Name ist Teil des Cache-Schlüssels von teams.json.
"""

from matchstats.application.ground_check import GroundCheck
from matchstats.application.team_classifier import TeamClassifier
from matchstats.domain.settings import Settings
from matchstats.infrastructure.color_team_classifier import ColorTeamClassifier
from matchstats.infrastructure.grass_ground_check import GrassGroundCheck


def build_team_classifier(settings: Settings) -> tuple[TeamClassifier, str]:
    return ColorTeamClassifier(settings), ColorTeamClassifier.NAME


def build_ground_check(settings: Settings) -> tuple[GroundCheck, str]:
    return GrassGroundCheck(settings), GrassGroundCheck.NAME
