"""
Scanner Module
Core scanning functionality for WiFi networks
"""

from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class NetworkInfo:
    """WiFi network information"""
    bssid: str
    ssid: str
    channel: int
    signal: int
    encryption: str
    cipher_suites: List[str]
    auth_suites: List[str]
    wps_enabled: bool
    first_seen: datetime
    last_seen: datetime
    beacon_count: int
    
    def __post_init__(self):
        """Validate network information"""
        if not self.bssid:
            raise ValueError("BSSID is required")
        
        # Normalize BSSID format
        self.bssid = self.bssid.upper()
        
        if self.channel < 1 or self.channel > 165:
            raise ValueError(f"Invalid channel: {self.channel}")
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'bssid': self.bssid,
            'ssid': self.ssid,
            'channel': self.channel,
            'signal': self.signal,
            'encryption': self.encryption,
            'cipher_suites': self.cipher_suites,
            'auth_suites': self.auth_suites,
            'wps_enabled': self.wps_enabled,
            'first_seen': self.first_seen.isoformat(),
            'last_seen': self.last_seen.isoformat(),
            'beacon_count': self.beacon_count
        }
    
    @property
    def is_secure(self) -> bool:
        """Check if network has secure encryption"""
        return self.encryption in ['WPA2', 'WPA3', 'WPA2/WPA3']
    
    @property
    def risk_level(self) -> str:
        """Determine risk level"""
        if self.encryption == 'Open':
            return 'CRITICAL'
        elif self.encryption == 'WEP':
            return 'CRITICAL'
        elif self.encryption == 'WPA':
            return 'HIGH'
        elif 'TKIP' in self.cipher_suites:
            return 'MEDIUM'
        elif self.wps_enabled:
            return 'MEDIUM'
        else:
            return 'LOW'


@dataclass
class DeviceInfo:
    """Network device information"""
    ip: str
    mac: str
    vendor: str
    hostname: Optional[str] = None
    open_ports: List[int] = None
    os_guess: Optional[str] = None
    first_seen: Optional[datetime] = None
    last_seen: Optional[datetime] = None
    
    def __post_init__(self):
        """Initialize optional fields"""
        if self.open_ports is None:
            self.open_ports = []
        if self.first_seen is None:
            self.first_seen = datetime.now()
        if self.last_seen is None:
            self.last_seen = datetime.now()
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'ip': self.ip,
            'mac': self.mac,
            'vendor': self.vendor,
            'hostname': self.hostname,
            'open_ports': self.open_ports,
            'os_guess': self.os_guess,
            'first_seen': self.first_seen.isoformat() if self.first_seen else None,
            'last_seen': self.last_seen.isoformat() if self.last_seen else None
        }


class EncryptionAnalyzer:
    """Analyze WiFi encryption and security"""
    
    WEAK_ENCRYPTIONS = ['Open', 'WEP', 'WPA']
    WEAK_CIPHERS = ['TKIP', 'WEP-40', 'WEP-104']
    SECURE_ENCRYPTIONS = ['WPA2', 'WPA3', 'WPA2/WPA3']
    
    @staticmethod
    def is_weak_encryption(encryption: str) -> bool:
        """Check if encryption type is weak"""
        return encryption in EncryptionAnalyzer.WEAK_ENCRYPTIONS
    
    @staticmethod
    def is_weak_cipher(cipher: str) -> bool:
        """Check if cipher is weak"""
        return cipher in EncryptionAnalyzer.WEAK_CIPHERS
    
    @staticmethod
    def get_encryption_score(network: NetworkInfo) -> int:
        """
        Calculate security score for encryption (0-100)
        Higher is better
        """
        score = 100
        
        # Encryption type
        if network.encryption == 'Open':
            score -= 100
        elif network.encryption == 'WEP':
            score -= 90
        elif network.encryption == 'WPA':
            score -= 60
        elif network.encryption == 'WPA2':
            score -= 10
        elif network.encryption in ['WPA3', 'WPA2/WPA3']:
            score -= 0
        
        # Cipher suites
        if 'TKIP' in network.cipher_suites:
            score -= 20
        if 'WEP-40' in network.cipher_suites or 'WEP-104' in network.cipher_suites:
            score -= 30
        
        # WPS
        if network.wps_enabled:
            score -= 15
        
        return max(0, score)
    
    @staticmethod
    def get_recommendations(network: NetworkInfo) -> List[str]:
        """Get security recommendations for network"""
        recommendations = []
        
        if network.encryption == 'Open':
            recommendations.append("Enable WPA2 or WPA3 encryption immediately")
        elif network.encryption == 'WEP':
            recommendations.append("Replace WEP with WPA2/WPA3 encryption")
        elif network.encryption == 'WPA':
            recommendations.append("Upgrade from WPA to WPA2 or WPA3")
        
        if 'TKIP' in network.cipher_suites:
            recommendations.append("Disable TKIP and use AES/CCMP only")
        
        if network.wps_enabled:
            recommendations.append("Disable WPS to prevent brute force attacks")
        
        if not recommendations:
            recommendations.append("Network configuration appears secure")
        
        return recommendations


class SignalAnalyzer:
    """Analyze WiFi signal strength"""
    
    @staticmethod
    def get_signal_quality(signal_dbm: int) -> str:
        """Get signal quality description"""
        if signal_dbm >= -50:
            return "Excellent"
        elif signal_dbm >= -60:
            return "Good"
        elif signal_dbm >= -70:
            return "Fair"
        elif signal_dbm >= -80:
            return "Weak"
        else:
            return "Very Weak"
    
    @staticmethod
    def calculate_distance_estimate(signal_dbm: int, frequency_mhz: int = 2412) -> float:
        """
        Estimate distance in meters (rough approximation)
        Based on free-space path loss formula
        """
        # FSPL = 20*log10(d) + 20*log10(f) + 20*log10(4π/c)
        # Simplified estimation
        import math
        
        # Reference: -40 dBm at 1 meter for typical WiFi
        reference_dbm = -40
        path_loss_exponent = 3.0  # Typical for indoor environments
        
        # Calculate distance
        distance = 10 ** ((reference_dbm - signal_dbm) / (10 * path_loss_exponent))
        
        return round(distance, 2)


class ChannelAnalyzer:
    """Analyze WiFi channel usage"""
    
    # 2.4 GHz channels
    CHANNELS_24GHZ = list(range(1, 14))
    # 5 GHz channels (simplified)
    CHANNELS_5GHZ = [36, 40, 44, 48, 149, 153, 157, 161, 165]
    
    @staticmethod
    def get_channel_frequency(channel: int) -> int:
        """Get frequency for channel number"""
        if 1 <= channel <= 13:
            # 2.4 GHz
            return 2412 + (channel - 1) * 5
        elif channel == 14:
            return 2484
        elif channel in ChannelAnalyzer.CHANNELS_5GHZ:
            # 5 GHz
            return 5000 + channel * 5
        else:
            return 0
    
    @staticmethod
    def is_overlapping(channel1: int, channel2: int) -> bool:
        """Check if two 2.4GHz channels overlap"""
        if channel1 in ChannelAnalyzer.CHANNELS_24GHZ and \
           channel2 in ChannelAnalyzer.CHANNELS_24GHZ:
            # 2.4 GHz channels overlap if within 5 channels
            return abs(channel1 - channel2) < 5
        return False
    
    @staticmethod
    def get_non_overlapping_channels() -> List[int]:
        """Get non-overlapping 2.4GHz channels (1, 6, 11)"""
        return [1, 6, 11]
    
    @staticmethod
    def analyze_congestion(networks: List[NetworkInfo]) -> Dict[int, int]:
        """Analyze channel congestion"""
        channel_usage = {}
        
        for network in networks:
            channel = network.channel
            if channel not in channel_usage:
                channel_usage[channel] = 0
            channel_usage[channel] += 1
        
        return channel_usage
    
    @staticmethod
    def recommend_best_channel(networks: List[NetworkInfo]) -> int:
        """Recommend best channel based on congestion"""
        congestion = ChannelAnalyzer.analyze_congestion(networks)
        
        # Prefer non-overlapping channels
        best_channels = ChannelAnalyzer.get_non_overlapping_channels()
        
        # Find least congested
        min_usage = float('inf')
        best_channel = 1
        
        for channel in best_channels:
            usage = congestion.get(channel, 0)
            if usage < min_usage:
                min_usage = usage
                best_channel = channel
        
        return best_channel
