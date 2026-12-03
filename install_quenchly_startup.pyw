from pathlib import Path
import ctypes
import os
import subprocess
import sys


def show_message(message, title="Quenchly setup", style=0x40):
    if os.name == "nt":
        return ctypes.windll.user32.MessageBoxW(None, message, title, style)
    print(message)
    return 0


def main():
    if os.name != "nt":
        show_message("This installer is for Windows only.", style=0x10)
        return

    folder = Path(__file__).resolve().parent
    launcher = folder / "quenchly.pyw"
    if not launcher.is_file() or not (folder / "index.html").is_file():
        show_message(
            "Keep install_quenchly_startup.pyw, quenchly.pyw, and index.html "
            "together in the same folder.",
            style=0x10
        )
        return

    pythonw = Path(sys.executable).with_name("pythonw.exe")
    if not pythonw.is_file():
        show_message(
            "Could not find pythonw.exe beside the current Python installation. "
            "Install Python for Windows, then run this installer again.",
            style=0x10
        )
        return

    answer = show_message(
        "Add Quenchly to this Windows account's Startup folder?\n\n"
        "It will open in your browser when you sign in. "
        "You can remove it later by deleting Quenchly.vbs from the Startup folder.",
        style=0x24
    )
    if answer != 6:
        return

    appdata = os.environ.get("APPDATA")
    if not appdata:
        show_message("Windows did not provide the current user's AppData folder.", style=0x10)
        return

    startup_folder = Path(appdata) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"
    startup_file = startup_folder / "Quenchly.vbs"
    command = f'"{pythonw}" "{launcher}"'
    vbscript = (
        'Set shell = CreateObject("WScript.Shell")\r\n'
        f'shell.Run "{command.replace(chr(34), chr(34) * 2)}", 0, False\r\n'
    )

    try:
        startup_folder.mkdir(parents=True, exist_ok=True)
        startup_file.write_text(vbscript, encoding="utf-16")
        subprocess.Popen([str(pythonw), str(launcher)], close_fds=True)
    except OSError as error:
        show_message(f"Could not install or start Quenchly.\n\nDetails: {error}", style=0x10)
        return

    show_message("Quenchly is installed and starting now. It will open when you sign in.")


if __name__ == "__main__":
    main()
