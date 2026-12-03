import ctypes
import time

# --- SETTINGS ---
WORK_MINUTES = 45
WORK_SECONDS = WORK_MINUTES * 60

if __name__ == "__main__":
    while True:
        time.sleep(WORK_SECONDS)
        # Calls the built-in Windows Lock Screen API
        ctypes.windll.user32.LockWorkStation()
