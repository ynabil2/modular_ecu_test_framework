import pytest
from framework.uds_plugin import UDSPlugin
from framework.can_interface import CANInterface
from framework.ecu_simulator import ECUSimulator

@pytest.fixture(scope="module")
def ecu_harness():
    """Sets up the virtual CAN bus and ECU simulator for the tests."""
    bus = CANInterface({})
    sim = ECUSimulator({}, bus) # Pass empty config, as it's not used yet
    yield bus, sim
    sim.stop()

def test_write_did_in_wrong_session(ecu_harness):
    """
    Tests that attempting to write a DID in the default session fails
    with the correct Negative Response Code (NRC).
    """
    bus, sim = ecu_harness
    sim.session = 0x01 # Ensure simulator is in the default session

    # Attempt to write DID 0xF190. This should fail.
    plugin = UDSPlugin(bus, "WriteDataByIdentifier", {"did": 0xF190, "data": [0xDE, 0xAD, 0xBE, 0xEF]})
    result = plugin.run()

    assert not result['success'], "Test should have failed but it succeeded."
    assert result['response'] is not None, "ECU did not send a response."
    
    # Expected response: 7F <SID> <NRC>
    # SID for WriteDataByIdentifier is 0x2E
    # NRC for conditionsNotCorrect / serviceNotSupportedInActiveSession is 0x7F
    expected_response_hex = "7f2e7f"
    assert expected_response_hex in result['response'].replace(" ", "").lower(), f"Expected NRC 0x7F, but got {result['response']}"

def test_write_did_in_correct_session(ecu_harness):
    """
    Tests that writing a DID succeeds after switching to the correct session.
    This demonstrates a valid test sequence.
    """
    bus, sim = ecu_harness
    sim.session = 0x01 # Start in default session


    # 1. Switch to Extended Diagnostic Session (0x03) -- required for WriteDataByIdentifier
    session_plugin = UDSPlugin(bus, "DiagnosticSessionControl", {"session": 0x03})
    session_result = session_plugin.run()
    
    assert session_result['success'], "Failed to change diagnostic session."
    assert sim.session == 0x03, f"ECU simulator did not switch to the correct session, got {sim.session}"

    # 2. Write DID 0xF190. This should now succeed.
    write_plugin = UDSPlugin(bus, "WriteDataByIdentifier", {"did": 0xF190, "data": [0xDE, 0xAD, 0xBE, 0xEF]})
    write_result = write_plugin.run()

    assert write_result['success'], f"Write failed unexpectedly with response: {write_result['response']}"
    assert write_result['response'] is not None, "ECU did not send a response."
    
    # Expected positive response: 6E <DID>
    # SID for positive response is 0x6E (0x2E + 0x40)
    expected_response_sid = "6e"
    assert expected_response_sid in write_result['response'].lower(), f"Expected positive response SID 0x6E, but got {write_result['response']}"
