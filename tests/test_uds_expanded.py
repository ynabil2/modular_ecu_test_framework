import pytest
from framework.uds_plugin import UDSPlugin
from framework.can_interface import CANInterface
from framework.ecu_simulator import ECUSimulator

@pytest.fixture(scope="module")
def ecu_harness():
    bus = CANInterface({})
    sim = ECUSimulator({}, bus) # Pass empty config
    yield bus, sim
    sim.stop()

@pytest.mark.parametrize("service, params, expected_response_sid", [
    ("DiagnosticSessionControl", {"session": "defaultSession"}, 0x50),
    ("ECUReset", {"type": 1}, 0x51),
    ("SecurityAccess", {"level": 1}, 0x67),
    ("TesterPresent", {}, 0x7E),
    ("ReadDataByIdentifier", {"did": 0xF190}, 0x62),
    ("ReadMemoryByAddress", {"address": 0x1000, "size": 4}, 0x63),
    # Removed WriteDataByIdentifier to avoid duplicate with session test
    ("ClearDiagnosticInformation", {"group": 0xFFFFFF}, 0x54),
    ("ReadDTCInformation", {"reportType": 2, "dtcStatusMask": 0xFF}, 0x59),
    ("InputOutputControlByIdentifier", {"did": 0x0100, "controlParameter": 3}, 0x6F),
    ("RoutineControl", {"routineType": 1, "routineId": 0xFF00}, 0x71),
    ("CommunicationControl", {"controlType": 0, "communicationType": 3}, 0x68),
])
def test_uds_service(ecu_harness, service, params, expected_response_sid):
    bus, sim = ecu_harness
    plugin = UDSPlugin(bus, service, params)
    result = plugin.run()
    assert result['success']
    assert result['response'] is not None
    response_bytes = bytes.fromhex(result['response'].split(": ")[-1])
    assert response_bytes[0] == expected_response_sid