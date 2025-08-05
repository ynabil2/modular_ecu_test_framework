
import logging
import queue
import time

class CANMessage:
    def __init__(self, arbitration_id, data, is_extended_id=False):
        self.arbitration_id = arbitration_id
        self.data = bytes(data)
        self.is_extended_id = is_extended_id
    def __repr__(self):
        return f"CANMessage(id=0x{self.arbitration_id:X}, data={self.data.hex()}, ext={self.is_extended_id})"

    def debug(self, prefix=""):
        print(f"{prefix}CANMessage: id=0x{self.arbitration_id:X}, data={self.data.hex()}, ext={self.is_extended_id}")

class CANInterface:
    _bus_queue = queue.Queue()

    def __init__(self, ecu_config):
        logging.info("Initialized in-memory CAN interface (queue-based)")

    def send(self, msg):
        CANInterface._bus_queue.put(msg)
        logging.info(f"Sent CAN message: {msg}")

    def recv(self, timeout=1, filter_id=None):
        """
        Receives messages from the bus, optionally filtering by arbitration_id.
        If filter_id is set, only returns messages with that arbitration_id.
        """
        end_time = time.time() + timeout
        while time.time() < end_time:
            try:
                msg = CANInterface._bus_queue.get(timeout=0.05)
                if filter_id is None or msg.arbitration_id == filter_id:
                    logging.info(f"Received CAN message: {msg}")
                    return msg
                # Otherwise, put it back for others
                CANInterface._bus_queue.put(msg)
            except queue.Empty:
                continue
        return None
