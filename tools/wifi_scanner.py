#!/usr/bin/env python3
"""
WiFi Network Scanner
Scans for WiFi networks and displays security information
AUTHORIZED USE ONLY
"""

import os
import sys
import time
import argparse
from datetime import datetime
from typing import Dict, List
from scapy.all import *
from scapy.layers.dot11 import Dot11, Dot11Beacon, Dot11Elt, RadioTap
from colorama import Fore, Style, init
import threading

init(autoreset=True)


class WiFiScanner:
    """WiFi network scanner for authorized security testing"""
    
    def __init__(self, interface: str, channels: List[int] = None):
        self.interface = interface
        self.channels = channels or list(range(1, 14))
        self.networks = {}
        self.scanning = False
        self.current_channel = 1
        
    def check_authorization(self) -> bool:
        """Prompt for authorization confirmation"""
        print(f"\n{Fore.RED}{'='*70}")
        print(f"{Fore.RED}AUTHORIZATION REQUIRED")
        print(f"{Fore.RED}{'='*70}")
        print(f"\n{Fore.YELLOW}You are about to perform WiFi network scanning.")
        print(f"{Fore.YELLOW}This activity must ONLY be performed on authorized networks.")
        print(f"\n{Fore.WHITE}Do you have written authorization to scan WiFi networks")
        print(f"{Fore.WHITE}in this area? (yes/no): ", end='')
        
        response = input().strip().lower()
        if response != 'yes':
            print(f"\n{Fore.RED}[!] Authorization not confirmed. Exiting.")
            return False
        
        print(f"\n{Fore.GREEN}[+] Authorization confirmed. Starting scan...")
        return True
    
    def enable_monitor_mode(self) -> bool:
        """Enable monitor mode on interface"""
        try:
            print(f"{Fore.YELLOW}[*] Enabling monitor mode on {self.interface}...")
            
            # Bring interface down
            os.system(f'ip link set {self.interface} down')
            # Set monitor mode
            os.system(f'iwconfig {self.interface} mode monitor')
            # Bring interface up
            os.system(f'ip link set {self.interface} up')
            
            print(f"{Fore.GREEN}[+] Monitor mode enabled")
            return True
        except Exception as e:
            print(f"{Fore.RED}[!] Failed to enable monitor mode: {e}")
            return False
    
    def channel_hopper(self):
        """Hop through WiFi channels"""
        while self.scanning:
            for channel in self.channels:
                if not self.scanning:
                    break
                self.current_channel = channel
                os.system(f'iwconfig {self.interface} channel {channel}')
                time.sleep(0.5)
    
    def packet_handler(self, packet):
        """Handle captured packets"""
        if packet.haslayer(Dot11Beacon):
            # Extract network information
            bssid = packet[Dot11].addr2
            
            # Parse SSID
            ssid = packet[Dot11Elt].info.decode('utf-8', errors='ignore')
            
            # Get signal strength
            try:
                signal = packet[RadioTap].dBm_AntSignal
            except:
                signal = -100
            
            # Parse capabilities
            capability = packet.sprintf("{Dot11Beacon:%Dot11Beacon.cap%}")
            
            # Determine encryption
            encryption = self.get_encryption_type(packet)
            
            # Get channel
            try:
                channel = int(ord(packet[Dot11Elt:3].info))
            except:
                channel = self.current_channel
            
            # Store network info
            if bssid not in self.networks:
                self.networks[bssid] = {
                    'ssid': ssid,
                    'channel': channel,
                    'encryption': encryption,
                    'signal': signal,
                    'first_seen': datetime.now(),
                    'beacon_count': 1
                }
            else:
                # Update signal strength (running average)
                net = self.networks[bssid]
                net['beacon_count'] += 1
                net['signal'] = (net['signal'] + signal) / 2
    
    def get_encryption_type(self, packet) -> str:
        """Determine encryption type from beacon packet"""
        capability = packet.sprintf("{Dot11Beacon:%Dot11Beacon.cap%}")
        
        # Check for WPA/WPA2/WPA3
        if packet.haslayer(Dot11Elt):
            elt = packet[Dot11Elt]
            while isinstance(elt, Dot11Elt):
                # RSN Information (WPA2/WPA3)
                if elt.ID == 48:
                    return "WPA2/WPA3"
                # Vendor Specific (WPA)
                elif elt.ID == 221:
                    if b'\x00\x50\xf2\x01\x01\x00' in elt.info:
                        return "WPA"
                elt = elt.payload
        
        # Check for WEP
        if 'privacy' in capability.lower():
            return "WEP"
        
        return "Open"
    
    def display_networks(self):
        """Display discovered networks"""
        os.system('clear' if os.name == 'posix' else 'cls')
        
        print(f"\n{Fore.CYAN}{'='*100}")
        print(f"{Fore.CYAN}WiFi Network Scanner - Authorized Security Testing")
        print(f"{Fore.CYAN}{'='*100}\n")
        print(f"{Fore.WHITE}Interface: {self.interface} | Channel: {self.current_channel} | Networks Found: {len(self.networks)}\n")
        
        # Header
        print(f"{Fore.GREEN}{'BSSID':<20} {'SSID':<30} {'CH':<4} {'Signal':<8} {'Encryption':<15} {'Beacons':<8}")
        print(f"{Fore.GREEN}{'-'*100}")
        
        # Sort by signal strength
        sorted_networks = sorted(
            self.networks.items(),
            key=lambda x: x[1]['signal'],
            reverse=True
        )
        
        for bssid, info in sorted_networks:
            # Color code by encryption
            if info['encryption'] == 'Open':
                color = Fore.RED
            elif 'WEP' in info['encryption'] or info['encryption'] == 'WPA':
                color = Fore.YELLOW
            else:
                color = Fore.GREEN
            
            # Color code by signal strength
            signal = info['signal']
            if signal > -50:
                signal_color = Fore.GREEN
            elif signal > -70:
                signal_color = Fore.YELLOW
            else:
                signal_color = Fore.RED
            
            print(f"{color}{bssid:<20} {info['ssid']:<30} {info['channel']:<4} "
                  f"{signal_color}{signal:<8} {color}{info['encryption']:<15} "
                  f"{Fore.WHITE}{info['beacon_count']:<8}")
        
        print(f"\n{Fore.CYAN}Press Ctrl+C to stop scanning...")
    
    def start_scan(self, duration: int = 60):
        """Start WiFi scanning"""
        if not self.check_authorization():
            return
        
        if os.geteuid() != 0:
            print(f"{Fore.RED}[!] This tool requires root privileges")
            sys.exit(1)
        
        if not self.enable_monitor_mode():
            return
        
        self.scanning = True
        
        # Start channel hopping thread
        hopper = threading.Thread(target=self.channel_hopper)
        hopper.daemon = True
        hopper.start()
        
        # Start display update thread
        def display_updater():
            while self.scanning:
                self.display_networks()
                time.sleep(2)
        
        updater = threading.Thread(target=display_updater)
        updater.daemon = True
        updater.start()
        
        print(f"{Fore.GREEN}[+] Starting packet capture...")
        
        try:
            # Sniff packets
            sniff(
                iface=self.interface,
                prn=self.packet_handler,
                timeout=duration,
                store=False
            )
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}[*] Scan interrupted by user")
        finally:
            self.scanning = False
            time.sleep(1)
            self.display_networks()
            self.save_results()
    
    def save_results(self):
        """Save scan results to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"reports/wifi_scan_{timestamp}.txt"
        
        os.makedirs('reports', exist_ok=True)
        
        with open(filename, 'w') as f:
            f.write(f"WiFi Network Scan Results\n")
            f.write(f"Timestamp: {datetime.now()}\n")
            f.write(f"Interface: {self.interface}\n")
            f.write(f"Networks Found: {len(self.networks)}\n\n")
            f.write(f"{'='*100}\n\n")
            
            for bssid, info in sorted(self.networks.items(), key=lambda x: x[1]['signal'], reverse=True):
                f.write(f"BSSID: {bssid}\n")
                f.write(f"  SSID: {info['ssid']}\n")
                f.write(f"  Channel: {info['channel']}\n")
                f.write(f"  Signal: {info['signal']} dBm\n")
                f.write(f"  Encryption: {info['encryption']}\n")
                f.write(f"  First Seen: {info['first_seen']}\n")
                f.write(f"  Beacon Count: {info['beacon_count']}\n\n")
        
        print(f"\n{Fore.GREEN}[+] Results saved to {filename}")


def main():
    """Main execution function"""
    parser = argparse.ArgumentParser(
        description='WiFi Network Scanner - Authorized Security Testing Only'
    )
    parser.add_argument(
        '--interface', '-i',
        required=True,
        help='Wireless interface to use (e.g., wlan0)'
    )
    parser.add_argument(
        '--duration', '-d',
        type=int,
        default=60,
        help='Scan duration in seconds (default: 60)'
    )
    parser.add_argument(
        '--channels', '-c',
        nargs='+',
        type=int,
        help='Specific channels to scan (default: 1-13)'
    )
    
    args = parser.parse_args()
    
    scanner = WiFiScanner(args.interface, args.channels)
    scanner.start_scan(args.duration)


if __name__ == '__main__':
    main()
