# Network Security Testing Toolkit - Installation Guide

## System Requirements

### Operating System
- **Recommended:** Kali Linux, Parrot OS, or Ubuntu 20.04+
- **Supported:** Most Linux distributions with kernel 3.0+
- **Not Recommended:** Windows, macOS (limited wireless capabilities)

### Hardware Requirements
- Wireless adapter with **monitor mode** support
- Minimum 4GB RAM
- 10GB free disk space

### Recommended WiFi Adapters
These adapters have excellent Linux support and monitor mode:
- **Alfa AWUS036NHA** (Atheros AR9271)
- **Alfa AWUS036ACH** (Realtek RTL8812AU)
- **TP-Link TL-WN722N v1** (Atheros AR9271)
- **Panda PAU09** (Ralink RT5572)

⚠️ Avoid v2/v3 versions of adapters - they often lack monitor mode support

## Installation Steps

### 1. Clone or Download Repository

```bash
cd /tmp
# Repository should be in network-security-toolkit/
cd network-security-toolkit
```

### 2. Install System Dependencies

#### For Debian/Ubuntu/Kali:
```bash
sudo apt update
sudo apt install -y \
    python3 \
    python3-pip \
    python3-venv \
    wireless-tools \
    aircrack-ng \
    iw \
    net-tools \
    tcpdump \
    libpcap-dev \
    build-essential \
    python3-dev
```

#### For Fedora/RHEL:
```bash
sudo dnf install -y \
    python3 \
    python3-pip \
    wireless-tools \
    aircrack-ng \
    iw \
    net-tools \
    tcpdump \
    libpcap-devel \
    gcc \
    python3-devel
```

#### For Arch Linux:
```bash
sudo pacman -S \
    python \
    python-pip \
    wireless_tools \
    aircrack-ng \
    iw \
    net-tools \
    tcpdump \
    libpcap \
    base-devel
```

### 3. Create Virtual Environment (Recommended)

```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

If you encounter issues with scapy:
```bash
pip install --upgrade scapy
```

### 5. Verify Installation

```bash
# Check Python packages
python3 -c "import scapy; print('Scapy:', scapy.__version__)"
python3 -c "import colorama; print('Colorama installed')"

# Check system tools
which iwconfig
which aircrack-ng
which tcpdump
```

### 6. Set Permissions

```bash
# Make scripts executable
chmod +x tools/*.py
chmod +x main.py
```

### 7. Test Wireless Capabilities

```bash
# Check wireless interfaces
sudo python tools/interface_check.py
```

Expected output:
```
[+] All Interfaces: lo, eth0, wlan0
[+] Wireless Interfaces: wlan0

Interface: wlan0
  MAC Address: XX:XX:XX:XX:XX:XX
  Monitor Mode: Supported ✓
```

### 8. Install Advanced Tools Dependencies (Optional)

For advanced offensive security tools, install additional dependencies:

#### hcxtools (PMKID attacks)
```bash
# Install from repository
sudo apt install hcxdumptool hcxtools

# Or compile from source (latest version)
git clone https://github.com/ZerBea/hcxdumptool.git
cd hcxdumptool
make
sudo make install

git clone https://github.com/ZerBea/hcxtools.git
cd hcxtools
make
sudo make install
```

#### Hashcat (password cracking)
```bash
# Install from repository
sudo apt install hashcat hashcat-data

# For latest version from source
git clone https://github.com/hashcat/hashcat.git
cd hashcat
make
sudo make install

# Install NVIDIA CUDA (for NVIDIA GPUs)
sudo apt install nvidia-cuda-toolkit

# Install OpenCL (for AMD GPUs)
sudo apt install ocl-icd-opencl-dev
```

#### Bettercap (network attack framework)
```bash
# Install from repository (may be outdated)
sudo apt install bettercap

# Or install latest from source
sudo apt install golang libpcap-dev libusb-1.0-0-dev libnetfilter-queue-dev
go install github.com/bettercap/bettercap@latest
sudo mv ~/go/bin/bettercap /usr/local/bin/
```

#### hostapd & dnsmasq (rogue AP)
```bash
sudo apt install hostapd dnsmasq

# Disable services (we'll run them manually)
sudo systemctl stop hostapd dnsmasq
sudo systemctl disable hostapd dnsmasq
```

#### Kismet (wardriving)
```bash
# Install from Kali repository
sudo apt install kismet

# Or install from source (latest)
wget https://www.kismetwireless.net/code/kismet-2023-07-R1.tar.xz
tar xf kismet-2023-07-R1.tar.xz
cd kismet-2023-07-R1
./configure
make
sudo make install
```

#### GPS Support (wardriving)
```bash
sudo apt install gpsd gpsd-clients python3-gps

# For USB GPS devices
sudo apt install setserial

# Test GPS
sudo gpsd /dev/ttyUSB0 -F /var/run/gpsd.sock
gpspipe -w -n 10
```

#### Verify Advanced Tools
```bash
# Check hcxdumptool
hcxdumptool --version

# Check hashcat
hashcat --version
hashcat -I  # List GPUs

# Check bettercap
bettercap --version

# Check hostapd
hostapd -v

# Check kismet
kismet --version

# Check gpsd
gpsd -V
```

## Troubleshooting

### Issue: "No wireless interfaces found"

**Solution:**
1. Check if wireless adapter is detected:
   ```bash
   lsusb  # For USB adapters
   iwconfig
   ```

2. If not detected, install drivers for your adapter

3. For common chipsets:
   ```bash
   # Realtek drivers
   sudo apt install realtek-rtl88xxau-dkms
   
   # Atheros drivers (usually built-in)
   # No action needed
   ```

### Issue: "Monitor mode not supported"

**Solution:**
1. Your adapter may not support monitor mode
2. Try a different adapter from the recommended list
3. Check driver compatibility

### Issue: "Permission denied" errors

**Solution:**
All tools require root privileges. Always use `sudo`:
```bash
sudo python tools/wifi_scanner.py --interface wlan0
```

### Issue: Python package installation failures

**Solution:**
```bash
# Upgrade pip
pip install --upgrade pip setuptools wheel

# Install dependencies one by one to identify issues
pip install scapy
pip install netaddr
# etc.

# For compilation errors, ensure dev tools are installed
sudo apt install python3-dev build-essential libpcap-dev
```

### Issue: "ModuleNotFoundError"

**Solution:**
Ensure you're in the virtual environment:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

## Post-Installation Setup

### 1. Configure Settings

Edit `config/settings.yaml` to customize:
- Default interface
- Scan parameters
- Logging preferences
- Report formats

### 2. Review Documentation

Before using the toolkit:
1. Read `docs/METHODOLOGY.md` for testing procedures
2. Review `docs/AUTHORIZATION_CHECKLIST.md`
3. Understand legal requirements in your jurisdiction

### 3. Test Basic Functionality

```bash
# Display help
python main.py --help

# Quick WiFi scan (30 seconds)
sudo python tools/wifi_scanner.py --interface wlan0 --duration 30
```

## Updating the Toolkit

```bash
# Activate virtual environment
source venv/bin/activate

# Update Python packages
pip install --upgrade -r requirements.txt

# Update MAC vendor database
python -c "from mac_vendor_lookup import MacLookup; MacLookup().update_vendors()"
```

## Uninstallation

```bash
# Deactivate virtual environment
deactivate

# Remove virtual environment
rm -rf venv/

# Remove the toolkit
cd ..
rm -rf network-security-toolkit/
```

## Next Steps

1. **Review legal requirements** in your jurisdiction
2. **Obtain proper authorization** before any security testing
3. **Complete authorization checklist** for each engagement
4. **Follow methodology guide** for professional assessments
5. **Practice in controlled environment** (your own network first)

## Support and Resources

- **Documentation:** See `docs/` directory
- **Examples:** See `docs/METHODOLOGY.md`
- **Issues:** Review error messages and check troubleshooting section

## Important Reminders

⚠️ **Legal Notice:**
- Only use on networks you own or have written authorization to test
- Unauthorized access is illegal in most jurisdictions
- Always follow responsible disclosure practices

🔒 **Security:**
- Keep toolkit updated
- Protect report data
- Secure any captured handshakes
- Follow data retention policies

📝 **Best Practices:**
- Document all testing activities
- Maintain authorization records
- Report findings professionally
- Respect privacy and confidentiality
