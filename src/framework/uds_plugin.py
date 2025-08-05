import logging
from framework.can_interface import CANMessage

class UDSPlugin:
    RECV_TIMEOUT = 2  # seconds
    def __init__(self, can_if, service, params):
        self.can_if = can_if
        self.service = service
        self.params = params
        self.tx_id = 0x7E0
        self.rx_id = 0x7E8

    def run(self):
        result = {'service': self.service, 'success': False, 'response': None}
        try:
            req = self.build_request()
            if not req:
                result['response'] = "Unknown service"
                return result

            req.debug(prefix="[UDSPlugin] Sending: ")
            self.can_if.send(req)
            resp = self.can_if.recv(timeout=self.RECV_TIMEOUT, filter_id=self.rx_id)

            if resp:
                resp.debug(prefix="[UDSPlugin] Received: ")
                if resp.arbitration_id == self.rx_id:
                    if resp.data[0] == (req.data[0] + 0x40):
                        result['success'] = True
                        result['response'] = f"{self.service} response: {resp.data.hex()}"
                    elif resp.data[0] == 0x7F and len(resp.data) >= 3 and resp.data[1] == req.data[0]:
                        result['success'] = False
                        result['response'] = f"Negative Response: {resp.data.hex()}"
                    else:
                        result['response'] = "No or invalid response"
                else:
                    result['response'] = "No or invalid response"
            else:
                result['response'] = "No or invalid response"

        except Exception as e:
            logging.error(f"UDSPlugin error: {e}")
            result['response'] = str(e)
        return result

    def build_request(self):
        if self.service == 'DiagnosticSessionControl':
            session = self.params.get('session', 'defaultSession')
            if isinstance(session, int):
                session_val = session
            elif isinstance(session, str):
                if session == 'defaultSession':
                    session_val = 0x01
                elif session == 'extendedSession':
                    session_val = 0x03
                else:
                    session_val = 0x02  # fallback for unknown string
            else:
                session_val = 0x01  # fallback
            return CANMessage(arbitration_id=self.tx_id, data=[0x10, session_val], is_extended_id=False)
        elif self.service == 'ReadDataByIdentifier':
            did = self.params.get('did', 0xF190)
            did_high = (did >> 8) & 0xFF
            did_low = did & 0xFF
            return CANMessage(arbitration_id=self.tx_id, data=[0x22, did_high, did_low], is_extended_id=False)
        elif self.service == 'SecurityAccess':
            level = self.params.get('level', 1)
            return CANMessage(arbitration_id=self.tx_id, data=[0x27, level], is_extended_id=False)
        elif self.service == 'ECUReset':
            reset_type = self.params.get('type', 1)
            return CANMessage(arbitration_id=self.tx_id, data=[0x11, reset_type], is_extended_id=False)
        elif self.service == 'TesterPresent':
            return CANMessage(arbitration_id=self.tx_id, data=[0x3E, 0x00], is_extended_id=False)
        elif self.service == 'ReadMemoryByAddress':
            address = self.params.get('address', 0x0000)
            size = self.params.get('size', 1)
            return CANMessage(arbitration_id=self.tx_id, data=[0x23, (address >> 24) & 0xFF, (address >> 16) & 0xFF, (address >> 8) & 0xFF, address & 0xFF, size], is_extended_id=False)
        elif self.service == 'WriteDataByIdentifier':
            did = self.params.get('did', 0xF190)
            data = self.params.get('data', [0xDE, 0xAD, 0xBE, 0xEF])
            did_high = (did >> 8) & 0xFF
            did_low = did & 0xFF
            return CANMessage(arbitration_id=self.tx_id, data=[0x2E, did_high, did_low] + data, is_extended_id=False)
        elif self.service == 'ClearDiagnosticInformation':
            group = self.params.get('group', 0xFFFFFF)
            return CANMessage(arbitration_id=self.tx_id, data=[0x14, (group >> 16) & 0xFF, (group >> 8) & 0xFF, group & 0xFF], is_extended_id=False)
        elif self.service == 'ReadDTCInformation':
            report_type = self.params.get('reportType', 0x02)
            dtc_status_mask = self.params.get('dtcStatusMask', 0xFF)
            return CANMessage(arbitration_id=self.tx_id, data=[0x19, report_type, dtc_status_mask], is_extended_id=False)
        elif self.service == 'InputOutputControlByIdentifier':
            did = self.params.get('did', 0x0100)
            control_param = self.params.get('controlParameter', 0x03)
            return CANMessage(arbitration_id=self.tx_id, data=[0x2F, (did >> 8) & 0xFF, did & 0xFF, control_param], is_extended_id=False)
        elif self.service == 'RoutineControl':
            routine_type = self.params.get('routineType', 0x01)
            routine_id = self.params.get('routineId', 0xFF00)
            return CANMessage(arbitration_id=self.tx_id, data=[0x31, routine_type, (routine_id >> 8) & 0xFF, routine_id & 0xFF], is_extended_id=False)
        elif self.service == 'CommunicationControl':
            control_type = self.params.get('controlType', 0x00)
            communication_type = self.params.get('communicationType', 0x03)
            return CANMessage(arbitration_id=self.tx_id, data=[0x28, control_type, communication_type], is_extended_id=False)
        else:
            return None