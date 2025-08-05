import can
import udsoncan
from udsoncan.connections import PythonIsoTpConnection
import isotp
import time

# Set up a virtual CAN bus
bus = can.interface.Bus(bustype='virtual')

# Set up ISO-TP layer (UDS over CAN)
address = isotp.Address(isotp.AddressingMode.Normal_11bits, txid=0x7E0, rxid=0x7E8)
stack = isotp.CanStack(bus=bus, address=address)
conn = PythonIsoTpConnection(stack)

# Set up UDS client
with udsoncan.Client(conn, request_timeout=2) as client:
    try:
        print("Sending DiagnosticSessionControl (default session)...")
        response = client.change_session(udsoncan.services.DiagnosticSessionControl.Session.defaultSession)
        print(f"Response: {response}")

        print("Sending ReadDataByIdentifier (0xF190, VIN)...")
        response = client.read_data_by_identifier(0xF190)
        print(f"Response: {response}")
    except Exception as e:
        print(f"UDS request failed: {e}")

# Note: This example sends UDS requests, but without a UDS server running on the bus, there will be no response.
# For a full test, you would need to implement a UDS server or use a real/simulated ECU that responds to UDS requests.
