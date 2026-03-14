"""
Reporter Module
Generate security assessment reports
"""

import os
from datetime import datetime
from typing import List, Dict
from jinja2 import Template
import json

class ReportGenerator:
    """Generate security testing reports"""
    
    def __init__(self, report_dir: str = "reports"):
        self.report_dir = report_dir
        os.makedirs(report_dir, exist_ok=True)
    
    def generate_text_report(self, data: Dict, filename: str = None) -> str:
        """Generate plain text report"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{self.report_dir}/security_report_{timestamp}.txt"
        
        with open(filename, 'w') as f:
            # Header
            f.write("="*80 + "\n")
            f.write("NETWORK SECURITY ASSESSMENT REPORT\n")
            f.write("="*80 + "\n\n")
            
            # Metadata
            f.write(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Assessment Type: {data.get('assessment_type', 'Network Security')}\n")
            f.write(f"Tester: {data.get('tester', 'Unknown')}\n\n")
            
            # Executive Summary
            f.write("-"*80 + "\n")
            f.write("EXECUTIVE SUMMARY\n")
            f.write("-"*80 + "\n\n")
            
            summary = data.get('summary', {})
            f.write(f"Networks Scanned: {summary.get('networks_scanned', 0)}\n")
            f.write(f"Devices Discovered: {summary.get('devices_found', 0)}\n")
            f.write(f"Vulnerabilities Found: {summary.get('vulnerabilities_found', 0)}\n")
            f.write(f"Overall Risk Level: {summary.get('risk_level', 'Unknown')}\n\n")
            
            # Vulnerability Breakdown
            if 'vulnerability_breakdown' in summary:
                breakdown = summary['vulnerability_breakdown']
                f.write("Vulnerability Severity Breakdown:\n")
                f.write(f"  Critical: {breakdown.get('critical', 0)}\n")
                f.write(f"  High: {breakdown.get('high', 0)}\n")
                f.write(f"  Medium: {breakdown.get('medium', 0)}\n")
                f.write(f"  Low: {breakdown.get('low', 0)}\n\n")
            
            # Findings
            f.write("-"*80 + "\n")
            f.write("DETAILED FINDINGS\n")
            f.write("-"*80 + "\n\n")
            
            vulnerabilities = data.get('vulnerabilities', [])
            for i, vuln in enumerate(vulnerabilities, 1):
                f.write(f"[{i}] {vuln.get('severity', 'UNKNOWN')}: {vuln.get('title', 'Unknown')}\n")
                f.write(f"    Category: {vuln.get('category', 'Unknown')}\n")
                f.write(f"    Description: {vuln.get('description', 'N/A')}\n")
                f.write(f"    Recommendation: {vuln.get('recommendation', 'N/A')}\n")
                if vuln.get('cvss_score'):
                    f.write(f"    CVSS Score: {vuln['cvss_score']}\n")
                f.write("\n")
            
            # Networks
            if 'networks' in data:
                f.write("-"*80 + "\n")
                f.write("DISCOVERED NETWORKS\n")
                f.write("-"*80 + "\n\n")
                
                for network in data['networks']:
                    f.write(f"SSID: {network.get('ssid', 'Hidden')}\n")
                    f.write(f"  BSSID: {network.get('bssid', 'Unknown')}\n")
                    f.write(f"  Channel: {network.get('channel', 'Unknown')}\n")
                    f.write(f"  Encryption: {network.get('encryption', 'Unknown')}\n")
                    f.write(f"  Signal: {network.get('signal', 'Unknown')} dBm\n")
                    f.write(f"  Security Score: {network.get('security_score', 'N/A')}\n")
                    f.write("\n")
            
            # Devices
            if 'devices' in data:
                f.write("-"*80 + "\n")
                f.write("DISCOVERED DEVICES\n")
                f.write("-"*80 + "\n\n")
                
                for device in data['devices']:
                    f.write(f"IP: {device.get('ip', 'Unknown')}\n")
                    f.write(f"  MAC: {device.get('mac', 'Unknown')}\n")
                    f.write(f"  Vendor: {device.get('vendor', 'Unknown')}\n")
                    if device.get('open_ports'):
                        f.write(f"  Open Ports: {', '.join(map(str, device['open_ports']))}\n")
                    f.write("\n")
            
            # Recommendations
            f.write("-"*80 + "\n")
            f.write("RECOMMENDATIONS\n")
            f.write("-"*80 + "\n\n")
            
            recommendations = data.get('recommendations', [])
            for i, rec in enumerate(recommendations, 1):
                f.write(f"{i}. {rec}\n")
            
            if not recommendations:
                f.write("No specific recommendations at this time.\n")
            
            f.write("\n" + "="*80 + "\n")
            f.write("END OF REPORT\n")
            f.write("="*80 + "\n")
        
        return filename
    
    def generate_html_report(self, data: Dict, filename: str = None) -> str:
        """Generate HTML report"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{self.report_dir}/security_report_{timestamp}.html"
        
        html_template = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Network Security Assessment Report</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            line-height: 1.6;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }
        .header {
            background: #2c3e50;
            color: white;
            padding: 30px;
            text-align: center;
            border-radius: 5px;
        }
        .section {
            background: white;
            margin: 20px 0;
            padding: 20px;
            border-radius: 5px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .summary-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin: 20px 0;
        }
        .summary-box {
            background: #ecf0f1;
            padding: 20px;
            border-radius: 5px;
            text-align: center;
        }
        .summary-box h3 {
            margin: 0;
            color: #34495e;
            font-size: 14px;
        }
        .summary-box .number {
            font-size: 36px;
            font-weight: bold;
            color: #2c3e50;
            margin: 10px 0;
        }
        .vulnerability {
            border-left: 4px solid #95a5a6;
            padding: 15px;
            margin: 15px 0;
            background: #f8f9fa;
        }
        .vuln-critical { border-left-color: #e74c3c; }
        .vuln-high { border-left-color: #e67e22; }
        .vuln-medium { border-left-color: #f39c12; }
        .vuln-low { border-left-color: #3498db; }
        .vuln-info { border-left-color: #95a5a6; }
        .severity {
            display: inline-block;
            padding: 5px 10px;
            border-radius: 3px;
            color: white;
            font-weight: bold;
            font-size: 12px;
        }
        .sev-critical { background: #e74c3c; }
        .sev-high { background: #e67e22; }
        .sev-medium { background: #f39c12; }
        .sev-low { background: #3498db; }
        .sev-info { background: #95a5a6; }
        table {
            width: 100%;
            border-collapse: collapse;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            background: #34495e;
            color: white;
        }
        .recommendation {
            background: #d4edda;
            border-left: 4px solid #28a745;
            padding: 15px;
            margin: 10px 0;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>Network Security Assessment Report</h1>
        <p>Generated: {{ report_date }}</p>
    </div>
    
    <div class="section">
        <h2>Executive Summary</h2>
        <div class="summary-grid">
            <div class="summary-box">
                <h3>Networks Scanned</h3>
                <div class="number">{{ summary.networks_scanned }}</div>
            </div>
            <div class="summary-box">
                <h3>Devices Found</h3>
                <div class="number">{{ summary.devices_found }}</div>
            </div>
            <div class="summary-box">
                <h3>Vulnerabilities</h3>
                <div class="number">{{ summary.vulnerabilities_found }}</div>
            </div>
            <div class="summary-box">
                <h3>Risk Level</h3>
                <div class="number" style="font-size: 24px;">{{ summary.risk_level }}</div>
            </div>
        </div>
    </div>
    
    {% if vulnerabilities %}
    <div class="section">
        <h2>Vulnerabilities</h2>
        {% for vuln in vulnerabilities %}
        <div class="vulnerability vuln-{{ vuln.severity|lower }}">
            <span class="severity sev-{{ vuln.severity|lower }}">{{ vuln.severity }}</span>
            <h3>{{ vuln.title }}</h3>
            <p><strong>Category:</strong> {{ vuln.category }}</p>
            <p><strong>Description:</strong> {{ vuln.description }}</p>
            <p><strong>Recommendation:</strong> {{ vuln.recommendation }}</p>
            {% if vuln.cvss_score %}
            <p><strong>CVSS Score:</strong> {{ vuln.cvss_score }}</p>
            {% endif %}
        </div>
        {% endfor %}
    </div>
    {% endif %}
    
    {% if networks %}
    <div class="section">
        <h2>Discovered Networks</h2>
        <table>
            <tr>
                <th>SSID</th>
                <th>BSSID</th>
                <th>Channel</th>
                <th>Encryption</th>
                <th>Signal</th>
                <th>Score</th>
            </tr>
            {% for network in networks %}
            <tr>
                <td>{{ network.ssid }}</td>
                <td>{{ network.bssid }}</td>
                <td>{{ network.channel }}</td>
                <td>{{ network.encryption }}</td>
                <td>{{ network.signal }} dBm</td>
                <td>{{ network.security_score }}</td>
            </tr>
            {% endfor %}
        </table>
    </div>
    {% endif %}
    
    {% if recommendations %}
    <div class="section">
        <h2>Recommendations</h2>
        {% for rec in recommendations %}
        <div class="recommendation">{{ loop.index }}. {{ rec }}</div>
        {% endfor %}
    </div>
    {% endif %}
    
    <div class="section" style="text-align: center; color: #7f8c8d;">
        <p>This report is confidential and intended only for authorized recipients.</p>
        <p>Network Security Testing Toolkit | {{ report_date }}</p>
    </div>
</body>
</html>
        """
        
        template = Template(html_template)
        html_content = template.render(
            report_date=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            summary=data.get('summary', {}),
            vulnerabilities=data.get('vulnerabilities', []),
            networks=data.get('networks', []),
            devices=data.get('devices', []),
            recommendations=data.get('recommendations', [])
        )
        
        with open(filename, 'w') as f:
            f.write(html_content)
        
        return filename
    
    def generate_json_report(self, data: Dict, filename: str = None) -> str:
        """Generate JSON report"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{self.report_dir}/security_report_{timestamp}.json"
        
        report_data = {
            'metadata': {
                'generated': datetime.now().isoformat(),
                'version': '1.0',
                'tool': 'Network Security Testing Toolkit'
            },
            'data': data
        }
        
        with open(filename, 'w') as f:
            json.dump(report_data, f, indent=2)
        
        return filename
    
    def generate_csv_networks(self, networks: List[Dict], filename: str = None) -> str:
        """Generate CSV of discovered networks"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{self.report_dir}/networks_{timestamp}.csv"
        
        with open(filename, 'w') as f:
            # Header
            f.write("SSID,BSSID,Channel,Encryption,Signal,Security Score\n")
            
            # Data
            for network in networks:
                f.write(f"{network.get('ssid', '')},")
                f.write(f"{network.get('bssid', '')},")
                f.write(f"{network.get('channel', '')},")
                f.write(f"{network.get('encryption', '')},")
                f.write(f"{network.get('signal', '')},")
                f.write(f"{network.get('security_score', '')}\n")
        
        return filename
    
    def generate_csv_devices(self, devices: List[Dict], filename: str = None) -> str:
        """Generate CSV of discovered devices"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{self.report_dir}/devices_{timestamp}.csv"
        
        with open(filename, 'w') as f:
            # Header
            f.write("IP,MAC,Vendor,Open Ports\n")
            
            # Data
            for device in devices:
                f.write(f"{device.get('ip', '')},")
                f.write(f"{device.get('mac', '')},")
                f.write(f"{device.get('vendor', '')},")
                ports = device.get('open_ports', [])
                f.write(f"\"{','.join(map(str, ports))}\"\n")
        
        return filename


def create_sample_report():
    """Create a sample report for testing"""
    sample_data = {
        'assessment_type': 'WiFi Security Assessment',
        'tester': 'Security Analyst',
        'summary': {
            'networks_scanned': 12,
            'devices_found': 8,
            'vulnerabilities_found': 5,
            'risk_level': 'Medium Risk',
            'vulnerability_breakdown': {
                'critical': 1,
                'high': 2,
                'medium': 1,
                'low': 1
            }
        },
        'vulnerabilities': [
            {
                'severity': 'CRITICAL',
                'category': 'Encryption',
                'title': 'WEP Encryption Detected',
                'description': 'Network using WEP encryption which is completely broken.',
                'recommendation': 'Upgrade to WPA2 or WPA3 immediately.',
                'cvss_score': 9.1
            },
            {
                'severity': 'HIGH',
                'category': 'WPS',
                'title': 'WPS Enabled',
                'description': 'WPS is vulnerable to brute force attacks.',
                'recommendation': 'Disable WPS feature.',
                'cvss_score': 7.4
            }
        ],
        'networks': [
            {
                'ssid': 'TestNetwork',
                'bssid': 'AA:BB:CC:DD:EE:FF',
                'channel': 6,
                'encryption': 'WPA2',
                'signal': -45,
                'security_score': 85
            }
        ],
        'recommendations': [
            'Upgrade WEP networks to WPA2/WPA3',
            'Disable WPS on all access points',
            'Use strong, unique passwords (minimum 20 characters)',
            'Enable network segmentation for IoT devices',
            'Implement regular security audits'
        ]
    }
    
    reporter = ReportGenerator()
    
    print("Generating sample reports...")
    text_file = reporter.generate_text_report(sample_data)
    print(f"Text report: {text_file}")
    
    html_file = reporter.generate_html_report(sample_data)
    print(f"HTML report: {html_file}")
    
    json_file = reporter.generate_json_report(sample_data)
    print(f"JSON report: {json_file}")


if __name__ == '__main__':
    create_sample_report()
