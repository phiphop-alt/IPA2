from netmiko import ConnectHandler

KEY_PATH = "/home/devasc/.ssh/id_rsa"

s1_device = {
    "device_type": "cisco_ios",
    "host": "172.31.27.3",
    "username": "admin",
    "use_keys": True,
    "key_file": KEY_PATH,
    "disabled_algorithms": {"pubkeys": ["rsa-sha2-256", "rsa-sha2-512"]},
}

r1_device = {
    "device_type": "cisco_ios",
    "host": "172.31.27.4",
    "username": "admin",
    "use_keys": True,
    "key_file": KEY_PATH,
    "disabled_algorithms": {"pubkeys": ["rsa-sha2-256", "rsa-sha2-512"]},
}

r2_device = {
    "device_type": "cisco_ios",
    "host": "172.31.27.5",
    "username": "admin",
    "use_keys": True,
    "key_file": KEY_PATH,
    "disabled_algorithms": {"pubkeys": ["rsa-sha2-256", "rsa-sha2-512"]},
}

DEVASC_NET = "192.168.100.0" 
DEVASC_WILDCARD = "0.0.0.255"

s1_commands = [
    "vlan 101",
    "name control_data_plane",
    "exit",
    
    "interface gigabitEthernet 0/1",
    "switchport mode access",
    "switchport access vlan 101",
    
    "interface gigabitEthernet 1/1",
    "switchport mode access",
    "switchport access vlan 101",
    "exit",
    
    "access-list 10 permit 172.31.27.0 0.0.0.15",
    f"access-list 10 permit {DEVASC_NET} {DEVASC_WILDCARD}",
    "line vty 0 4",
    "access-class 10 in"
]

r1_commands = [
    "router ospf 1 vrf control-data",
    "network 172.16.1.0 0.0.0.255 area 0",
    "network 172.31.27.0 0.0.0.15 area 0",
    "exit",
    
    "access-list 10 permit 172.31.27.0 0.0.0.15",
    f"access-list 10 permit {DEVASC_NET} {DEVASC_WILDCARD}",
    "line vty 0 4",
    "access-class 10 in"
]

r2_commands = [
    "router ospf 1 vrf control-data",
    "network 172.16.1.0 0.0.0.255 area 0",
    "network 172.31.27.32 0.0.0.15 area 0",
    "default-information originate",
    "exit",
    
    "ip route vrf control-data 0.0.0.0 0.0.0.0 gigabitEthernet 0/3",

    "ip nat inside source list 1 interface GigabitEthernet0/3 vrf control-data overload"
    
    "access-list 1 permit 172.16.1.0 0.0.0.255",
    "access-list 1 permit 172.31.27.32 0.0.0.15",
    
    "access-list 10 permit 172.31.27.0 0.0.0.15",
    f"access-list 10 permit {DEVASC_NET} {DEVASC_WILDCARD}",
    "line vty 0 4",
    "access-class 10 in"
]

def deploy_config(device_info, config_commands, device_name):
    print(f"\n--- Deploying configuration to {device_name} ({device_info['host']}) ---")
    try:
        net_connect = ConnectHandler(**device_info)
        
        output = net_connect.send_config_set(config_commands)
        print(output)
        
        net_connect.send_command("write memory")
        print(f" Successfully configured {device_name} and saved to memory.")
        
        net_connect.disconnect()
    except Exception as e:
        print(f"Failed to configure {device_name}: {e}")

if __name__ == "__main__":
    deploy_config(s1_device, s1_commands, "S1-P")
    deploy_config(r1_device, r1_commands, "R1-P")
    deploy_config(r2_device, r2_commands, "R2-P")