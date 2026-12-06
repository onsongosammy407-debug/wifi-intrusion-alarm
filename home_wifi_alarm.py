import subprocess
import time
import winsound
from datetime import datetime

# Change this to match the first 3 numbers of your IPv4 Address from ipconfig
SUBNET = "192.168.100.4"

# Add known family MAC addresses here so they stay labeled
KNOWN_DEVICES = {
    # Example: "a4-83-e7-2b-11-09": "Sammy's Phone",
}

def sweep_and_scan():
    # Ping common local IPs quickly so the router updates the ARP table
    for i in range(1, 50):
        ip = f"{SUBNET}.{i}"
        subprocess.Popen(f"ping -n 1 -w 100 {ip}", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, shell=True)
    time.sleep(2)

    output = subprocess.check_output("arp -a", shell=True).decode(errors="ignore")
    devices = {}
    for line in output.splitlines():
        parts = line.split()
        if len(parts) >= 3 and "dynamic" in line.lower():
            ip, mac = parts[0], parts[1].lower()
            devices[mac] = ip
    return devices

print(f"=== Home Wi-Fi Monitor Active on {SUBNET}.x ===")
trusted = sweep_and_scan()
print(f"Initial devices logged ({len(trusted)}):")
for mac, ip in trusted.items():
    label = KNOWN_DEVICES.get(mac, "Family/Initial Device")
    print(f"  - {ip} | {mac} ({label})")

print("\nWatching for new devices...\n")

while True:
    time.sleep(8)
    current = sweep_and_scan()
    for mac, ip in current.items():
        if mac not in trusted:
            now = datetime.now().strftime("%H:%M:%S")
            name = KNOWN_DEVICES.get(mac, "UNKNOWN INTRUDER")
            print(f"[ALERT {now}] {name} joined! IP: {ip} | MAC: {mac}")
            if name == "UNKNOWN INTRUDER":
                for _ in range(4):
                    winsound.Beep(1400, 300)
            trusted[mac] = ip
