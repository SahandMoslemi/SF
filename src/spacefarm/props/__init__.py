from .base import Prop
from . import crops, icons, land, sky, structures                  # noqa: F401  (importing registers the classes)

ICONS = {c.name: c for c in icons.Icon.all_kinds()}
PROPS = {c.name: c for c in Prop.all_kinds() if c.name not in ICONS}
