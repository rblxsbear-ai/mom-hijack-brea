# Quenchly

Quenchly is a gentle hydration reminder for Mom. Open `index.html` in a browser to use it. Browser notifications require a secure origin, such as HTTPS or localhost.

To try it locally, run `python3 -m http.server 8000` from this folder, then open `http://localhost:8000`.

### Windows startup

Keep `index.html`, `quenchly.pyw`, and `install_quenchly_startup.pyw` together. With Python 3 installed, double-click `install_quenchly_startup.pyw` and confirm the prompt. It starts Quenchly now and adds it to the current Windows account's Startup folder for future sign-ins. To remove auto-start, delete `Quenchly.vbs` from that account's Startup folder.

- Log up to 15 tiny cups of water each day. Progress and the chosen gradient are saved in this browser.
- Pick from nine soft gradient backgrounds.
- Quick test mode is on by default: the first reminder appears after 10 seconds, then repeats 5 seconds after each reminder is dismissed.
- Turn off Quick test mode for a reminder every 1 hour and 1 minute.
- Reminders stay on while this page is open and are dismissible in-page popups; they do not lock or take over the device.
- Optionally enable browser notifications to get a system alert when Quenchly is in another tab. Notifications require browser permission, may be delayed in the background, and do not work after the page is closed.