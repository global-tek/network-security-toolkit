#!/bin/bash
# Network Security Toolkit - Tool Launcher
# Quick access to all security testing tools

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

clear
echo -e "${CYAN}================================================${NC}"
echo -e "${CYAN} Network Security Testing Toolkit 2025-2026${NC}"
echo -e "${CYAN}================================================${NC}"
echo ""
echo -e "${RED}⚠️  AUTHORIZED USE ONLY ⚠️${NC}"
echo ""
echo -e "${GREEN}Basic Tools:${NC}"
echo "  1) Interface Check      - Verify WiFi adapter capabilities"
echo "  2) WiFi Scanner         - Scan and enumerate networks"
echo "  3) Network Recon        - Device discovery and enumeration"
echo "  4) Vulnerability Scan   - Security assessment"
echo "  5) Handshake Capture    - Traditional WPA capture"
echo ""
echo -e "${YELLOW}Advanced Offensive Tools:${NC}"
echo "  6) Aircrack-ng Wrapper  - Complete aircrack-ng automation"
echo "  7) PMKID Attack         - Clientless WPA2 password recovery"
echo "  8) WPA3 Security Test   - Dragonblood & WPA3 vulnerabilities"
echo "  9) Bettercap Automation - Multi-purpose attack automation"
echo " 10) Evil Twin + Portal  - Rogue AP credential harvesting"
echo " 11) Wardriving System   - GPS-enabled mass network discovery"
echo ""
echo -e "${BLUE}Documentation:${NC}"
echo "  d) Complete Guide       - Master reference document"
echo "  a) Attack Workflows     - Complete attack chain guide"
echo "  h) Hashcat Optimization - GPU cracking guide"
echo "  i) Installation Guide   - Setup and dependencies"
echo "  m) Methodology          - Professional testing workflow"
echo "  p) Project Summary      - Complete project overview"
echo ""
echo "  q) Quit"
echo ""
echo -e -n "${GREEN}Select option: ${NC}"
read option

case $option in
    1)
        sudo python3 tools/interface_check.py
        ;;
    2)
        echo -e "${YELLOW}Interface (e.g., wlan0):${NC} "
        read iface
        sudo python3 tools/wifi_scanner.py --interface "$iface"
        ;;
    3)
        echo -e "${YELLOW}Interface (e.g., wlan0mon):${NC} "
        read iface
        sudo python3 tools/network_recon.py --interface "$iface"
        ;;
    4)
        echo -e "${YELLOW}Target BSSID:${NC} "
        read bssid
        sudo python3 tools/vulnerability_scanner.py --target "$bssid"
        ;;
    5)
        echo -e "${YELLOW}Interface (e.g., wlan0mon):${NC} "
        read iface
        echo -e "${YELLOW}Target BSSID:${NC} "
        read bssid
        sudo python3 tools/handshake_capture.py --interface "$iface" --bssid "$bssid"
        ;;
    6)
        sudo python3 tools/aircrack_wrapper.py --help
        echo ""
        echo -e "${GREEN}Example usage:${NC}"
        echo "sudo python3 tools/aircrack_wrapper.py --interface wlan0 --target-bssid AA:BB:CC:DD:EE:FF --capture-handshake --deauth"
        ;;
    7)
        sudo python3 tools/pmkid_attack.py --help
        echo ""
        echo -e "${GREEN}Example usage:${NC}"
        echo "sudo python3 tools/pmkid_attack.py --interface wlan0 --scan --capture-all --wordlist rockyou.txt"
        ;;
    8)
        sudo python3 tools/wpa3_attacks.py --help
        echo ""
        echo -e "${GREEN}Example usage:${NC}"
        echo "sudo python3 tools/wpa3_attacks.py --interface wlan0 --scan --test-all"
        ;;
    9)
        python3 tools/bettercap_automation.py --help
        echo ""
        echo -e "${GREEN}Example usage:${NC}"
        echo "python3 tools/bettercap_automation.py --mode wifi-recon --interface wlan0"
        ;;
    10)
        sudo python3 tools/evil_twin_portal.py --help
        echo ""
        echo -e "${GREEN}Example usage:${NC}"
        echo "sudo python3 tools/evil_twin_portal.py --interface wlan0 --ssid 'Free WiFi' --channel 6"
        ;;
    11)
        sudo python3 tools/wardriving_system.py --help
        echo ""
        echo -e "${GREEN}Example usage:${NC}"
        echo "sudo python3 tools/wardriving_system.py --interface wlan0 --mode full --duration 3600"
        ;;
    d)
        less docs/COMPLETE_GUIDE.md
        ;;
    a)
        less docs/ATTACK_WORKFLOWS.md
        ;;
    h)
        less docs/HASHCAT_OPTIMIZATION.md
        ;;
    i)
        less docs/INSTALLATION.md
        ;;
    m)
        less docs/METHODOLOGY.md
        ;;
    p)
        less PROJECT_SUMMARY.md
        ;;
    q)
        echo -e "${GREEN}Exiting...${NC}"
        exit 0
        ;;
    *)
        echo -e "${RED}Invalid option${NC}"
        ;;
esac

echo ""
echo -e "${CYAN}Press Enter to continue...${NC}"
read
./launch.sh
