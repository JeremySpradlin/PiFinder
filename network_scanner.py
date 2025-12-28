"""
Network Scanner Module
Handles device discovery, port scanning, and network analysis
"""
import socket
import ipaddress
import netifaces
from scapy.all import ARP, Ether, srp
import nmap
from typing import List, Dict, Optional
import threading
from mac_vendor_lookup import MacLookup
import logging

logger = logging.getLogger(__name__)


class NetworkScanner:
    def __init__(self):
        logger.info("Initializing NetworkScanner...")

        logger.info("Creating nmap.PortScanner...")
        self.nm = nmap.PortScanner()
        logger.info("nmap.PortScanner created")

        logger.info("Creating MacLookup...")
        self.mac_lookup = MacLookup()
        logger.info("MacLookup created")
        # Don't block on vendor update - use cached data
        # Call update_vendors_async() manually if you want fresh data

        logger.info("NetworkScanner initialized successfully")

    def get_local_network(self) -> Optional[str]:
        """Get the local network CIDR"""
        try:
            gateways = netifaces.gateways()
            default_gateway = gateways['default'][netifaces.AF_INET]
            interface = default_gateway[1]
            addrs = netifaces.ifaddresses(interface)
            ip_info = addrs[netifaces.AF_INET][0]
            ip = ip_info['addr']
            netmask = ip_info['netmask']

            # Calculate network CIDR
            network = ipaddress.IPv4Network(f"{ip}/{netmask}", strict=False)
            return str(network)
        except Exception as e:
            print(f"Error getting local network: {e}")
            return None

    def scan_network(self, network: str = None, progress_callback=None) -> List[Dict]:
        """
        Scan network for active devices
        Returns list of devices with IP, MAC, and hostname
        """
        if network is None:
            network = self.get_local_network()

        if network is None:
            return []

        devices = []

        try:
            # Create ARP request
            arp = ARP(pdst=network)
            ether = Ether(dst="ff:ff:ff:ff:ff:ff")
            packet = ether/arp

            # Send packet and receive response
            result = srp(packet, timeout=3, verbose=0)[0]

            total = len(result)
            for idx, sent_received in enumerate(result):
                received = sent_received[1]

                # Get hostname
                hostname = self.get_hostname(received.psrc)

                # Get MAC vendor
                vendor = self.get_mac_vendor(received.hwsrc)

                device = {
                    'ip': received.psrc,
                    'mac': received.hwsrc,
                    'hostname': hostname,
                    'vendor': vendor,
                    'ports': [],
                    'device_type': 'Unknown'
                }

                devices.append(device)

                if progress_callback:
                    progress_callback((idx + 1) / total)

        except Exception as e:
            print(f"Error scanning network: {e}")

        return devices

    def get_hostname(self, ip: str) -> str:
        """Get hostname from IP address"""
        try:
            hostname = socket.gethostbyaddr(ip)[0]
            return hostname
        except:
            return "Unknown"

    def get_mac_vendor(self, mac: str) -> str:
        """Get vendor from MAC address"""
        try:
            vendor = self.mac_lookup.lookup(mac)
            return vendor
        except:
            return "Unknown"

    def scan_ports(self, ip: str, ports: str = "1-1000", progress_callback=None) -> List[int]:
        """
        Scan common ports on a device
        Returns list of open ports
        """
        open_ports = []

        try:
            self.nm.scan(ip, ports, arguments='-sT')

            if ip in self.nm.all_hosts():
                for proto in self.nm[ip].all_protocols():
                    ports_info = self.nm[ip][proto].keys()
                    for port in ports_info:
                        if self.nm[ip][proto][port]['state'] == 'open':
                            open_ports.append(port)

            if progress_callback:
                progress_callback(1.0)

        except Exception as e:
            print(f"Error scanning ports for {ip}: {e}")

        return open_ports

    def detect_device_type(self, device: Dict) -> str:
        """
        Detect device type based on open ports and other info
        """
        ports = device.get('ports', [])
        vendor = device.get('vendor', '').lower()
        hostname = device.get('hostname', '').lower()

        # Router/Gateway
        if 80 in ports or 443 in ports or 8080 in ports:
            if 'router' in hostname or 'gateway' in hostname:
                return 'Router'

        # Printer
        if 9100 in ports or 631 in ports:
            return 'Printer'

        # Web Server
        if 80 in ports or 443 in ports or 8080 in ports or 8443 in ports:
            return 'Web Server'

        # NAS/Storage
        if 445 in ports or 139 in ports or 2049 in ports:
            return 'NAS/Storage'

        # Camera
        if 554 in ports or 'camera' in hostname or 'cam' in hostname:
            return 'Camera'

        # Smart TV
        if 'samsung' in vendor or 'lg' in vendor or 'sony' in vendor:
            if 'tv' in hostname:
                return 'Smart TV'

        # IoT Device
        if 'raspberry' in vendor or 'espressif' in vendor:
            return 'IoT Device'

        # Computer/Laptop
        if 22 in ports or 3389 in ports:
            return 'Computer'

        # Mobile Device
        if 'apple' in vendor or 'samsung' in vendor:
            return 'Mobile Device'

        return 'Unknown'
