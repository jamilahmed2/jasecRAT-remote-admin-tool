import psutil
import platform
import GPUtil
import wmi  # Windows only
import subprocess
from datetime import datetime
import json

class EnhancedSystemMonitor:
    def __init__(self):
        self.hardware_log = []
        self.performance_data = []
        
    def get_comprehensive_hardware_info(self):
        """Get complete hardware inventory"""
        try:
            # CPU Information
            cpu_info = {
                'physical_cores': psutil.cpu_count(logical=False),
                'total_cores': psutil.cpu_count(logical=True),
                'max_frequency': psutil.cpu_freq().max if psutil.cpu_freq() else None,
                'current_frequency': psutil.cpu_freq().current if psutil.cpu_freq() else None,
                'cpu_usage': psutil.cpu_percent(interval=1),
                'per_core_usage': psutil.cpu_percent(percpu=True, interval=1)
            }
            
            # Memory Information
            memory = psutil.virtual_memory()
            memory_info = {
                'total': memory.total,
                'available': memory.available,
                'used': memory.used,
                'percentage': memory.percent,
                'swap_total': psutil.swap_memory().total,
                'swap_used': psutil.swap_memory().used
            }
            
            # Disk Information
            disks = []
            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    disks.append({
                        'device': partition.device,
                        'mountpoint': partition.mountpoint,
                        'file_system': partition.fstype,
                        'total_size': usage.total,
                        'used': usage.used,
                        'free': usage.free,
                        'percentage': usage.percent
                    })
                except:
                    continue
            
            # GPU Information
            gpus = []
            try:
                for gpu in GPUtil.getGPUs():
                    gpus.append({
                        'name': gpu.name,
                        'load': gpu.load * 100,
                        'memory_used': gpu.memoryUsed,
                        'memory_total': gpu.memoryTotal,
                        'temperature': gpu.temperature,
                        'uuid': gpu.uuid
                    })
            except:
                pass
            
            # Network Information
            network = psutil.net_io_counters()
            network_info = {
                'bytes_sent': network.bytes_sent,
                'bytes_recv': network.bytes_recv,
                'packets_sent': network.packets_sent,
                'packets_recv': network.packets_recv
            }
            
            # Battery Information
            battery_info = {}
            try:
                battery = psutil.sensors_battery()
                if battery:
                    battery_info = {
                        'percent': battery.percent,
                        'power_plugged': battery.power_plugged,
                        'time_left': battery.secsleft if battery.secsleft != psutil.POWER_TIME_UNLIMITED else None
                    }
            except:
                pass
            
            # Temperature Information
            temperatures = {}
            try:
                temps = psutil.sensors_temperatures()
                for name, entries in temps.items():
                    temperatures[name] = [{'label': entry.label, 'current': entry.current} 
                                        for entry in entries]
            except:
                pass
            
            return {
                'timestamp': datetime.now().isoformat(),
                'cpu': cpu_info,
                'memory': memory_info,
                'disks': disks,
                'gpus': gpus,
                'network': network_info,
                'battery': battery_info,
                'temperatures': temperatures,
                'platform': {
                    'system': platform.system(),
                    'version': platform.version(),
                    'architecture': platform.architecture(),
                    'processor': platform.processor(),
                    'hostname': platform.node()
                }
            }
        except Exception as e:
            return {'error': str(e)}
    
    def get_peripheral_devices(self):
        """Detect peripheral devices (Windows only for now)"""
        peripherals = []
        try:
            if platform.system() == "Windows":
                c = wmi.WMI()
                # USB Devices
                for usb in c.Win32_USBControllerDevice():
                    peripherals.append({
                        'type': 'USB',
                        'description': usb.Dependent.PNPClass,
                        'name': usb.Dependent.Name
                    })
                # Printers
                for printer in c.Win32_Printer():
                    peripherals.append({
                        'type': 'Printer',
                        'name': printer.Name,
                        'status': printer.PrinterStatus
                    })
        except:
            pass
        return peripherals
    
    def get_installed_software(self):
        """Get installed software list"""
        software_list = []
        try:
            if platform.system() == "Windows":
                import winreg
                # Read from registry
                reg_paths = [
                    r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
                    r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"
                ]
                
                for reg_path in reg_paths:
                    try:
                        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, reg_path)
                        for i in range(winreg.QueryInfoKey(key)[0]):
                            try:
                                subkey_name = winreg.EnumKey(key, i)
                                subkey = winreg.OpenKey(key, subkey_name)
                                name = winreg.QueryValueEx(subkey, "DisplayName")[0]
                                try:
                                    version = winreg.QueryValueEx(subkey, "DisplayVersion")[0]
                                except:
                                    version = "Unknown"
                                software_list.append({
                                    'name': name,
                                    'version': version,
                                    'install_date': self._get_install_date(subkey)
                                })
                            except:
                                continue
                    except:
                        continue
        except:
            pass
        return software_list
    
    def _get_install_date(self, subkey):
        """Get software install date from registry"""
        try:
            if platform.system() == "Windows":
                import winreg
                install_date = winreg.QueryValueEx(subkey, "InstallDate")[0]
                return install_date
        except:
            return "Unknown"