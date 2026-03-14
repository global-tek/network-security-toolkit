#!/usr/bin/env python3
"""
Main Security Testing Orchestrator
Coordinates all security testing activities
"""

import argparse
import sys
from colorama import Fore, init

init(autoreset=True)


def print_banner():
    """Print tool banner"""
    banner = f"""
{Fore.CYAN}╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║        NETWORK SECURITY TESTING TOOLKIT                       ║
║        Professional WiFi & Network Security Assessment        ║
║                                                               ║
║        {Fore.RED}AUTHORIZED USE ONLY{Fore.CYAN}                                    ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝{Fore.RESET}

{Fore.YELLOW}Available Tools:{Fore.RESET}
  1. WiFi Scanner        - Discover WiFi networks
  2. Network Recon       - Enumerate network devices
  3. Vulnerability Scan  - Assess WiFi security
  4. Handshake Capture   - Capture WPA/WPA2 handshakes
  5. Interface Check     - Verify wireless capabilities

{Fore.GREEN}Usage Examples:{Fore.RESET}
  Check wireless interface:
    sudo python tools/interface_check.py

  Scan for networks:
    sudo python tools/wifi_scanner.py --interface wlan0 --duration 60

  Network reconnaissance:
    sudo python tools/network_recon.py --interface eth0 --scan-ports

  Assess network security:
    sudo python tools/vulnerability_scanner.py --interface wlan0 \\
        --bssid AA:BB:CC:DD:EE:FF --channel 6

  Capture handshake:
    sudo python tools/handshake_capture.py --interface wlan0 \\
        --bssid AA:BB:CC:DD:EE:FF --channel 6

{Fore.RED}WARNING:{Fore.RESET}
  All tools require proper authorization before use.
  Unauthorized access to networks is illegal.
  Always obtain written permission before testing.

{Fore.CYAN}For methodology guidance, see: docs/METHODOLOGY.md{Fore.RESET}
{Fore.CYAN}For authorization checklist, see: docs/AUTHORIZATION_CHECKLIST.md{Fore.RESET}
"""
    print(banner)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Network Security Testing Toolkit',
        add_help=False
    )
    parser.add_argument(
        '--help', '-h',
        action='store_true',
        help='Show this help message'
    )
    
    args = parser.parse_args()
    
    if args.help or len(sys.argv) == 1:
        print_banner()
        sys.exit(0)


if __name__ == '__main__':
    main()
