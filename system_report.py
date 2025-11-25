import psutil
import platform
import socket
import os
import webbrowser
import json
from datetime import datetime

# Utility: Format bytes properly
def get_size(bytes, suffix="B"):
    factor = 1024
    for unit in ["", "K", "M", "G", "T", "P"]:
        if bytes < factor:
            return f"{bytes:.2f}{unit}{suffix}"
        bytes /= factor

# Auto-detect System Info
def generate_system_info():
    print("Scanning system... Please wait.")
    
    # 1. System Information
    uname = platform.uname()
    system_info = {
        "System": uname.system,
        "Node Name": uname.node,
        "Release": uname.release,
        "Version": uname.version,
        "Machine": uname.machine,
        "Processor": uname.processor
    }

    # 2. CPU Information
    cpufreq = psutil.cpu_freq()
    cpu_info = {
        "Physical Cores": psutil.cpu_count(logical=False),
        "Total Cores": psutil.cpu_count(logical=True),
        "Max Frequency": f"{cpufreq.max:.2f}Mhz",
        "Current Frequency": f"{cpufreq.current:.2f}Mhz",
        "CPU Usage": f"{psutil.cpu_percent()}%"
    }

    # 3. Memory Information
    svmem = psutil.virtual_memory()
    memory_info = {
        "Total": get_size(svmem.total),
        "Available": get_size(svmem.available),
        "Used": get_size(svmem.used),
        "Percentage": f"{svmem.percent}%"
    }

    # 4. Disk Information
    disk_info = []
    partitions = psutil.disk_partitions()
    for partition in partitions:
        try:
            partition_usage = psutil.disk_usage(partition.mountpoint)
            disk_info.append({
                "Device": partition.device,
                "Mountpoint": partition.mountpoint,
                "File System": partition.fstype,
                "Total Size": get_size(partition_usage.total),
                "Used": get_size(partition_usage.used),
                "Free": get_size(partition_usage.free),
                "Percentage": f"{partition_usage.percent}%"
            })
        except PermissionError:
            continue

    # 5. Network Information
    try:
        hostname = socket.gethostname()
        ip_address = socket.gethostbyname(hostname)
    except:
        ip_address = "N/A"
    
    network_info = {
        "Hostname": hostname,
        "IP Address": ip_address
    }

    return {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "system": system_info,
        "cpu": cpu_info,
        "memory": memory_info,
        "disk": disk_info,
        "network": network_info
    }

# Manual Input System Info
def manual_input():
    print("\n--- Manual System Information Input ---")

    system = input("System (e.g., Windows 10): ")
    node = input("Device Name: ")
    release = input("Release (e.g., 10): ")
    version = input("Version: ")
    machine = input("Machine (e.g., x86_64): ")
    processor = input("Processor: ")

    physical_cores = input("Physical Cores: ")
    total_cores = input("Total Cores: ")
    max_freq = input("Max Frequency (MHz): ")
    curr_freq = input("Current Frequency (MHz): ")
    cpu_usage = input("CPU Usage (%): ")

    total_ram = input("Total RAM (e.g., 16GB): ")
    available_ram = input("Available RAM: ")
    used_ram = input("Used RAM: ")
    ram_percentage = input("RAM Usage (%): ")

    hostname = input("Hostname: ")
    ip_address = input("IP Address: ")

    # Disk info loop
    disk_info = []
    print("\nEnter Disk Information (Leave device empty to stop)")
    
    while True:
        device = input("\nDisk Device (e.g., C:\\): ")
        if device.strip() == "":
            break

        mount = input("Mountpoint: ")
        fs = input("File System: ")
        total = input("Total Size: ")
        used = input("Used: ")
        free = input("Free: ")
        percentage = input("Usage (%): ")

        disk_info.append({
            "Device": device,
            "Mountpoint": mount,
            "File System": fs,
            "Total Size": total,
            "Used": used,
            "Free": free,
            "Percentage": percentage + "%"
        })

    return {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "system": {
            "System": system,
            "Node Name": node,
            "Release": release,
            "Version": version,
            "Machine": machine,
            "Processor": processor
        },
        "cpu": {
            "Physical Cores": physical_cores,
            "Total Cores": total_cores,
            "Max Frequency": max_freq + "MHz",
            "Current Frequency": curr_freq + "MHz",
            "CPU Usage": cpu_usage + "%"
        },
        "memory": {
            "Total": total_ram,
            "Available": available_ram,
            "Used": used_ram,
            "Percentage": ram_percentage + "%"
        },
        "disk": disk_info,
        "network": {
            "Hostname": hostname,
            "IP Address": ip_address
        }
    }

# HTML row generator
def generate_rows(data_dict):
    html = ""
    for key, value in data_dict.items():
        html += f'<div class="data-row"><span class="label">{key}</span><span class="value">{value}</span></div>'
    return html

# Disk row generator
def generate_disk_rows(disk_list):
    html = ""
    for disk in disk_list:
        html += f"<h3>{disk['Device']} ({disk['Mountpoint']})</h3>"
        for key, value in disk.items():
            if key not in ['Device', 'Mountpoint']:
                html += f'<div class="data-row"><span class="label">{key}</span><span class="value">{value}</span></div>'
        html += "<hr style='border: 0; border-top: 1px dashed #ccc; margin: 15px 0;'>"
    return html

def create_html_report(data):
    json_data = json.dumps(data, indent=4)

    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8" />
        <title>System Diagnostic Report</title>
        <link rel="stylesheet" href="style.css">
    </head>
    <body>
        <div class="container">
            <h1>System Diagnostic Report</h1>
            <p style="text-align:center;color:#555;">Generated on: {data['generated_at']}</p>

            <div class="grid">
                <div class="card"><h2>Operating System</h2>{generate_rows(data['system'])}</div>
                <div class="card"><h2>Processor (CPU)</h2>{generate_rows(data['cpu'])}</div>
                <div class="card"><h2>Memory (RAM)</h2>{generate_rows(data['memory'])}</div>
                <div class="card"><h2>Network</h2>{generate_rows(data['network'])}</div>
            </div>

            <div class="card" style="margin-top:20px;">
                <h2>Storage Information</h2>
                {generate_disk_rows(data['disk'])}
            </div>

            <div class="btn-container">
                <button class="btn" onclick="downloadReport()">Download JSON</button>
                <button class="btn" onclick="window.print()">Save as PDF</button>
            </div>
        </div>

        <script>
            function downloadReport() {{
                const data = {json_data};
                const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(data, null, 4));
                const downloader = document.createElement('a');
                downloader.setAttribute("href", dataStr);
                downloader.setAttribute("download", "system_report.json");
                document.body.appendChild(downloader);
                downloader.click();
                downloader.remove();
            }}
        </script>
    </body>
    </html>
    """
    return html_content

# Menu system
def main_menu():
    print("\n=== System Diagnostic Tool ===")
    print("1. Auto-detect system information")
    print("2. Enter system information manually")
    print("3. Exit")

    choice = input("\nEnter your choice (1-3): ").strip()

    if choice == "1":
        print("\nAuto-detecting system information...\n")
        return generate_system_info()

    elif choice == "2":
        print("\nManual Input Mode Selected.\n")
        return manual_input()

    elif choice == "3":
        print("Exiting program...")
        exit()

    else:
        print("Invalid choice. Try again.\n")
        return main_menu()

# Main program
if __name__ == "__main__":
    data = main_menu()
    html_report = create_html_report(data)
    file_name = "computer_report.html"
    
    with open(file_name, "w", encoding="utf-8") as f:
        f.write(html_report)
    
    print(f"\nReport generated: {file_name}")
    try:
        webbrowser.open('file://' + os.path.realpath(file_name))
    except:
        print("Please open computer_report.html manually.")
