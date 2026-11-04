# pwks2: appui
"""PWKS2 Hello World; appui API 1. Press F1 to exit."""
import appui


def main():
    with appui.open("Hello World", fps=10) as ui:
        ui.clear()
        ui.text(2, 8, "Hello, PWKS2!", size=12)
        ui.text(2, 27, "My first Python app", size=10)
        ui.text(106, 53, "Exit", size=10)
        ui.present()
        while ui.running():
            event = ui.wait_event(50)
            if event and event[0] in ("F1", "CLOSED"):
                break


if __name__ == "__main__":
    main()
