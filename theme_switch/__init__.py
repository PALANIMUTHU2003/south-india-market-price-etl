
import streamlit.components.v1 as components
from pathlib import Path

_component = components.declare_component(
    "cabbage_theme_switch",
    path=str(Path(__file__).parent / "frontend"),
)

def theme_switch(value=False, key=None):
    return _component(
        value=bool(value),
        key=key,
        default=bool(value),
    )
