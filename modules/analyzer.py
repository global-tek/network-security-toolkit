"""
Analyzer Module
Security analysis and vulnerability detection
"""

from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class Severity(Enum):
    """Vulnerability severity levels"""
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    INFO = "INFO"
    
    def __lt__(self, other):
        """Allow comparison for sorting"""
        levels = [Severity.INFO, Severity.LOW, Severity.MEDIUM, Severity.HIGH, Severity.CRITICAL]
        return levels.index(self) < levels.index(other)


@dataclass
class Vulnerability:
    """Security vulnerability"""
    severity: Severity
    category: str
    title: str
    description: str
    recommendation: str
    references: List[str] = None
    cvss_score: Optional[float] = None
    
    def __post_init__(self):
        if self.references is None:
            self.references = []
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'severity': self.severity.value,
            'category': self.category,
            'title': self.title,
            'description': self.description,
            'recommendation': self.recommendation,
            'references': self.references,
            'cvss_score': self.cvss_score
        }


class WiFiSecurityAnalyzer:
    """Analyze WiFi network security"""
    
    @staticmethod
    def analyze_encryption(encryption: str, cipher_suites: List[str]) -> List[Vulnerability]:
        """Analyze encryption configuration"""
        vulnerabilities = []
        
        # Check encryption type
        if encryption == 'Open':
            vulnerabilities.append(Vulnerability(
                severity=Severity.CRITICAL,
                category='Encryption',
                title='No Encryption',
                description='Network is completely open with no encryption. All traffic can be intercepted.',
                recommendation='Enable WPA2-PSK (AES) or WPA3 immediately.',
                references=[
                    'CWE-319: Cleartext Transmission of Sensitive Information'
                ],
                cvss_score=9.8
            ))
        
        elif encryption == 'WEP':
            vulnerabilities.append(Vulnerability(
                severity=Severity.CRITICAL,
                category='Encryption',
                title='WEP Encryption',
                description='WEP is completely broken and can be cracked in minutes.',
                recommendation='Replace WEP with WPA2-PSK (AES) or WPA3 immediately.',
                references=[
                    'CVE-2001-0819',
                    'https://www.kb.cert.org/vuls/id/363136'
                ],
                cvss_score=9.1
            ))
        
        elif encryption == 'WPA':
            vulnerabilities.append(Vulnerability(
                severity=Severity.HIGH,
                category='Encryption',
                title='Outdated WPA Encryption',
                description='WPA has known vulnerabilities and should be upgraded.',
                recommendation='Upgrade to WPA2-PSK (AES) or WPA3.',
                references=[
                    'CVE-2008-4452: WPA TKIP vulnerabilities'
                ],
                cvss_score=7.5
            ))
        
        # Check cipher suites
        if 'TKIP' in cipher_suites:
            vulnerabilities.append(Vulnerability(
                severity=Severity.MEDIUM,
                category='Cipher',
                title='TKIP Cipher Enabled',
                description='TKIP is deprecated and has known vulnerabilities.',
                recommendation='Disable TKIP and use only AES/CCMP cipher.',
                references=[
                    'CVE-2008-4452'
                ],
                cvss_score=5.3
            ))
        
        if any(cipher in cipher_suites for cipher in ['WEP-40', 'WEP-104']):
            vulnerabilities.append(Vulnerability(
                severity=Severity.CRITICAL,
                category='Cipher',
                title='WEP Cipher',
                description='WEP cipher is completely insecure.',
                recommendation='Remove WEP cipher support entirely.',
                cvss_score=9.0
            ))
        
        return vulnerabilities
    
    @staticmethod
    def analyze_wps(wps_enabled: bool) -> List[Vulnerability]:
        """Analyze WPS configuration"""
        vulnerabilities = []
        
        if wps_enabled:
            vulnerabilities.append(Vulnerability(
                severity=Severity.HIGH,
                category='WPS',
                title='WPS Enabled',
                description='WPS is vulnerable to brute force attacks that can reveal the WiFi password.',
                recommendation='Disable WPS unless absolutely required. If needed, use WPS with rate limiting.',
                references=[
                    'CVE-2011-5053: WPS PIN brute force vulnerability',
                    'https://www.kb.cert.org/vuls/id/723755'
                ],
                cvss_score=7.4
            ))
        
        return vulnerabilities
    
    @staticmethod
    def analyze_pmf(pmf_capable: bool, pmf_required: bool, encryption: str) -> List[Vulnerability]:
        """Analyze Protected Management Frames"""
        vulnerabilities = []
        
        if encryption in ['WPA2', 'WPA2/WPA3'] and not pmf_capable:
            vulnerabilities.append(Vulnerability(
                severity=Severity.MEDIUM,
                category='Management Frames',
                title='No PMF Support',
                description='Protected Management Frames (802.11w) not supported. '
                           'Network is vulnerable to deauthentication attacks.',
                recommendation='Enable PMF (802.11w) support to protect against management frame attacks.',
                references=[
                    'CVE-2009-3909: Deauthentication attack'
                ],
                cvss_score=5.3
            ))
        
        elif pmf_capable and not pmf_required:
            vulnerabilities.append(Vulnerability(
                severity=Severity.LOW,
                category='Management Frames',
                title='PMF Not Required',
                description='PMF is supported but not required. Legacy clients without PMF can still connect.',
                recommendation='Make PMF required for maximum security (if all clients support it).',
                cvss_score=3.7
            ))
        
        return vulnerabilities
    
    @staticmethod
    def analyze_ssid(ssid: str) -> List[Vulnerability]:
        """Analyze SSID configuration"""
        vulnerabilities = []
        
        # Check for default SSIDs
        default_ssids = [
            'linksys', 'netgear', 'dlink', 'default', 'wireless',
            'tplink', 'asus', 'belkin', 'cisco', '2wire'
        ]
        
        if ssid.lower() in default_ssids:
            vulnerabilities.append(Vulnerability(
                severity=Severity.LOW,
                category='Configuration',
                title='Default SSID',
                description='Using a default SSID indicates potential default configuration.',
                recommendation='Change SSID to something unique that does not identify the router model.',
                cvss_score=2.1
            ))
        
        # Check for vendor identification in SSID
        vendor_keywords = ['linksys', 'netgear', 'dlink', 'tplink', 'asus', 'belkin']
        if any(vendor in ssid.lower() for vendor in vendor_keywords):
            vulnerabilities.append(Vulnerability(
                severity=Severity.INFO,
                category='Configuration',
                title='SSID Reveals Vendor',
                description='SSID contains vendor information which may help attackers.',
                recommendation='Use a generic SSID that does not reveal router manufacturer.',
                cvss_score=1.5
            ))
        
        return vulnerabilities


class NetworkDeviceAnalyzer:
    """Analyze network devices for vulnerabilities"""
    
    RISKY_PORTS = {
        21: ('FTP', 'Unencrypted file transfer'),
        23: ('Telnet', 'Unencrypted remote access'),
        445: ('SMB', 'File sharing - potential ransomware vector'),
        3389: ('RDP', 'Remote desktop - often targeted'),
        5900: ('VNC', 'Remote desktop - check if secured'),
    }
    
    @staticmethod
    def analyze_open_ports(open_ports: List[int]) -> List[Vulnerability]:
        """Analyze open ports for security issues"""
        vulnerabilities = []
        
        for port in open_ports:
            if port in NetworkDeviceAnalyzer.RISKY_PORTS:
                service, risk = NetworkDeviceAnalyzer.RISKY_PORTS[port]
                
                severity = Severity.HIGH if port in [21, 23] else Severity.MEDIUM
                
                vulnerabilities.append(Vulnerability(
                    severity=severity,
                    category='Network Service',
                    title=f'{service} Service Detected (Port {port})',
                    description=f'{service} detected on port {port}. {risk}',
                    recommendation=f'Consider disabling {service} or use encrypted alternatives.',
                    cvss_score=7.5 if port in [21, 23] else 5.0
                ))
        
        return vulnerabilities
    
    @staticmethod
    def analyze_device(ip: str, mac: str, vendor: str, open_ports: List[int]) -> Dict:
        """Comprehensive device security analysis"""
        vulnerabilities = []
        
        # Analyze open ports
        port_vulns = NetworkDeviceAnalyzer.analyze_open_ports(open_ports)
        vulnerabilities.extend(port_vulns)
        
        # Check for IoT devices (often vulnerable)
        iot_vendors = ['nest', 'ring', 'wyze', 'tp-link', 'smartthings']
        if any(iot in vendor.lower() for iot in iot_vendors):
            vulnerabilities.append(Vulnerability(
                severity=Severity.INFO,
                category='Device Type',
                title='IoT Device Detected',
                description=f'IoT device from {vendor} detected. Ensure firmware is up to date.',
                recommendation='Verify device is running latest firmware and change default credentials.',
                cvss_score=3.0
            ))
        
        return {
            'ip': ip,
            'mac': mac,
            'vendor': vendor,
            'open_ports': open_ports,
            'vulnerabilities': [v.to_dict() for v in vulnerabilities],
            'risk_score': sum(v.cvss_score or 0 for v in vulnerabilities)
        }


class SecurityScoreCalculator:
    """Calculate overall security scores"""
    
    @staticmethod
    def calculate_network_score(vulnerabilities: List[Vulnerability]) -> int:
        """
        Calculate network security score (0-100)
        100 = Perfect security
        0 = Critical vulnerabilities
        """
        base_score = 100
        
        for vuln in vulnerabilities:
            if vuln.severity == Severity.CRITICAL:
                base_score -= 40
            elif vuln.severity == Severity.HIGH:
                base_score -= 20
            elif vuln.severity == Severity.MEDIUM:
                base_score -= 10
            elif vuln.severity == Severity.LOW:
                base_score -= 5
            elif vuln.severity == Severity.INFO:
                base_score -= 1
        
        return max(0, base_score)
    
    @staticmethod
    def get_grade(score: int) -> str:
        """Convert score to letter grade"""
        if score >= 90:
            return 'A'
        elif score >= 80:
            return 'B'
        elif score >= 70:
            return 'C'
        elif score >= 60:
            return 'D'
        else:
            return 'F'
    
    @staticmethod
    def get_risk_level(score: int) -> str:
        """Get risk level from score"""
        if score >= 80:
            return 'Low Risk'
        elif score >= 60:
            return 'Medium Risk'
        elif score >= 40:
            return 'High Risk'
        else:
            return 'Critical Risk'
