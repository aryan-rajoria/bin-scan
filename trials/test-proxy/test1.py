import subprocess

def start_subprocess_nonblocking(command):
    """
    Starts a subprocess without waiting for it to complete.

    Args:
        command: A string or list representing the command to execute.
    """
    try:
        if isinstance(command, str):
            subprocess.Popen(command, shell=True)  # Using shell=True for string commands
        else:
            subprocess.Popen(command) # List of commands
        print(f"Subprocess started for command: {command}")
    except FileNotFoundError:
        print(f"Error: Command not found: {command}")
    except Exception as e:
        print(f"An error occurred: {e}")

# Example usage (replace with your command)
command_to_run = ["sleep", "10"] # Example command that waits 10 seconds.
#command_to_run = "sleep 10" #Example using a string.
start_subprocess_nonblocking(command_to_run)

command_to_run2 = ["ls", "-l"] #List example
start_subprocess_nonblocking(command_to_run2)

command_to_run3 = "ping -c 4 google.com" #String example
start_subprocess_nonblocking(command_to_run3)

print("Main program continues to execute...")