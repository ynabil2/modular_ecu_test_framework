import sys
import os
import argparse
with open(os.path.join(os.path.dirname(__file__), '..', 'python_path.txt'), 'a') as f:
    f.write(sys.executable + '\n')
import yaml
from pathlib import Path
from framework.can_interface import CANInterface
from framework.uds_plugin import UDSPlugin
from framework.ecu_simulator import ECUSimulator
from framework.report import Report
import importlib
import logging
import time

CONFIG_PATH = Path(__file__).parent.parent / 'configs' / 'config.yaml'
LOG_PATH = Path(__file__).parent.parent / 'logs' / 'test_log.txt'
REPORT_PATH = Path(__file__).parent.parent / 'reports' / 'test_report.json'

logging.basicConfig(filename=LOG_PATH, level=logging.INFO)

def load_config():
    with open(CONFIG_PATH) as f:
        return yaml.safe_load(f)

def main():
    parser = argparse.ArgumentParser(description='Run ECU tests.')
    parser.add_argument('--tests', nargs='+', help='Run specific tests by name')
    args = parser.parse_args()

    config = load_config()
    can_if = CANInterface(config['ecu'])
    ecu_sim = ECUSimulator(config['ecu'], can_if)
    time.sleep(0.5)
    report = Report(REPORT_PATH)

    tests_to_run = config['uds_tests']
    if args.tests:
        tests_to_run = [t for t in tests_to_run if t['name'] in args.tests]

    for test in tests_to_run:
        if 'plugin' in test:
            plugin_mod = importlib.import_module(f"plugins.{test['plugin']}")
            plugin = plugin_mod.Plugin(can_if, test.get('params', {}))
            result = plugin.run()
        else:
            service = test['service']
            params = {}
            if service == 'DiagnosticSessionControl':
                params['subfunctions'] = test.get('subfunctions', [])
            elif service == 'ECUReset':
                params['subfunctions'] = test.get('subfunctions', [])
            elif service == 'SecurityAccess':
                params['levels'] = test.get('levels', [])
            elif service == 'CommunicationControl':
                params['subfunctions'] = test.get('subfunctions', [])
            elif service == 'TesterPresent':
                params['subfunction'] = test.get('subfunction', 0x00)
            elif service == 'ReadDataByIdentifier':
                params['dids'] = test.get('dids', [])
            elif service == 'ReadMemoryByAddress':
                params['address'] = test.get('address')
                params['size'] = test.get('size')
            elif service == 'WriteDataByIdentifier':
                params['did'] = test.get('did')
                params['value'] = test.get('value')
            elif service == 'ClearDiagnosticInformation':
                params['group'] = test.get('group')
            elif service == 'ReadDTCInformation':
                params['subfunctions'] = test.get('subfunctions', [])
            elif service == 'InputOutputControlByIdentifier':
                params['did'] = test.get('did')
                params['control'] = test.get('control')
            elif service == 'RoutineControl':
                params['subfunctions'] = test.get('subfunctions', [])
                params['routine_id'] = test.get('routine_id')
                params['routine_data'] = test.get('routine_data')
            uds = UDSPlugin(can_if, service, params)
            uds.RECV_TIMEOUT = 2
            result = uds.run()
        report.add_result(test['name'], result)

    report.save()
    print(f"Test report saved to {REPORT_PATH}")

if __name__ == "__main__":
    main()
