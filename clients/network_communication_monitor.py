import psutil
import socket
import requests
from datetime import datetime
import json

class NetworkCommunicationMonitor:
    def __init__(self):
        self.network_log = []
        self.communication_log = []
        
    def get_comprehensive_network_info(self):
        """Get comprehensive network information"""
        try:
            # Network interfaces
            interfaces = []
            for interface_name, interface_addresses in psutil.net_if_addrs().items():
                interface_info = {
                    'name': interface_name,
                    'addresses': []
                }
                for address in interface_addresses:
                    interface_info['addresses'].append({
                        'family': str(address.family),
                        'address': address.address,
                        'netmask': address.netmask,
                        'broadcast': address.broadcast
                    })
                interfaces.append(interface_info)
            
            # Network connections
            connections = []
            for conn in psutil.net_connections():
                try:
                    connection_info = {
                        'fd': conn.fd,
                        'family': str(conn.family),
                        'type': str(conn.type),
                        'laddr': f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else None,
                        'raddr': f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else None,
                        'status': conn.status,
                        'pid': conn.pid
                    }
                    connections.append(connection_info)
                except:
                    continue
            
            # Bandwidth usage
            net_io = psutil.net_io_counters()
            bandwidth = {
                'bytes_sent': net_io.bytes_sent,
                'bytes_recv': net_io.bytes_recv,
                'packets_sent': net_io.packets_sent,
                'packets_recv': net_io.packets_recv
            }
            
            # Detect VPN (basic detection)
            vpn_detected = self.detect_vpn()
            
            return {
                'timestamp': datetime.now().isoformat(),
                'interfaces': interfaces,
                'connections': connections,
                'bandwidth': bandwidth,
                'vpn_detected': vpn_detected,
                'public_ip': self.get_public_ip()
            }
        except Exception as e:
            return {'error': str(e)}
    
    def detect_vpn(self):
        """Basic VPN detection"""
        try:
            # Check for common VPN processes
            vpn_processes = ['openvpn', 'wireguard', 'protonvpn', 'nordvpn', 'expressvpn']
            for process in psutil.process_iter(['name']):
                if any(vpn in process.info['name'].lower() for vpn in vpn_processes):
                    return True
            return False
        except:
            return False
    
    def get_public_ip(self):
        """Get public IP address"""
        try:
            response = requests.get('https://api.ipify.org', timeout=5)
            return response.text
        except:
            return "Unknown"
    
    def monitor_communication_apps(self):
        """Monitor communication applications"""
        communication_apps = {
            'slack': ['slack.exe'],
            'teams': ['teams.exe', 'msteams.exe'],
            'discord': ['discord.exe'],
            'zoom': ['zoom.exe'],
            'skype': ['skype.exe'],
            'whatsapp': ['whatsapp.exe']
        }
        
        active_apps = []
        for app_name, process_names in communication_apps.items():
            for process in psutil.process_iter(['name']):
                if process.info['name'].lower() in process_names:
                    active_apps.append(app_name)
                    break
        
        return {
            'timestamp': datetime.now().isoformat(),
            'active_communication_apps': active_apps
        }