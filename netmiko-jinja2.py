from netmiko import ConnectHandler
from jinja2 import Environment, FileSystemLoader

KEY_PATH = "/home/devasc/.ssh/id_rsa"
DEVASC_NET = "192.168.100.0"
DEVASC_WILDCARD = "0.0.0.255"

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
    env = Environment(loader=FileSystemLoader("templates"))
    
    network_devices = [
        {"info": s1_device, "name": "S1-P", "template_file": "s1.j2"},
        {"info": r1_device, "name": "R1-P", "template_file": "r1.j2"},
        {"info": r2_device, "name": "R2-P", "template_file": "r2.j2"}
    ]

    for device in network_devices:
        template = env.get_template(device["template_file"])
        
        rendered_config = template.render(
            devasc_net=DEVASC_NET, 
            devasc_wildcard=DEVASC_WILDCARD
        )
        
        config_commands = [line.strip() for line in rendered_config.splitlines() if line.strip()]
        
        deploy_config(device["info"], config_commands, device["name"])