#!/usr/bin/env python3
"""
Network Interface Check Tool
Verifies wireless interface capabilities for security testing
"""

import os
import sys
import subprocess
from typing import List, Dict
import netifaces
from colorama import Fore, Style, init

init(autoreset=True)


class InterfaceChecker:
    """Check network interface capabilities"""
    
    def __init__(self):
        self.interfaces = []
        self.wireless_interfaces = []
        
    def check_privileges(self) -> bool:
        """Check if running with root privileges"""
        if os.geteuid() != 0:
            print(f"{Fore.RED}[!] This tool requires root privileges")
            print(f"{Fore.YELLOW}[*] Please run with sudo")
            return False
        return True
    
    def get_all_interfaces(self) -> List[str]:
        """Get all network interfaces"""
        self.interfaces = netifaces.interfaces()
        return self.interfaces
    
    def get_wireless_interfaces(self) -> List[str]:
        """Identify wireless interfaces"""
        wireless = []
        try:
            # Try using iwconfig to identify wireless interfaces
            result = subprocess.run(
                ['iwconfig'],
                capture_output=True,
                text=True,
                stderr=subprocess.STDOUT
            )
            
            for line in result.stdout.split('\n'):
                if 'IEEE 802.11' in line or 'ESSID' in line:
                    interface = line.split()[0]
                    if interface and interface != '':
                        wireless.append(interface)
        except FileNotFoundError:
            print(f"{Fore.YELLOW}[!] iwconfig not found. Install wireless-tools")
            
        self.wireless_interfaces = wireless
        return wireless
    
    def check_monitor_mode_support(self, interface: str) -> bool:
        """Check if interface supports monitor mode"""
        try:
            result = subprocess.run(
                ['iw', 'list'],
                capture_output=True,
                text=True
            )
            
            # Check for monitor mode in supported interface modes
            return 'monitor' in result.stdout.lower()
        except FileNotFoundError:
            print(f"{Fore.YELLOW}[!] iw command not found. Install iw package")
            return False
    
    def get_interface_info(self, interface: str) -> Dict:
        """Get detailed interface information"""
        info = {
            'name': interface,
            'addresses': {},
            'wireless': interface in self.wireless_interfaces,
            'monitor_mode': False
        }
        
        # Get addresses
        try:
            addrs = netifaces.ifaddresses(interface)
            if netifaces.AF_INET in addrs:
                info['addresses']['ipv4'] = addrs[netifaces.AF_INET][0]['addr']
            if netifaces.AF_LINK in addrs:
                info['addresses']['mac'] = addrs[netifaces.AF_LINK][0]['addr']
        except ValueError:
            pass
        
        # Check monitor mode for wireless interfaces
        if info['wireless']:
            info['monitor_mode'] = self.check_monitor_mode_support(interface)
        
        return info
    
    def display_results(self):
        """Display interface information"""
        print(f"\n{Fore.CYAN}{'='*60}")
        print(f"{Fore.CYAN}Network Interface Security Testing Capability Check")
        print(f"{Fore.CYAN}{'='*60}\n")
        
        print(f"{Fore.GREEN}[+] All Interfaces: {', '.join(self.interfaces)}")
        print(f"{Fore.GREEN}[+] Wireless Interfaces: {', '.join(self.wireless_interfaces)}\n")
        
        if not self.wireless_interfaces:
            print(f"{Fore.RED}[!] No wireless interfaces found")
            print(f"{Fore.YELLOW}[*] You need a wireless adapter for WiFi testing")
            return
        
        for interface in self.wireless_interfaces:
            info = self.get_interface_info(interface)
            print(f"{Fore.CYAN}Interface: {Fore.WHITE}{info['name']}")
            
            if 'mac' in info['addresses']:
                print(f"  MAC Address: {info['addresses']['mac']}")
            if 'ipv4' in info['addresses']:
                print(f"  IP Address: {info['addresses']['ipv4']}")
            
            if info['monitor_mode']:
                print(f"  Monitor Mode: {Fore.GREEN}Supported ✓")
            else:
                print(f"  Monitor Mode: {Fore.RED}Not Supported ✗")
            print()
        
        print(f"{Fore.CYAN}{'='*60}\n")


def main():
    """Main execution function"""
    checker = InterfaceChecker()
    
    if not checker.check_privileges():
        sys.exit(1)
    
    print(f"{Fore.GREEN}[+] Checking network interfaces...")
    checker.get_all_interfaces()
    checker.get_wireless_interfaces()
    checker.display_results()
    
    if checker.wireless_interfaces:
        print(f"{Fore.GREEN}[+] System is ready for wireless security testing")
    else:
        print(f"{Fore.RED}[!] No suitable wireless interfaces found")
        sys.exit(1)


if __name__ == '__main__':
    main()
