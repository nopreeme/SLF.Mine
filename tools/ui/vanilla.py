"""Vendored from MCGUI Maker (github.com/nopreeme/MCGUI-Maker, mcgui_maker/config.py, trimmed).
Copied so SLF.Mine needs no extra dependency; edit freely here.
"""
from __future__ import annotations

from dataclasses import dataclass

# ---------------------------------------------------------------------------
# GUI sprite scaling (texture .png.mcmeta "gui.scaling" block)
# ---------------------------------------------------------------------------
def nine_slice(width: int, height: int, border: int) -> dict:
    """Vanilla-style nine-slice scaling block for a GUI sprite."""
    return {"type": "nine_slice", "width": width, "height": height, "border": border}


def build_gui_mcmeta(scaling: dict) -> dict:
    return {"gui": {"scaling": scaling}}


# ---------------------------------------------------------------------------
# Container screen layouts (vanilla UI coordinates, in texture pixels)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Label:
    text: str
    x: int
    y: int
    centered: bool = False   # centered horizontally in the region (x ignored)


@dataclass(frozen=True)
class ContainerLayout:
    region: tuple[int, int]                      # used area (w, h) at top-left
    slots: tuple[tuple[int, int], ...]           # 18x18 slot frames (top-left)
    big_slots: tuple[tuple[int, int], ...] = ()  # 26x26 result-slot frames
    labels: tuple[Label, ...] = ()               # where the game draws titles
    dark_boxes: tuple[tuple[int, int, int, int], ...] = ()  # e.g. player model box
    arrows: tuple[tuple[int, int], ...] = ()     # empty progress arrow (22x15)
    flames: tuple[tuple[int, int], ...] = ()     # empty fuel flame (14x14)


def _grid(x: int, y: int, cols: int, rows: int) -> tuple[tuple[int, int], ...]:
    return tuple((x + c * 18, y + r * 18) for r in range(rows) for c in range(cols))


def _player_inv(top: int) -> tuple[tuple[int, int], ...]:
    """3x9 main inventory starting at y=top, hotbar row 58 px below."""
    return _grid(7, top, 9, 3) + _grid(7, top + 58, 9, 1)


CONTAINER_LAYOUTS: dict[str, ContainerLayout] = {
    "inventory": ContainerLayout(
        region=(176, 166),
        slots=_grid(7, 7, 1, 4) + ((76, 61),) + _grid(97, 17, 2, 2) + ((153, 27),)
        + _player_inv(83),
        labels=(Label("Crafting", 97, 6),),
        dark_boxes=((25, 7, 52, 72),),
        arrows=((134, 28),),
    ),
    "generic_54": ContainerLayout(
        # Top part (title + 6 rows) is rows*18+17 px; the game draws the
        # inventory part from texture y=126, so the inventory starts at 139.
        region=(176, 222),
        slots=_grid(7, 17, 9, 6) + _player_inv(139),
        labels=(Label("Large Chest", 8, 6), Label("Inventory", 8, 128)),
    ),
    "crafting_table": ContainerLayout(
        region=(176, 166),
        slots=_grid(29, 16, 3, 3) + _player_inv(83),
        big_slots=((119, 30),),
        labels=(Label("Crafting", 29, 6), Label("Inventory", 8, 72)),
        arrows=((90, 35),),
    ),
    "furnace": ContainerLayout(
        region=(176, 166),
        slots=((55, 16), (55, 52)) + _player_inv(83),
        big_slots=((111, 30),),
        labels=(Label("Furnace", 0, 6, centered=True), Label("Inventory", 8, 72)),
        arrows=((79, 34),),
        flames=((56, 36),),
    ),
    "dispenser": ContainerLayout(
        region=(176, 166),
        slots=_grid(61, 16, 3, 3) + _player_inv(83),
        labels=(Label("Dispenser", 0, 6, centered=True), Label("Inventory", 8, 72)),
    ),
    "hopper": ContainerLayout(
        region=(176, 133),
        slots=_grid(43, 19, 5, 1) + _player_inv(50),
        labels=(Label("Hopper", 8, 6), Label("Inventory", 8, 39)),
    ),
    "shulker_box": ContainerLayout(
        region=(176, 166),
        slots=_grid(7, 17, 9, 3) + _player_inv(83),
        labels=(Label("Shulker Box", 8, 6), Label("Inventory", 8, 72)),
    ),
}


# ---------------------------------------------------------------------------
# Texture catalog
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class TextureSpec:
    key: str                     # path under assets/minecraft/textures, no ".png"
    label: str
    category: str
    size: tuple[int, int]        # vanilla dimensions in pixels
    art: str                     # placeholder generator id (placeholder_art.py)
    # "multiple": exact size or an integer multiple (HD); "any": any size.
    size_rule: str = "multiple"
    scaling: dict | None = None  # gui.scaling written to <png>.mcmeta
    layout: str | None = None    # CONTAINER_LAYOUTS key for container screens
    note: str = ""

    @property
    def pack_path(self) -> str:
        return f"{TEXTURES_ROOT}/{self.key}.png"

    @property
    def is_container(self) -> bool:
        return self.layout is not None


S = "gui/sprites"
_BTN = nine_slice(200, 20, 3)

TEXTURE_SPECS: tuple[TextureSpec, ...] = (
    # --- HUD -------------------------------------------------------------
    TextureSpec(f"{S}/hud/hotbar", "Hotbar", "HUD", (182, 22), "hotbar"),
    TextureSpec(f"{S}/hud/hotbar_selection", "Hotbar selection", "HUD", (24, 23), "hotbar_selection"),
    TextureSpec(f"{S}/hud/hotbar_offhand_left", "Offhand slot (left)", "HUD", (29, 24), "offhand_left"),
    TextureSpec(f"{S}/hud/hotbar_offhand_right", "Offhand slot (right)", "HUD", (29, 24), "offhand_right"),
    TextureSpec(f"{S}/hud/crosshair", "Crosshair", "HUD", (15, 15), "crosshair",
                note="The game draws the crosshair with an inverting blend, so colors shift in-game."),
    TextureSpec(f"{S}/hud/experience_bar_background", "XP bar background", "HUD", (182, 5), "xp_bg"),
    TextureSpec(f"{S}/hud/experience_bar_progress", "XP bar progress", "HUD", (182, 5), "xp_fill"),
    TextureSpec(f"{S}/hud/heart/container", "Heart container", "HUD", (9, 9), "heart_container"),
    TextureSpec(f"{S}/hud/heart/full", "Heart (full)", "HUD", (9, 9), "heart_full"),
    TextureSpec(f"{S}/hud/food_empty", "Food (empty)", "HUD", (9, 9), "food_empty"),
    TextureSpec(f"{S}/hud/food_full", "Food (full)", "HUD", (9, 9), "food_full"),
    # --- Widgets ---------------------------------------------------------
    TextureSpec(f"{S}/widget/button", "Button", "Widgets", (200, 20), "button", scaling=_BTN),
    TextureSpec(f"{S}/widget/button_highlighted", "Button (hover)", "Widgets", (200, 20), "button_hover", scaling=_BTN),
    TextureSpec(f"{S}/widget/button_disabled", "Button (disabled)", "Widgets", (200, 20), "button_disabled", scaling=_BTN),
    TextureSpec(f"{S}/widget/text_field", "Text field", "Widgets", (200, 20), "text_field",
                scaling=nine_slice(200, 20, 1)),
    TextureSpec(f"{S}/widget/text_field_highlighted", "Text field (focused)", "Widgets", (200, 20),
                "text_field_hover", scaling=nine_slice(200, 20, 1)),
    TextureSpec(f"{S}/widget/slider", "Slider track", "Widgets", (200, 20), "slider", scaling=_BTN),
    TextureSpec(f"{S}/widget/slider_highlighted", "Slider track (hover)", "Widgets", (200, 20),
                "slider_hover", scaling=_BTN),
    TextureSpec(f"{S}/widget/slider_handle", "Slider handle", "Widgets", (8, 20), "slider_handle"),
    TextureSpec(f"{S}/widget/slider_handle_highlighted", "Slider handle (hover)", "Widgets", (8, 20),
                "slider_handle_hover"),
    TextureSpec(f"{S}/widget/checkbox", "Checkbox", "Widgets", (17, 17), "checkbox"),
    TextureSpec(f"{S}/widget/checkbox_selected", "Checkbox (checked)", "Widgets", (17, 17), "checkbox_selected"),
    # --- Container screens (256x256 sheets; only the top-left region is used)
    TextureSpec("gui/container/inventory", "Player inventory", "Containers", (256, 256), "container", layout="inventory"),
    TextureSpec("gui/container/generic_54", "Chest (all sizes)", "Containers", (256, 256), "container", layout="generic_54",
                note="Used for every chest size: rows are cropped from the top part, inventory drawn from y=126."),
    TextureSpec("gui/container/crafting_table", "Crafting table", "Containers", (256, 256), "container", layout="crafting_table"),
    TextureSpec("gui/container/furnace", "Furnace", "Containers", (256, 256), "container", layout="furnace"),
    TextureSpec("gui/container/dispenser", "Dispenser / dropper", "Containers", (256, 256), "container", layout="dispenser"),
    TextureSpec("gui/container/hopper", "Hopper", "Containers", (256, 256), "container", layout="hopper"),
    TextureSpec("gui/container/shulker_box", "Shulker box", "Containers", (256, 256), "container", layout="shulker_box"),
    # --- Screen backgrounds (tiled) ---------------------------------------
    TextureSpec("gui/menu_background", "Menu background", "Backgrounds", (32, 32), "menu_bg", size_rule="any"),
    TextureSpec("gui/inworld_menu_background", "In-world menu background", "Backgrounds", (32, 32),
                "inworld_menu_bg", size_rule="any"),
)


TEXTURES_ROOT = "assets/minecraft/textures"
SPECS_BY_KEY = {s.key: s for s in TEXTURE_SPECS}
BOSS_BAR_SPRITE_SIZE = (182, 5)
BOSS_BAR_COLORS = ("pink", "blue", "red", "green", "yellow", "purple", "white")
BOSS_BAR_NOTCHES = (6, 10, 12, 20)

# HUD glyph metrics (a glyph is drawn 7 - ascent px below the text y; it advances by width + 1)
HUD_TEXT_CELL = (7, 9)        # outlined pixel font cell (5x7 letters + 1 px outline)
HUD_TEXT_ASCENT = 8           # top at title y - 1
HUD_PILL_HEIGHT = 13
HUD_PILL_ASCENT = 10          # top at title y - 3
HUD_ICON_SIZE = 9
HUD_ICON_ASCENT = 8           # top at title y - 1
HUD_SPACE_ADVANCE = 4         # ' ' in the HUD fonts
PACK_ICON_SIZE = 128
