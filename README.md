# PiFinder 🔍

A beautiful, modern network scanner with a sleek Material Design 3 interface built with Flet.

## Features ✨

- **Network Discovery**: Automatically scans your local network for all connected devices
- **Device Information**: Shows IP address, MAC address, hostname, and manufacturer
- **Port Scanning**: Detects open ports on each device
- **Smart Device Detection**: Automatically identifies device types (routers, printers, cameras, IoT devices, etc.)
- **Modern UI**: Clean, dark-themed interface with smooth animations
- **Real-time Progress**: Live scanning progress with visual feedback

## Installation

### Prerequisites

- Python 3.8 or higher
- Administrator/root privileges (required for network scanning)

### Setup

1. Clone or navigate to the project directory:
```bash
cd PiFinder
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

### Platform-Specific Notes

**macOS:**
- You may need to install nmap: `brew install nmap`
- Run with sudo: `sudo python main.py`

**Linux:**
- Install nmap: `sudo apt install nmap` (Debian/Ubuntu) or `sudo yum install nmap` (RHEL/CentOS)
- Run with sudo: `sudo python main.py`

**Windows:**
- Install Npcap from https://npcap.com/
- Run as Administrator

## Usage

1. Run the application:
```bash
# macOS/Linux
sudo python main.py

# Windows (run as Administrator)
python main.py
```

2. Click the refresh button (↻) in the top-right to start scanning

3. Wait for the scan to complete - you'll see:
   - Network discovery progress
   - Port scanning progress
   - List of discovered devices

4. Click on any device card to view detailed information:
   - Device type and vendor
   - IP and MAC addresses
   - Hostname
   - All open ports

## How It Works

1. **Network Discovery**: Uses ARP scanning to find all devices on your local network
2. **Port Scanning**: Scans common ports (20-443) on each device
3. **Device Classification**: Analyzes open ports and vendor information to identify device types
4. **MAC Lookup**: Queries MAC address database to identify device manufacturers

## Device Types Detected

- 🔀 Routers
- 🖨️ Printers
- 🌐 Web Servers
- 💾 NAS/Storage
- 📹 Cameras
- 📺 Smart TVs
- 🔌 IoT Devices
- 💻 Computers
- 📱 Mobile Devices

## Security Note

This tool requires elevated privileges to perform network scanning. Use responsibly and only on networks you own or have permission to scan.

## Troubleshooting

**"Permission denied" errors:**
- Make sure you're running with sudo (macOS/Linux) or as Administrator (Windows)

**No devices found:**
- Check your network connection
- Ensure your firewall isn't blocking ARP requests
- Try running with sudo/Administrator privileges

**Slow scanning:**
- Scanning large networks can take time
- Port scanning adds additional time per device
- Consider reducing the port range in `network_scanner.py` if needed

## License

MIT License - Feel free to use and modify as needed.
