import subprocess
import signal
import os

processes = {}  # Dictionary to store subprocesses and their PIDs

def start_subprocess(command, process_name):
    """Starts a subprocess and stores its PID."""
    try:
        if isinstance(command, str):
            process = subprocess.Popen(command, shell=True)
        else:
            process = subprocess.Popen(command)

        processes[process_name] = process.pid
        print(f"Subprocess '{process_name}' (PID: {process.pid}) started for command: {command}")
        return process.pid
    except FileNotFoundError:
        print(f"Error: Command not found: {command}")
        return None
    except Exception as e:
        print(f"An error occurred: {e}")
        return None

def stop_subprocess(process_name):
    """Stops a subprocess by its name."""
    if process_name in processes:
        pid = processes[process_name]
        try:
            if os.name == 'nt':  # Windows
                subprocess.run(['taskkill', '/F', '/PID', str(pid)])
            else:  # Unix-like systems
                os.kill(pid, signal.SIGTERM)  # or signal.SIGKILL
            print(f"Subprocess '{process_name}' (PID: {pid}) stopped.")
            del processes[process_name]
        except OSError as e:
            print(f"Error stopping subprocess '{process_name}': {e}")
    else:
        print(f"Subprocess '{process_name}' not found.")

def list_running_processes():
    """Lists currently running subprocesses."""
    if processes:
        print("Running subprocesses:")
        for name, pid in processes.items():
            print(f"  {name}: PID {pid}")
    else:
        print("No subprocesses running.")

# Example Usage:

pid1 = start_subprocess("sleep 2 && echo 'Hellosssss' ", "sleep_process_1")
# pid2 = start_subprocess("ping -c 4 google.com", "ping_process")

list_running_processes()

import time #added to demonstrate stop functionality.
time.sleep(5) #allows the sleep and ping commands to run for a bit.

stop_subprocess("sleep_process_1")
stop_subprocess("ping_process")

list_running_processes() #List the remaining processes.