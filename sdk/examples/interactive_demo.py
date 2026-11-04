# pwks2: appui
"""Generic interactive SDK example. Requires PWKS2 v1.6.0 with appui enabled."""
import appui

# Eight horizontal rows, bit 7 is the leftmost pixel. This is a true 1-bit image.
# PIXEL_ICON_BEGIN
ICON = bytes((0x3C, 0x42, 0x81, 0xA5, 0x81, 0x99, 0x42, 0x3C))
# PIXEL_ICON_END


def draw_footer(ui, left="", center="", right=""):
    """Action labels only: physical F3 left, F2 center, F1 right."""
    labels = (left, center, right)
    for label in labels:
        if len(label) > 8 or any(ord(ch) < 32 or ord(ch) > 126 for ch in label):
            raise ValueError("Footer requires at most 8 printable ASCII characters")
    ui.rect(0, 53, 128, 11, color=0, fill=True)
    for column, label in enumerate(labels):
        width = len(label) * 5  # ProFont 10 advances five pixels per character.
        x = 2 if column == 0 else 44 + (40 - width) // 2 if column == 1 else 126 - width
        ui.text(x, 53, label, size=10)


def main():
    position = 60
    filled = False
    dirty = True
    with appui.open("SDK demo", fps=15) as ui:
        while ui.running():
            event = ui.wait_event(50)
            if event:
                kind, value = event
                if kind in ("CLOSED", "F1"):
                    break
                if kind == "ENCODER":
                    position = max(0, min(119, position + value))
                elif kind in ("F3", "ENCODER_PRESS"):
                    # F3 is primary; encoder press is an optional shortcut.
                    filled = not filled
                elif kind == "F2":
                    position = 60
                dirty = True
            if dirty:
                ui.clear()
                ui.text(0, 0, "APPUI DEMO", size=12)
                ui.line(0, 17, 127, 17)
                ui.rect(position, 25, 9, 16, fill=filled)
                ui.bitmap(110, 2, 8, 8, ICON, transparent=0)
                ui.pixel(127, 51)
                draw_footer(ui, "Fill", "Reset", "Exit")
                ui.present()
                dirty = False


if __name__ == "__main__":
    main()
