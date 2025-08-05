
# Modular ECU Test Framework

A professional, modular, and simulation-based Python project for automotive ECU validation and testing. Designed to showcase:
- Automated CAN/UDS test case execution (config-driven and advanced pytest-based)
- ECU simulation (no hardware required)
- Plugin-based extensibility
- Modern reporting and logging (Markdown/JSON)
- GUI for test selection and execution

## Features
- In-memory CAN bus simulation (no hardware or Linux required)
- UDS test cases (Session Control, Read VIN, and more)
- Configurable via YAML (`configs/config.yaml`)
- Plugin support for custom tests
- ECU simulator for realistic responses
- Pytest integration for protocol/sequence/negative tests
- Unified recruiter/technical reviewer reporting in Markdown (`reports/test_report.md`)
- GUI for selecting and running both config and pytest-based tests

## How It Works
- Loads config and test cases from `configs/config.yaml`
- Starts an in-memory CAN bus and ECU simulator
- Runs UDS and plugin test cases (config-driven and pytest-based)
- Collects results and generates a unified Markdown/JSON report in `reports/`
- Logs all activity in `logs/test_log.txt`

## Quickstart
```sh
pip install -r requirements.txt
python src/main.py
# Or launch the GUI for interactive test selection
python src/test_gui.py
```

## Project Structure
```
configs/config.yaml         # Test and ECU config (no duplicate WriteDataByIdentifier)
src/framework/             # Core framework (CAN, UDS, simulator, report)
src/plugins/               # Custom test plugins
src/main.py                # CLI entry point
src/test_gui.py            # GUI entry point
reports/                   # Test reports (Markdown/JSON)
logs/                      # Test logs
tests/                     # Pytest-based protocol/sequence tests
```

## Example Config (YAML)
```yaml
ecu:
  name: DemoECU
  address: 0x7E0
  response_address: 0x7E8

uds_tests:
  - name: UDS_SessionControl
    service: DiagnosticSessionControl
    subfunctions: [0x01, 0x02, 0x03]
  - name: UDS_ECUReset
    service: ECUReset
    subfunctions: [0x01, 0x02]
  # ... more UDS tests ...
```


## Extending the Framework
- **Add new plugins:**
  - Create a new file in `src/plugins/` with a `Plugin` class implementing a `run()` method.
  - Reference your plugin in the YAML config under `uds_tests`.
- **Add new test cases:**
  - Add entries to `uds_tests` in `configs/config.yaml`.
- **Change ECU simulation:**
  - Edit `src/framework/ecu_simulator.py` to simulate new UDS services or custom logic.
- **Add/modify reports:**
  - Edit `src/framework/report.py` for custom reporting.

## How to Use
1. Clone the repo and install dependencies:
   ```sh
   pip install -r requirements.txt
   ```
2. Edit `configs/config.yaml` to define your ECU and test cases.
3. Run the framework:
   ```sh
   python src/main.py
   # Or launch the GUI
   python src/test_gui.py
   ```
4. View results in `reports/test_report.md` (Markdown) and logs in `logs/test_log.txt`.

## How to Add Your Own Test
- Create a new plugin in `src/plugins/` (see `custom_test.py` for an example).
- Add your test to the YAML config.
- Or add advanced protocol/sequence tests in `tests/` using pytest.
- Run the framework and check the unified Markdown report.

## Why This Project?
- Demonstrates real-world validation skills
- Mirrors open-source HIL tools (atopile/hil, opendut, EcuBus-Pro)

---

**Author:** Youssef Nabil — Embedded Software Engineer (Automotive, CAN, UDS, Python)