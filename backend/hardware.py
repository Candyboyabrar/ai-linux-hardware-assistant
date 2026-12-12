import platform
import psutil
import subprocess
import shutil
import json


# 1. CPU INFORMATION
def get_cpu_info():

    processor = "Unknown"

    try:
        with open("/proc/cpuinfo") as file:
            for line in file:
                if "model name" in line:
                    processor = line.split(":")[1].strip()
                    break
    except OSError:
        pass

    return {
        "processor": processor,
        "architecture": platform.machine(),
        "physical_cores": psutil.cpu_count(logical=False),
        "logical_cores": psutil.cpu_count(logical=True)
    }


# 2. RAM INFORMATION
def get_ram_info():

    memory = psutil.virtual_memory()

    return {
        "total_gb": round(memory.total / (1024 ** 3), 2),
        "available_gb": round(memory.available / (1024 ** 3), 2),
        "used_percent": memory.percent
    }


# 3. GPU INFORMATION
def get_gpu_info():

    if not shutil.which("lspci"):
        return {"error": "lspci not installed"}

    try:
        result = subprocess.run(
            ["lspci"],
            capture_output=True,
            text=True,
            check=True
        )

        gpu = []

        for line in result.stdout.splitlines():

            if any(item in line.lower() for item in [
                "vga compatible controller",
                "3d controller",
                "display controller"
            ]):
                gpu.append(line.split(": ", 1)[-1])

        return {"gpu": gpu}

    except subprocess.SubprocessError:
        return {"error": "GPU detection failed"}


# 4. STORAGE INFORMATION
def get_storage_info():

    if not shutil.which("lsblk"):
        return {"error": "lsblk not installed"}

    try:
        result = subprocess.run(
            ["lsblk", "-J", "-o",
             "NAME,TYPE,SIZE,ROTA,TRAN,MODEL"],
            capture_output=True,
            text=True,
            check=True
        )

        return json.loads(result.stdout)

    except (subprocess.SubprocessError, json.JSONDecodeError):
        return {"error": "Storage detection failed"}


# 5. DISK USAGE
def get_disk_info():

    disk = psutil.disk_usage("/")

    return {
        "total_gb": round(disk.total / (1024 ** 3), 2),
        "used_gb": round(disk.used / (1024 ** 3), 2),
        "free_gb": round(disk.free / (1024 ** 3), 2),
        "usage_percent": disk.percent
    }


# 6. OPERATING SYSTEM
def get_os_info():

    try:
        distribution = platform.freedesktop_os_release().get(
            "PRETTY_NAME", "Unknown"
        )
    except (OSError, AttributeError):
        distribution = "Unknown"

    return {
        "system": platform.system(),
        "release": platform.release(),
        "architecture": platform.machine(),
        "distribution": distribution
    }


# 7. COMPLETE HARDWARE INFORMATION
def get_full_hardware_info():

    return {
        "cpu": get_cpu_info(),
        "ram": get_ram_info(),
        "gpu": get_gpu_info(),
        "storage": get_storage_info(),
        "disk": get_disk_info(),
        "operating_system": get_os_info()
    }


# MAIN PROGRAM
if __name__ == "__main__":

    print("\n===== AI LINUX HARDWARE ASSISTANT =====\n")

    hardware = get_full_hardware_info()

    print(json.dumps(hardware, indent=4))

    print("\n===== SCAN COMPLETED SUCCESSFULLY =====")
