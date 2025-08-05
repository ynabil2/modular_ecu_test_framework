import threading
import time
import logging
from framework.can_interface import CANMessage

class ECUSimulator:
    def __init__(self, ecu_config, can_if):
        self.can_if = can_if
        self.running = True
        self.session = 0x01  # Default session
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.thread.start()
        logging.info("ECU Simulator started.")

    def run(self):
        while self.running:
            msg = self.can_if.recv(timeout=0.1)
            if msg and msg.arbitration_id == 0x7E0 and len(msg.data) > 0:
                sid = msg.data[0]
                # DiagnosticSessionControl (0x10)
                if sid == 0x10 and len(msg.data) == 2:
                    self.session = msg.data[1]
                    resp = CANMessage(arbitration_id=0x7E8, data=[0x50, self.session, 0x00, 0x32, 0x01, 0xF4, 0x00, 0x00], is_extended_id=False)
                    self.can_if.send(resp)
                # WriteDataByIdentifier (0x2E)
                elif sid == 0x2E:
                    if self.session != 0x03: # Require extended session
                        resp = CANMessage(arbitration_id=0x7E8, data=[0x7F, sid, 0x7F], is_extended_id=False) # Service Not Supported in Active Session
                        self.can_if.send(resp)
                    elif len(msg.data) > 3:
                        resp = CANMessage(arbitration_id=0x7E8, data=[0x6E, msg.data[1], msg.data[2]], is_extended_id=False)
                        self.can_if.send(resp)
                # Other services (simplified for brevity)
                elif sid == 0x11 and len(msg.data) == 2:
                    resp = CANMessage(arbitration_id=0x7E8, data=[0x51, msg.data[1]], is_extended_id=False)
                    self.can_if.send(resp)
                elif sid == 0x27 and len(msg.data) == 2:
                    level = msg.data[1]
                    resp = CANMessage(arbitration_id=0x7E8, data=[0x67, level, 0x12, 0x34], is_extended_id=False)
                    self.can_if.send(resp)
                elif sid == 0x28 and len(msg.data) == 3:
                    resp = CANMessage(arbitration_id=0x7E8, data=[0x68, msg.data[1]], is_extended_id=False)
                    self.can_if.send(resp)
                elif sid == 0x3E and len(msg.data) == 2:
                    resp = CANMessage(arbitration_id=0x7E8, data=[0x7E, 0x00], is_extended_id=False)
                    self.can_if.send(resp)
                elif sid == 0x22 and len(msg.data) == 3:
                    did_high = msg.data[1]
                    did_low = msg.data[2]
                    vin = b'VIN12345678901234'
                    resp_data = [0x62, did_high, did_low] + list(vin[:7])
                    self.can_if.send(CANMessage(arbitration_id=0x7E8, data=resp_data, is_extended_id=False))
                elif sid == 0x23 and len(msg.data) == 6:
                    resp_data = [0x63] + [0xDE, 0xAD, 0xBE, 0xEF]
                    resp = CANMessage(arbitration_id=0x7E8, data=resp_data, is_extended_id=False)
                    self.can_if.send(resp)
                elif sid == 0x14 and len(msg.data) == 4:
                    resp = CANMessage(arbitration_id=0x7E8, data=[0x54], is_extended_id=False)
                    self.can_if.send(resp)
                elif sid == 0x19 and len(msg.data) == 3:
                    resp = CANMessage(arbitration_id=0x7E8, data=[0x59, msg.data[1], 0x00, 0x00], is_extended_id=False)
                    self.can_if.send(resp)
                elif sid == 0x2F and len(msg.data) == 4:
                    resp = CANMessage(arbitration_id=0x7E8, data=[0x6F, msg.data[1], msg.data[2]], is_extended_id=False)
                    self.can_if.send(resp)
                elif sid == 0x31 and len(msg.data) == 4:
                    resp = CANMessage(arbitration_id=0x7E8, data=[0x71, msg.data[1], msg.data[2], msg.data[3]], is_extended_id=False)
                    self.can_if.send(resp)
            time.sleep(0.01)

    def stop(self):
        self.running = False
        self.thread.join()
        logging.info("ECU Simulator stopped.")