import json
import logging
from rich.console import Console
from pathlib import Path

# Import python-can for CAN bus simulation
import can

console = Console()
logging.basicConfig(filename='logs/test_log.txt', level=logging.INFO)

def load_config():
    config_path = Path('configs/config.json')
    if not config_path.exists():
        console.print("[red]Config file not found.[/red]")
        return {}
    with open(config_path) as f:
        return json.load(f)

def run_tests():
    console.print("[bold green]Starting ECU test run...[/bold green]")
    config = load_config()
    if not config:
        return
    console.print(f"Loaded test config: {config}")

    # Initialize virtual CAN bus
    try:
        bus = can.interface.Bus(bustype='virtual')
        console.print("[cyan]Virtual CAN bus initialized.[/cyan]")
    except Exception as e:
        console.print(f"[red]Failed to initialize virtual CAN bus: {e}[/red]")
        return

    # Example: Send a test CAN message
    msg = can.Message(arbitration_id=0x123, data=[0x11, 0x22, 0x33, 0x44], is_extended_id=False)
    try:
        bus.send(msg)
        console.print(f"[yellow]Test CAN message sent: {msg}[/yellow]")
    except can.CanError as e:
        console.print(f"[red]Failed to send CAN message: {e}[/red]")

if __name__ == "__main__":
    run_tests()