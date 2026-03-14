#!/usr/bin/env python3
"""
Network Reconnaissance Tool
Performs network device discovery and enumeration
AUTHORIZED USE ONLY
"""

import os
import sys
import argparse
from datetime import datetime
from typing import List, Dict
from scapy.all import *
from scapy.layers.l2 import ARP, Ether
from scapy.layers.inet import IP, ICMP, TCP
import netifaces
from colorama import Fore, Style, init
from mac_vendor_lookup import MacLookup

init(autoreset=True)


class NetworkRecon:
    """Network reconnaissance and device enumeration"""
    
    def __init__(self, interface: str):
        self.interface = interface
        self.devices = {}
        self.mac_lookup = MacLookup()
        self.mac_lookup.update_vendors()
    
    def check_authorization(self) -> bool:
        """Verify authorization"""
        print(f"\n{Fore.RED}{'='*70}")
        print(f"{Fore.RED}AUTHORIZATION REQUIRED")
        print(f"{Fore.RED}{'='*70}")
        print(f"\n{Fore.YELLOW}Network reconnaissance must only be performed on authorized networks.")
        print(f"{Fore.WHITE}Do you have written authorization? (yes/no): ", end='')
        
        response = input().strip().lower()
        if response != 'yes':
            print(f"\n{Fore.RED}[!] Authorization not confirmed. Exiting.")
            return False
        
        print(f"\n{Fore.GREEN}[+] Authorization confirmed.")
        return True
    
    def get_local_ip(self) -> str:
        """Get local IP address"""
        try:
            addrs = netifaces.ifaddresses(self.interface)
            return addrs[netifaces.AF_INET][0]['addr']
        except:
            return None
    
    def get_network_range(self) -> str:
        """Get network range in CIDR notation"""
        try:
            addrs = netifaces.ifaddresses(self.interface)
            ip = addrs[netifaces.AF_INET][0]['addr']
            netmask = addrs[netifaces.AF_INET][0]['netmask']
            
            # Calculate CIDR
            cidr = sum([bin(int(x)).count('1') for x in netmask.split('.')])
            return f"{'.'.join(ip.split('.')[:-1])}.0/{cidr}"
        except:
            return None
    
    def arp_scan(self, target: str) -> List[Dict]:
        """Perform ARP scan to discover devices"""
        print(f"{Fore.YELLOW}[*] Starting ARP scan on {target}...")
        
        # Create ARP request packet
        arp = ARP(pdst=target)
        ether = Ether(dst="ff:ff:ff:ff:ff:ff")
        packet = ether/arp
        
        # Send packet and collect responses
        result = srp(packet, timeout=3, verbose=0, iface=self.interface)[0]
        
        devices = []
        for sent, received in result:
            # Get vendor information
            try:
                vendor = self.mac_lookup.lookup(received.hwsrc)
            except:
                vendor = "Unknown"
            
            devices.append({
                'ip': received.psrc,
                'mac': received.hwsrc,
                'vendor': vendor
            })
        
        return devices
    
    def ping_sweep(self, target: str) -> List[str]:
        """Perform ICMP ping sweep"""
        print(f"{Fore.YELLOW}[*] Performing ping sweep...")
        
        ans, unans = sr(
            IP(dst=target)/ICMP(),
            timeout=2,
            verbose=0,
            iface=self.interface
        )
        
        return [received.src for sent, received in ans]
    
    def port_scan(self, target: str, ports: List[int] = None) -> Dict:
        """Basic port scan on target"""
        if ports is None:
            # Common ports
            ports = [21, 22, 23, 25, 53, 80, 110, 143, 443, 445, 3389, 8080, 8443]
        
        print(f"{Fore.YELLOW}[*] Scanning ports on {target}...")
        
        open_ports = []
        for port in ports:
            pkt = IP(dst=target)/TCP(dport=port, flags="S")
            resp = sr1(pkt, timeout=1, verbose=0)
            
            if resp is not None:
                if resp.haslayer(TCP):
                    if resp[TCP].flags == 0x12:  # SYN-ACK
                        open_ports.append(port)
                        # Send RST to close connection
                        sr(IP(dst=target)/TCP(dport=port, flags="R"), timeout=1, verbose=0)
        
        return {'ip': target, 'open_ports': open_ports}
    
    def os_fingerprint(self, target: str) -> str:
        """Basic OS fingerprinting"""
        # Send TCP packet with specific flags
        pkt = IP(dst=target)/TCP(dport=80, flags="S")
        resp = sr1(pkt, timeout=2, verbose=0)
        
        if resp is None:
            return "Unknown"
        
        # Analyze TTL for basic OS detection
        ttl = resp[IP].ttl
        
        if ttl <= 64:
            return "Linux/Unix"
        elif ttl <= 128:
            return "Windows"
        else:
            return "Unknown/Router"
    
    def display_results(self, devices: List[Dict]):
        """Display discovered devices"""
        print(f"\n{Fore.CYAN}{'='*90}")
        print(f"{Fore.CYAN}Network Reconnaissance Results")
        print(f"{Fore.CYAN}{'='*90}\n")
        
        print(f"{Fore.GREEN}{'IP Address':<18} {'MAC Address':<20} {'Vendor':<30} {'Ports':<20}")
        print(f"{Fore.GREEN}{'-'*90}")
        
        for device in devices:
            ports_str = ','.join(map(str, device.get('open_ports', []))) if device.get('open_ports') else 'N/A'
            
            print(f"{Fore.WHITE}{device['ip']:<18} "
                  f"{device['mac']:<20} "
                  f"{device['vendor']:<30} "
                  f"{ports_str:<20}")
        
        print(f"\n{Fore.GREEN}[+] Total devices found: {len(devices)}\n")
    
    def save_results(self, devices: List[Dict]):
        """Save results to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"reports/network_recon_{timestamp}.txt"
        
        os.makedirs('reports', exist_ok=True)
        
        with open(filename, 'w') as f:
            f.write(f"Network Reconnaissance Report\n")
            f.write(f"Timestamp: {datetime.now()}\n")
            f.write(f"Interface: {self.interface}\n")
            f.write(f"Devices Found: {len(devices)}\n\n")
            f.write(f"{'='*90}\n\n")
            
            for device in devices:
                f.write(f"IP Address: {device['ip']}\n")
                f.write(f"MAC Address: {device['mac']}\n")
                f.write(f"Vendor: {device['vendor']}\n")
                if device.get('open_ports'):
                    f.write(f"Open Ports: {', '.join(map(str, device['open_ports']))}\n")
                if device.get('os'):
                    f.write(f"OS Fingerprint: {device['os']}\n")
                f.write(f"\n{'-'*90}\n\n")
        
        print(f"{Fore.GREEN}[+] Results saved to {filename}")
    
    def run_scan(self, target: str = None, scan_ports: bool = False):
        """Execute network reconnaissance"""
        if not self.check_authorization():
            return
        
        if os.geteuid() != 0:
            print(f"{Fore.RED}[!] This tool requires root privileges")
            sys.exit(1)
        
        # Determine target
        if target is None:
            target = self.get_network_range()
            if target is None:
                print(f"{Fore.RED}[!] Could not determine network range")
                sys.exit(1)
        
        print(f"\n{Fore.CYAN}Starting Network Reconnaissance")
        print(f"{Fore.WHITE}Target: {target}")
        print(f"{Fore.WHITE}Interface: {self.interface}\n")
        
        # Perform ARP scan
        devices = self.arp_scan(target)
        
        # Optionally scan ports
        if scan_ports and devices:
            print(f"\n{Fore.YELLOW}[*] Scanning ports on discovered devices...")
            for device in devices:
                port_info = self.port_scan(device['ip'])
                device['open_ports'] = port_info['open_ports']
                
                # Basic OS fingerprinting
                if device['open_ports']:
                    device['os'] = self.os_fingerprint(device['ip'])
        
        # Display and save results
        self.display_results(devices)
        self.save_results(devices)
        
        return devices


def main():
    """Main execution function"""
    parser = argparse.ArgumentParser(
        description='Network Reconnaissance Tool - Authorized Testing Only'
    )
    parser.add_argument(
        '--interface', '-i',
        required=True,
        help='Network interface to use'
    )
    parser.add_argument(
        '--target', '-t',
        help='Target network in CIDR notation (e.g., 192.168.1.0/24)'
    )
    parser.add_argument(
        '--scan-ports', '-p',
        action='store_true',
        help='Scan for open ports on discovered devices'
    )
    
    args = parser.parse_args()
    
    recon = NetworkRecon(args.interface)
    recon.run_scan(args.target, args.scan_ports)


if __name__ == '__main__':
    main()
