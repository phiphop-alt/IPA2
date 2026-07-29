import re
from netmiko import ConnectHandler

KEY_PATH = "/home/devasc/.ssh/id_rsa"

r1_device = {
    "device_type": "cisco_ios",
    "host": "172.31.27.4",
    "username": "admin",
    "use_keys": True,
    "key_file": KEY_PATH,
}

r2_device = {
    "device_type": "cisco_ios",
    "host": "172.31.27.5",
    "username": "admin",
    "use_keys": True,
    "key_file": KEY_PATH,
}

routers = [
    {"info": r1_device, "name": "R1-P"},
    {"info": r2_device, "name": "R2-P"}
]

def check_router_status(device_info, device_name):
    print(f" Checking Status for {device_name} ({device_info['host']})")
    
    try:
        net_connect = ConnectHandler(**device_info)
        
        version_output = net_connect.send_command("show version")
        uptime_match = re.search(r"uptime is (.+)", version_output)
        uptime = uptime_match.group(1) if uptime_match else "Unknown"
        print(f" Device Uptime: {uptime}\n")
        
        int_desc_output = net_connect.send_command("show interfaces description")

        lines = int_desc_output.splitlines()

        interface_regex = r"^([A-Za-z0-9\/\.]+)\s+(\S+(?:\s+\S+)*)\s+(\S+)"

        active = []
        inactive = []

        for line in lines:
            match = re.search(interface_regex, line.strip())
            if match:
                interface = match.group(1)
                status = match.group(2)
                protocol = match.group(3)

                if status == "up" and protocol == "up":
                    active.append((interface, status, protocol))
                else:
                    inactive.append((interface, status, protocol))

        print("\nActive Interfaces")
        print(f"{'Interface':<20} {'Status':<10} {'Protocol':<10}")
        print("-"*45)

        for i in active:
            print(f"{i[0]:<20} {i[1]:<10} {i[2]:<10}")

        print("\nInactive Interfaces")
        print(f"{'Interface':<20} {'Status':<20} {'Protocol':<10}")
        print("-"*55)

        for i in inactive:
            print(f"{i[0]:<20} {i[1]:<20} {i[2]:<10}")

        print("\nSummary")
        print(f"Active Interfaces   : {len(active)}")
        print(f"Inactive Interfaces : {len(inactive)}")
                
        if active_count == 0:
            print("No active interfaces found.")
            
        net_connect.disconnect()
        
    except Exception as e:
        print(f"Failed to connect or check {device_name}: {e}")

if __name__ == "__main__":
    for router in routers:
        check_router_status(router["info"], router["name"])