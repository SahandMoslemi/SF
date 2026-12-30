from .farmer import Boy, Girl
from .sheep import Lamb, Sheep
from .chicken import Chick, SpaceChicken

CHARACTERS = {c.name: c for c in (Boy, Girl, Sheep, Lamb, SpaceChicken, Chick)}
