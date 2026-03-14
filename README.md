# Network Security Testing Toolkit

**AUTHORIZED USE ONLY**

This toolkit is designed for authorized penetration testing and security assessments of WiFi networks and network devices.

## ⚠️ Legal Disclaimer

**IMPORTANT**: This toolkit must ONLY be used on networks and systems where you have:
- Written authorization from the network owner
- Explicit permission to conduct security testing
- Proper scope of work documentation
- Legal compliance with local laws and regulations

Unauthorized access to computer networks is illegal in most jurisdictions.

## Features

### Core Capabilities
- WiFi network scanning and enumeration
- Security vulnerability assessment
- Network device reconnaissance
- Handshake capture and analysis
- WPA/WPA2/WPA3 security testing
- Rogue AP detection
- Network traffic analysis
- Reporting and documentation (HTML, JSON, CSV, text)

### Advanced Offensive Tools (2025-2026)
- **Aircrack-ng Suite Wrapper**: Complete automation of monitor mode, scanning, deauth, handshake capture, and cracking
- **PMKID Attacks**: Clientless WPA/WPA2 password recovery using hcxdumptool + hashcat (CVE-2018-14526)
- **WPA3 Security Testing**: Dragonblood vulnerability detection (CVE-2019-13377, CVE-2019-13456), SAE timing attacks, downgrade testing
- **Bettercap Automation**: Caplet generator for WiFi recon, PMKID capture, deauth attacks, evil twin setup
- **Evil Twin + Captive Portal**: Rogue AP with realistic credential harvesting portal using hostapd + dnsmasq
- **Wardriving System**: GPS-enabled mass network discovery with Kismet integration and bulk handshake/PMKID capture
- **Hashcat Optimization**: Comprehensive guide with GPU-optimized masks, rule sets, and attack workflows for WPA2/WPA3

## Requirements

- Python 3.8+
- Root/Administrator privileges (for network interfaces)
- Compatible WiFi adapter with monitor mode support
- scapy, netaddr, and other dependencies

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Verify network interface capabilities
python tools/interface_check.py
```

## Project Structure

```
network-security-toolkit/
├── README.md
├── requirements.txt
├── config/
│   └── settings.yaml
├── tools/
│   ├── interface_check.py
│   ├── wifi_scanner.py
│   ├── network_recon.py
│   ├── vulnerability_scanner.py
│   ├── handshake_capture.py
│   ├── aircrack_wrapper.py           # Aircrack-ng suite automation
│   ├── pmkid_attack.py               # PMKID clientless attacks
│   ├── wpa3_attacks.py               # WPA3/Dragonblood testing
│   ├── bettercap_automation.py       # Bettercap caplet generator
│   ├── evil_twin_portal.py           # Rogue AP + credential harvesting
│   └── wardriving_system.py          # GPS-enabled wardriving automation
├── modules/
│   ├── scanner.py
│   ├── analyzer.py
│   └── reporter.py
├── docs/
│   ├── INSTALLATION.md
│   ├── METHODOLOGY.md
│   ├── AUTHORIZATION_CHECKLIST.md
│   └── HASHCAT_OPTIMIZATION.md       # Complete hashcat guide
└── reports/
    └── .gitkeep
```

## Quick Start

1. Check your wireless interface:
```bash
sudo python tools/interface_check.py
```

2. Scan for WiFi networks:
```bash
sudo python tools/wifi_scanner.py --interface wlan0
```

3. Perform security assessment:
```bash
sudo python tools/vulnerability_scanner.py --target <BSSID> --channel <CH>
```

## Advanced Tools Usage

### Aircrack-ng Suite Wrapper
Complete automation of WiFi monitoring, scanning, and handshake capture:
```bash
python tools/aircrack_wrapper.py --interface wlan0 --target-bssid <BSSID> --wordlist dict.txt
```

### PMKID Clientless Attack
Capture and crack WPA/WPA2 passwords without clients:
```bash
python tools/pmkid_attack.py --interface wlan0 --target-bssid <BSSID> --wordlist rockyou.txt
```

### WPA3 Security Testing
Test WPA3 networks for Dragonblood and downgrade vulnerabilities:
```bash
python tools/wpa3_attacks.py --interface wlan0 --scan
python tools/wpa3_attacks.py --interface wlan0 --target-bssid <BSSID> --test-all
```

### Bettercap Automation
Generate and execute bettercap caplets for various attacks:
```bash
python tools/bettercap_automation.py --mode wifi-recon --interface wlan0
python tools/bettercap_automation.py --mode pmkid --target <BSSID>
python tools/bettercap_automation.py --mode evil-twin --ssid "FreeWiFi"
```

### Evil Twin + Captive Portal
Deploy rogue AP with credential harvesting:
```bash
python tools/evil_twin_portal.py --interface wlan0 --ssid "CoffeeShop_WiFi" --channel 6
```

### Wardriving Automation
GPS-enabled mass network discovery and capture:
```bash
# Full wardriving session with GPS
python tools/wardriving_system.py --interface wlan0 --mode full --duration 3600

# Mass PMKID/handshake capture only
python tools/wardriving_system.py --interface wlan0 --mode capture --duration 1800

# Kismet wardriving
python tools/wardriving_system.py --interface wlan0 --mode kismet
```

### Hashcat Optimization
Comprehensive GPU-accelerated password cracking guide:
```bash
# See docs/HASHCAT_OPTIMIZATION.md for:
# - GPU setup and benchmarking
# - WPA2-PMKID cracking workflows
# - Custom masks for common password patterns
# - Rule-based attacks with mutations
# - Hybrid attacks and distributed cracking
```

## Best Practices

- Always obtain written authorization before testing
- Define clear scope and boundaries
- Document all testing activities
- Report findings responsibly
- Follow responsible disclosure practices
- Respect privacy and data protection laws

## License

MIT License - For authorized security testing purposes only.
