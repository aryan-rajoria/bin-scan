import subprocess
import os
import random
import time

class OpenVPNManager:
    def __init__(self, config_folder, username, password):
        self.config_folder = config_folder
        self.username = username
        self.password = password
        self.process = None
        self.current_config = None

    def _get_random_config(self):
        config_files = [f for f in os.listdir(self.config_folder) if f.endswith(".ovpn")]
        if not config_files:
            raise ValueError("No .ovpn config files found in the specified folder.")
        return os.path.join(self.config_folder, random.choice(config_files))

    def start_openvpn(self):
        self.current_config = self._get_random_config()
        command = [
            "openvpn",
            "--config",
            self.current_config,
            "--auth-user-pass",
            "/dev/stdin",  # Use stdin for credentials
        ]

        try:
            self.process = subprocess.Popen(
                command,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            self.process.stdin.write(f"{self.username}\n{self.password}\n")
            self.process.stdin.close() # close stdin after feeding credentials.
            # Give openvpn some time to start. This may need adjustment.
            time.sleep(2)
            print(f"OpenVPN started with config: {self.current_config}")

        except FileNotFoundError:
            print("Error: openvpn command not found. Please ensure OpenVPN is installed and in your PATH.")
        except Exception as e:
            print(f"An error occurred during OpenVPN startup: {e}")

    def stop_and_restart_openvpn(self):
        if self.process:
            self.process.terminate()
            self.process.wait() # wait for termination
            print("OpenVPN stopped.")
        self.start_openvpn()

    def check_condition_and_restart(self, condition_function):
        """
        Check a condition using the provided function and restart OpenVPN if the condition is met.

        Args:
            condition_function: A function that returns True if the condition is met, False otherwise.
        """
        if condition_function():
            self.stop_and_restart_openvpn()
        else:
            print("Condition not met, OpenVPN remains running.")


# Example usage:
def my_condition():
    # Replace with your actual condition check
    # For example, check if a certain file exists, or if a network connection is down.
    # Here is a fake condition for testing that returns true every 10 runs.
    global condition_counter
    condition_counter +=1
    return (condition_counter % 10) == 0

condition_counter = 0

config_folder = "/path/to/your/openvpn/configs" # Replace with your config folder path
username = "your_username"
password = "your_password"

manager = OpenVPNManager(config_folder, username, password)
manager.start_openvpn()

# Simulate a loop where you periodically check the condition
for _ in range(20):
    time.sleep(5)  # Simulate some time passing
    manager.check_condition_and_restart(my_condition)