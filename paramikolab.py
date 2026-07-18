import os
import paramiko

devices = [
    "172.31.27.1",  # R0
    "172.31.27.4",  # R1
    "172.31.27.5",  # R2
    "172.31.27.2",  # S0
    "172.31.27.3",  # S1
]

username = "admin"

home_dir = os.path.expanduser("~")
private_key_path = os.path.join(home_dir, ".ssh", "id_rsa")
my_key = paramiko.RSAKey.from_private_key_file(private_key_path, password=None)

for ip in devices:
    print(f"\n--- Connecting to {ip} ---")
    
    ssh_client = paramiko.SSHClient()
    
    ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:

        ssh_client.connect(
            hostname=ip,
            username=username,
            pkey=my_key,
            look_for_keys=False,
            allow_agent=False
        )
        print(f" Successfully logged in to {ip}")
        
        stdin, stdout, stderr = ssh_client.exec_command("show version")
        output = stdout.read().decode()
        
        stdin.close()
        stdout.close()
        stderr.close()
        
        if output:
            print(f"Device Response: {output.splitlines()[0]}")
            
    except Exception as e:
        print(f"Failed to connect to {ip}: {e}")
        
    finally:
        ssh_client.close()