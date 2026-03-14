#!/usr/bin/env python3
"""
WPA3 Security Testing Tool
Implements WPA3-SAE (Dragonfly), downgrade attacks, and known vulnerabilities
AUTHORIZED RESEARCH/TESTING ONLY - CONTROLLED ENVIRONMENTS

References:
- Dragonblood: https://wpa3.mathyvanhoef.com/
- CVE-2019-13377 (SAE timing attack)
- CVE-2019-13456 (Reflection attack)
- Dragonslayer attacks
- PKFAIL (CVE-2023-4408)
"""

import os
import sys
import subprocess
import argparse
from datetime import datetime
from colorama import Fore, Style, init
import time

init(autoreset=True)


class WPA3SecurityTest:
    """
    WPA3-SAE Security Testing
    
    Known WPA3 vulnerabilities:
    1. Dragonblood - Timing/cache-based side-channel attacks
    2. Downgrade attacks (force WPA2 instead of WPA3)
    3. Reflection attacks
    4. Group downgrade attacks
    5. PKFAIL - Public-key vulnerability in some implementations
    """
    
    def __init__(self, interface: str, output_dir: str = "captures"):
        self.interface = interface
        self.output_dir = output_dir
        self.monitor_interface = None
        os.makedirs(output_dir, exist_ok=True)
    
    def verify_authorization(self) -> bool:
        """Authorization verification"""
        print(f"\n{Fore.RED}{'='*70}")
        print(f"{Fore.RED}WPA3 SECURITY TESTING - RESEARCH AUTHORIZATION")
        print(f"{Fore.RED}{'='*70}\n")
        print(f"{Fore.YELLOW}This tool tests WPA3-SAE implementations for vulnerabilities.")
        print(f"{Fore.YELLOW}Tests may disrupt network operation.")
        print(f"{Fore.YELLOW}Use ONLY in controlled research environments.\n")
        print(f"{Fore.WHITE}Type 'RESEARCH AUTHORIZED' to proceed: {Fore.RESET}", end='')
        
        response = input().strip()
        if response != 'RESEARCH AUTHORIZED':
            print(f"\n{Fore.RED}[!] Authorization not confirmed.")
            return False
        
        print(f"\n{Fore.GREEN}[+] Research authorization confirmed...")
        return True
    
    def check_dependencies(self) -> bool:
        """Check for WPA3 testing tools"""
        print(f"{Fore.YELLOW}[*] Checking WPA3 testing dependencies...")
        
        tools = {
            'wpa_supplicant': 'WPA/WPA3 client - usually pre-installed',
            'hostapd': 'sudo apt install hostapd',
            'hcxdumptool': 'https://github.com/ZerBea/hcxdumptool',
            'iw': 'sudo apt install iw'
        }
        
        available = []
        missing = []
        
        for tool, install in tools.items():
            if self._command_exists(tool):
                available.append(tool)
            else:
                missing.append((tool, install))
        
        print(f"{Fore.GREEN}[+] Available: {', '.join(available)}")
        
        if missing:
            print(f"{Fore.YELLOW}[!] Optional tools not found:")
            for tool, install in missing:
                print(f"    {tool}: {install}")
        
        return True
    
    def _command_exists(self, command: str) -> bool:
        """Check if command exists"""
        return subprocess.run(
            ['which', command],
            capture_output=True
        ).returncode == 0
    
    def scan_for_wpa3(self, duration: int = 30) -> list:
        """
        Scan for WPA3-enabled networks
        
        Returns:
            List of WPA3 networks found
        """
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"{Fore.CYAN}Scanning for WPA3/WPA2-WPA3 Transition Networks")
        print(f"{Fore.CYAN}{'='*70}\n")
        
        print(f"{Fore.YELLOW}[*] Scanning for {duration} seconds...")
        
        # Use iw to scan
        result = subprocess.run(
            ['sudo', 'iw', 'dev', self.interface, 'scan'],
            capture_output=True,
            text=True
        )
        
        wpa3_networks = []
        current_network = {}
        
        for line in result.stdout.split('\n'):
            line = line.strip()
            
            if line.startswith('BSS'):
                if current_network:
                    # Check if it's WPA3
                    if current_network.get('wpa3', False):
                        wpa3_networks.append(current_network)
                
                # Start new network
                bssid = line.split()[1].rstrip('(on')
                current_network = {'bssid': bssid}
            
            elif 'SSID:' in line:
                current_network['ssid'] = line.split('SSID:')[1].strip()
            
            elif 'freq:' in line:
                current_network['freq'] = line.split(':')[1].strip()
            
            elif 'RSN:' in line or 'WPA:' in line:
                # This is where we'd parse crypto details
                current_network['encryption'] = ['WPA2/WPA3']
            
            elif 'Group cipher:' in line:
                current_network['group_cipher'] = line.split(':')[1].strip()
            
            elif 'SAE' in line or 'WPA3' in line:
                current_network['wpa3'] = True
                current_network['sae'] = True
        
        # Add last network
        if current_network and current_network.get('wpa3', False):
            wpa3_networks.append(current_network)
        
        # Display results
        print(f"\n{Fore.GREEN}[+] WPA3 Networks Found: {len(wpa3_networks)}\n")
        
        if wpa3_networks:
            print(f"{Fore.CYAN}{'BSSID':<20} {'SSID':<30} {'Frequency':<12}")
            print(f"{Fore.CYAN}{'-'*65}")
            
            for net in wpa3_networks:
                print(f"{Fore.WHITE}{net.get('bssid', 'Unknown'):<20} "
                      f"{net.get('ssid', 'Hidden'):<30} "
                      f"{net.get('freq', 'Unknown'):<12}")
        else:
            print(f"{Fore.YELLOW}[!] No WPA3-SAE networks detected")
            print(f"{Fore.YELLOW}[*] Try scanning with 'sudo iw dev {self.interface} scan | grep -A 20 SAE'")
        
        return wpa3_networks
    
    def test_wpa3_downgrade(self, bssid: str, ssid: str) -> bool:
        """
        Test WPA2/WPA3 Transition Mode Downgrade
        
        Many WPA3 networks run in transition mode (WPA2+WPA3).
        This tests if we can force a WPA2 connection instead.
        
        Args:
            bssid: Target BSSID
            ssid: Target SSID
        
        Returns:
            True if downgrade possible
        """
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"{Fore.CYAN}WPA3 Downgrade Attack Test")
        print(f"{Fore.CYAN}{'='*70}")
        print(f"{Fore.WHITE}Target: {ssid} ({bssid})")
        print(f"{Fore.WHITE}Testing: WPA2/WPA3 transition mode downgrade\n")
        
        print(f"{Fore.YELLOW}[*] Analyzing RSN/WPA information elements...")
        
        # Scan for the specific network
        result = subprocess.run(
            ['sudo', 'iw', 'dev', self.interface, 'scan', 'ssid', ssid],
            capture_output=True,
            text=True
        )
        
        has_wpa2 = 'WPA2' in result.stdout or 'CCMP' in result.stdout
        has_wpa3 = 'SAE' in result.stdout
        
        print(f"{Fore.WHITE}  WPA2 support: {Fore.GREEN if has_wpa2 else Fore.RED}{has_wpa2}")
        print(f"{Fore.WHITE}  WPA3-SAE support: {Fore.GREEN if has_wpa3 else Fore.RED}{has_wpa3}")
        
        if has_wpa2 and has_wpa3:
            print(f"\n{Fore.YELLOW}[!] Network runs in TRANSITION MODE")
            print(f"{Fore.YELLOW}[*] Clients can connect using either WPA2 or WPA3")
            print(f"{Fore.YELLOW}[*] Downgrade to WPA2 is possible")
            print(f"\n{Fore.WHITE}Implications:")
            print(f"  • WPA2 handshakes can be captured")
            print(f"  • Offline password cracking possible")
            print(f"  • WPA3-only security benefits lost\n")
            
            print(f"{Fore.CYAN}Recommendation:")
            print(f"  Disable WPA2 support and use WPA3-only mode")
            
            return True
        elif has_wpa3 and not has_wpa2:
            print(f"\n{Fore.GREEN}[✓] WPA3-ONLY mode detected")
            print(f"{Fore.GREEN}[✓] Downgrade attack not possible")
            return False
        
        return False
    
    def test_dragonblood_detection(self, bssid: str, ssid: str):
        """
        Detection test for Dragonblood vulnerabilities
        
        Dragonblood attacks:
        1. Timing attacks on SAE password encoding
        2. Cache-based side channels
        3. Reflection attacks
        4. Group downgrade
        
        Note: Full Dragonblood exploits require specialized tools
        This provides detection and analysis only.
        """
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"{Fore.CYAN}Dragonblood Vulnerability Detection")
        print(f"{Fore.CYAN}{'='*70}")
        print(f"{Fore.WHITE}Target: {ssid} ({bssid})\n")
        
        print(f"{Fore.YELLOW}[*] Dragonblood attack overview:")
        print(f"{Fore.WHITE}  CVE-2019-13377: Timing-based side-channel attack")
        print(f"{Fore.WHITE}  CVE-2019-13456: Reflection attack")
        print(f"{Fore.WHITE}  CVE-2019-13377: Group downgrade\n")
        
        print(f"{Fore.YELLOW}[i] Full Dragonblood testing requires:")
        print(f"{Fore.WHITE}  • Specialized timing attack tools")
        print(f"{Fore.WHITE}  • Multiple connection attempts with analysis")
        print(f"{Fore.WHITE}  • Statistical analysis of handshake timing")
        print(f"{Fore.WHITE}  • See: https://github.com/vanhoefm/dragonslayer\n")
        
        print(f"{Fore.CYAN}[*] Basic WPA3-SAE handshake capture test...")
        
        # Attempt to capture SAE handshake with hcxdumptool
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        capture_file = f"{self.output_dir}/wpa3_sae_{timestamp}.pcapng"
        
        print(f"{Fore.YELLOW}[*] Capturing SAE authentication attempts (60s)...")
        
        try:
            subprocess.run(
                [
                    'sudo', 'hcxdumptool',
                    '-i', self.interface,
                    '-o', capture_file,
                    '--enable_status=1',
                    '-c', '1'
                ],
                timeout=60,
                capture_output=True
            )
            
            if os.path.exists(capture_file) and os.path.getsize(capture_file) > 0:
                print(f"{Fore.GREEN}[+] SAE handshake data captured")
                print(f"{Fore.WHITE}File: {capture_file}\n")
                
                print(f"{Fore.YELLOW}[i] For Dragonblood analysis:")
                print(f"{Fore.WHITE}  1. Multiple captures needed for timing analysis")
                print(f"{Fore.WHITE}  2. Use specialized tools like dragonslayer")
                print(f"{Fore.WHITE}  3. Statistical analysis of timing variations")
            else:
                print(f"{Fore.RED}[!] No SAE data captured")
        
        except subprocess.TimeoutExpired:
            pass
        except Exception as e:
            print(f"{Fore.RED}[!] Error: {e}")
    
    def generate_attack_summary(self):
        """Generate WPA3 attack methodology summary"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"{Fore.CYAN}WPA3 Security Testing Methodology Summary")
        print(f"{Fore.CYAN}{'='*70}\n")
        
        attacks = {
            "1. Transition Mode Downgrade": {
                "description": "Force WPA2 connection on WPA2/WPA3 mixed networks",
                "tool": "Standard WPA2 attacks (aircrack-ng, PMKID)",
                "mitigation": "Use WPA3-only mode, disable WPA2",
                "difficulty": "Easy",
                "success_rate": "High (if transition mode enabled)"
            },
            "2. Dragonblood (CVE-2019-13377)": {
                "description": "Side-channel attacks on SAE handshake",
                "tool": "dragonslayer toolkit",
                "mitigation": "Update to patched firmware/software",
                "difficulty": "Advanced",
                "success_rate": "Medium (requires vulnerable implementation)"
            },
            "3. Reflection Attack (CVE-2019-13456)": {
                "description": "Exploit SAE confirm message weakness",
                "tool": "dragonslayer toolkit",
                "mitigation": "Update firmware, use random MAC rotation",
                "difficulty": "Advanced",
                "success_rate": "Medium"
            },
            "4. SAE Group Downgrade": {
                "description": "Force weaker elliptic curve group",
                "tool": "Custom SAE implementation",
                "mitigation": "Configure allowed groups, disable weak groups",
                "difficulty": "Advanced",
                "success_rate": "Low to Medium"
            },
            "5. PKFAIL (CVE-2023-4408)": {
                "description": "Public key vulnerability in some implementations",
                "tool": "Implementation-specific",
                "mitigation": "Vendor patches",
                "difficulty": "Advanced",
                "success_rate": "Implementation dependent"
            }
        }
        
        for attack_name, details in attacks.items():
            print(f"{Fore.CYAN}{attack_name}")
            print(f"{Fore.WHITE}  Description: {details['description']}")
            print(f"{Fore.WHITE}  Tool: {details['tool']}")
            print(f"{Fore.WHITE}  Difficulty: {details['difficulty']}")
            print(f"{Fore.WHITE}  Success Rate: {details['success_rate']}")
            print(f"{Fore.GREEN}  Mitigation: {details['mitigation']}\n")
        
        print(f"{Fore.YELLOW}[i] Recommended Resources:")
        print(f"{Fore.WHITE}  • Dragonblood research: https://wpa3.mathyvanhoef.com/")
        print(f"{Fore.WHITE}  • Dragonslayer tools: https://github.com/vanhoefm/dragonslayer")
        print(f"{Fore.WHITE}  • WPA3 specification: Wi-Fi Alliance")
        print(f"{Fore.WHITE}  • USENIX/IEEE S&P papers on SAE security\n")


def main():
    """Main execution"""
    parser = argparse.ArgumentParser(
        description='WPA3 Security Testing - Authorized Research Only'
    )
    parser.add_argument(
        '--interface', '-i',
        required=True,
        help='Wireless interface'
    )
    parser.add_argument(
        '--action', '-a',
        choices=['scan', 'downgrade-test', 'dragonblood-detect', 'summary'],
        required=True,
        help='Action to perform'
    )
    parser.add_argument(
        '--bssid', '-b',
        help='Target BSSID'
    )
    parser.add_argument(
        '--ssid', '-e',
        help='Target ESSID'
    )
    parser.add_argument(
        '--duration', '-d',
        type=int,
        default=30,
        help='Scan duration'
    )
    
    args = parser.parse_args()
    
    tester = WPA3SecurityTest(args.interface)
    
    # Verify authorization
    if args.action != 'summary':
        if not tester.verify_authorization():
            sys.exit(1)
        
        tester.check_dependencies()
    
    # Execute action
    if args.action == 'scan':
        tester.scan_for_wpa3(args.duration)
    
    elif args.action == 'downgrade-test':
        if not args.bssid or not args.ssid:
            print(f"{Fore.RED}[!] --bssid and --ssid required")
            sys.exit(1)
        
        tester.test_wpa3_downgrade(args.bssid, args.ssid)
    
    elif args.action == 'dragonblood-detect':
        if not args.bssid or not args.ssid:
            print(f"{Fore.RED}[!] --bssid and --ssid required")
            sys.exit(1)
        
        tester.test_dragonblood_detection(args.bssid, args.ssid)
    
    elif args.action == 'summary':
        tester.generate_attack_summary()


if __name__ == '__main__':
    main()
