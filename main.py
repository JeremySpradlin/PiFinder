"""
PiFinder - Modern Network Scanner
A beautiful network scanning tool with Material Design 3 UI
"""
import flet as ft
try:
    from flet import icons
except ImportError:
    # Older Flet version - icons are strings
    class icons:
        ROUTER = "router"
        REFRESH = "refresh"
        LOCATION_ON = "location_on"
        FINGERPRINT = "fingerprint"
        DNS = "dns"
        BUSINESS = "business"
        PRINT = "print"
        WEB = "web"
        STORAGE = "storage"
        VIDEOCAM = "videocam"
        TV = "tv"
        DEVICES_OTHER = "devices_other"
        COMPUTER = "computer"
        SMARTPHONE = "smartphone"
        DEVICE_UNKNOWN = "device_unknown"

from network_scanner import NetworkScanner
import threading
import time
import logging

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PiFinder:
    def __init__(self, page: ft.Page):
        logger.info("Initializing PiFinder...")
        self.page = page

        logger.info("Creating NetworkScanner...")
        try:
            self.scanner = NetworkScanner()
            logger.info("NetworkScanner created successfully")
        except Exception as e:
            logger.error(f"Error creating NetworkScanner: {e}", exc_info=True)
            raise

        self.devices = []
        self.selected_device = None
        self.scanning = False

        # Configure page
        logger.info("Configuring page...")
        self.page.title = "PiFinder - Network Scanner"
        self.page.theme_mode = ft.ThemeMode.DARK
        self.page.padding = 0
        self.page.window_width = 1200
        self.page.window_height = 800

        # UI Components
        logger.info("Creating UI components...")
        self.device_cards = []
        self.scan_progress = ft.ProgressBar(visible=False, width=400)
        self.scan_status = ft.Text("Ready to scan", size=14, color="#9E9E9E")
        self.device_count = ft.Text("0 devices found", size=16, weight=ft.FontWeight.BOLD)
        self.device_list_column = ft.Column([], spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)

        # Detail panel components
        self.detail_title = ft.Text("Select a device", size=24, weight=ft.FontWeight.BOLD)
        self.detail_content = ft.Column([], spacing=15, scroll=ft.ScrollMode.AUTO, expand=True)

        logger.info("Building UI...")
        self.build_ui()
        logger.info("PiFinder initialization complete")

    def build_ui(self):
        """Build the main UI"""
        logger.info("Building header...")

        # Header
        header = ft.Container(
            content=ft.Row([
                ft.Icon(icons.ROUTER, size=40, color="#42A5F5"),
                ft.Column([
                    ft.Text("PiFinder", size=28, weight=ft.FontWeight.BOLD),
                    ft.Text("Network Device Scanner", size=14, color="#BDBDBD"),
                ], spacing=0),
                ft.Container(expand=True),
                ft.IconButton(
                    icon=icons.REFRESH,
                    icon_size=30,
                    tooltip="Scan Network",
                    on_click=self.start_scan,
                    bgcolor="#1976D2",
                    icon_color="#FFFFFF",
                ),
            ], alignment=ft.MainAxisAlignment.START),
            padding=20,
            bgcolor="#1E1E1E",
        )

        # Scan status section
        scan_status_section = ft.Container(
            content=ft.Column([
                ft.Row([
                    self.device_count,
                    ft.Container(expand=True),
                    self.scan_status,
                ]),
                self.scan_progress,
            ], spacing=10),
            padding=20,
        )

        # Device list panel
        device_list_panel = ft.Container(
            content=ft.Column([
                ft.Text("Devices", size=20, weight=ft.FontWeight.BOLD),
                ft.Divider(),
                self.device_list_column,
            ], spacing=10),
            padding=20,
            bgcolor="#1E1E1E",
            border_radius=10,
            expand=True,
        )

        # Detail panel
        detail_panel = ft.Container(
            content=ft.Column([
                self.detail_title,
                ft.Divider(),
                self.detail_content,
            ], spacing=10),
            padding=20,
            bgcolor="#1E1E1E",
            border_radius=10,
            expand=True,
        )

        # Main layout
        main_content = ft.Row([
            ft.Container(
                content=device_list_panel,
                width=400,
            ),
            ft.Container(
                content=detail_panel,
                expand=True,
            ),
        ], spacing=20, expand=True)

        # Add all to page
        logger.info("Adding components to page...")
        self.page.add(
            ft.Column([
                header,
                scan_status_section,
                ft.Container(
                    content=main_content,
                    padding=20,
                    expand=True,
                ),
            ], spacing=0, expand=True)
        )
        logger.info("UI build complete")

    def start_scan(self, e):
        """Start network scan in background thread"""
        if self.scanning:
            return

        self.scanning = True
        self.scan_progress.visible = True
        self.scan_status.value = "Scanning network..."
        self.device_list_column.controls.clear()
        self.devices = []
        self.page.update()

        # Run scan in thread
        thread = threading.Thread(target=self.perform_scan)
        thread.daemon = True
        thread.start()

    def perform_scan(self):
        """Perform the actual network scan"""
        try:
            # Get network info
            network = self.scanner.get_local_network()
            self.scan_status.value = f"Scanning {network}..."
            self.page.update()

            # Scan network
            def progress_callback(progress):
                self.scan_progress.value = progress
                self.page.update()

            devices = self.scanner.scan_network(network, progress_callback)
            self.devices = devices

            # Update UI
            self.scan_status.value = "Scanning ports..."
            self.page.update()

            # Scan ports for each device
            for idx, device in enumerate(devices):
                ports = self.scanner.scan_ports(device['ip'], "20-443")
                device['ports'] = ports
                device['device_type'] = self.scanner.detect_device_type(device)

                self.scan_progress.value = (idx + 1) / len(devices)
                self.page.update()

            # Update device list
            self.update_device_list()

            # Update status
            self.scan_status.value = f"Scan complete - Found {len(devices)} devices"
            self.device_count.value = f"{len(devices)} devices found"
            self.scan_progress.visible = False
            self.scanning = False
            self.page.update()

        except Exception as e:
            self.scan_status.value = f"Error: {str(e)}"
            self.scan_progress.visible = False
            self.scanning = False
            self.page.update()

    def update_device_list(self):
        """Update the device list UI"""
        self.device_list_column.controls.clear()

        for device in self.devices:
            card = self.create_device_card(device)
            self.device_list_column.controls.append(card)

        self.page.update()

    def create_device_card(self, device):
        """Create a card for a device"""
        # Get icon based on device type
        icon_map = {
            'Router': icons.ROUTER,
            'Printer': icons.PRINT,
            'Web Server': icons.WEB,
            'NAS/Storage': icons.STORAGE,
            'Camera': icons.VIDEOCAM,
            'Smart TV': icons.TV,
            'IoT Device': icons.DEVICES_OTHER,
            'Computer': icons.COMPUTER,
            'Mobile Device': icons.SMARTPHONE,
            'Unknown': icons.DEVICE_UNKNOWN,
        }

        icon = icon_map.get(device['device_type'], icons.DEVICE_UNKNOWN)

        card = ft.Container(
            content=ft.Row([
                ft.Icon(icon, size=30, color="#42A5F5"),
                ft.Column([
                    ft.Text(device['hostname'], size=16, weight=ft.FontWeight.BOLD),
                    ft.Text(device['ip'], size=12, color="#BDBDBD"),
                ], spacing=2),
            ], spacing=15),
            padding=15,
            bgcolor="#2C2C2C",
            border_radius=8,
            on_click=lambda e, d=device: self.show_device_details(d),
            ink=True,
        )

        return card

    def show_device_details(self, device):
        """Show detailed information about a device"""
        self.selected_device = device
        self.detail_title.value = device['hostname']

        # Get icon
        icon_map = {
            'Router': icons.ROUTER,
            'Printer': icons.PRINT,
            'Web Server': icons.WEB,
            'NAS/Storage': icons.STORAGE,
            'Camera': icons.VIDEOCAM,
            'Smart TV': icons.TV,
            'IoT Device': icons.DEVICES_OTHER,
            'Computer': icons.COMPUTER,
            'Mobile Device': icons.SMARTPHONE,
            'Unknown': icons.DEVICE_UNKNOWN,
        }

        icon = icon_map.get(device['device_type'], icons.DEVICE_UNKNOWN)

        # Build detail view
        self.detail_content.controls.clear()
        self.detail_content.controls.extend([
            # Device icon and type
            ft.Container(
                content=ft.Row([
                    ft.Icon(icon, size=60, color="#42A5F5"),
                    ft.Column([
                        ft.Text(device['device_type'], size=20, weight=ft.FontWeight.BOLD),
                        ft.Text(device['vendor'], size=14, color="#BDBDBD"),
                    ], spacing=5),
                ], spacing=20),
                padding=20,
                bgcolor="#2C2C2C",
                border_radius=10,
            ),

            # Network Information
            ft.Text("Network Information", size=18, weight=ft.FontWeight.BOLD),
            self.create_info_row("IP Address", device['ip'], icons.LOCATION_ON),
            self.create_info_row("MAC Address", device['mac'], icons.FINGERPRINT),
            self.create_info_row("Hostname", device['hostname'], icons.DNS),
            self.create_info_row("Vendor", device['vendor'], icons.BUSINESS),

            # Ports
            ft.Text("Open Ports", size=18, weight=ft.FontWeight.BOLD),
            self.create_ports_section(device['ports']),
        ])

        self.page.update()

    def create_info_row(self, label, value, icon):
        """Create an information row"""
        return ft.Container(
            content=ft.Row([
                ft.Icon(icon, size=20, color="#42A5F5"),
                ft.Text(f"{label}:", size=14, weight=ft.FontWeight.W_500, width=120),
                ft.Text(value, size=14, color="#E0E0E0"),
            ], spacing=10),
            padding=10,
            bgcolor="#2C2C2C",
            border_radius=8,
        )

    def create_ports_section(self, ports):
        """Create ports display section"""
        if not ports:
            return ft.Container(
                content=ft.Text("No open ports detected", color="#9E9E9E"),
                padding=10,
                bgcolor="#2C2C2C",
                border_radius=8,
            )

        port_chips = []
        for port in sorted(ports):
            chip = ft.Container(
                content=ft.Text(str(port), size=14),
                padding=ft.padding.symmetric(horizontal=12, vertical=6),
                bgcolor="#1976D2",
                border_radius=20,
            )
            port_chips.append(chip)

        return ft.Container(
            content=ft.Row(port_chips, spacing=8, wrap=True),
            padding=10,
            bgcolor="#2C2C2C",
            border_radius=8,
        )


def main(page: ft.Page):
    logger.info("Main function called, creating PiFinder app...")
    try:
        app = PiFinder(page)
        logger.info("App created successfully")
    except Exception as e:
        logger.error(f"Error in main: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    logger.info("Starting PiFinder application...")
    # Try web view instead of desktop - more reliable
    ft.app(target=main, view=ft.AppView.WEB_BROWSER)
