import subprocess
import threading
import sys

# --- Run a script and print its output with a prefix ---
def run_script(name, cmd):
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in proc.stdout:
        print(f"[{name}] {line}", end='')

threads = []
scripts = [
    ("MONITOR", [sys.executable, "monitor_peakecoin.py", "monitor"]),
    ("DISTRIBUTOR", [sys.executable, "pol_dist.py"])
]

for name, cmd in scripts:
    t = threading.Thread(target=run_script, args=(name, cmd), daemon=True)
    t.start()
    threads.append(t)

# Keep main thread alive
try:
    while True:
        pass
except KeyboardInterrupt:
    print("Exiting. You may need to manually stop child processes.")
