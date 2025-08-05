import sys
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import os
from pathlib import Path
import subprocess
import yaml
import glob

REPORT_PATH = Path(__file__).parent.parent / 'reports' / 'test_report.md'
CONFIG_PATH = Path(__file__).parent.parent / 'configs' / 'config.yaml'
LOG_PATH = Path(__file__).parent.parent / 'logs' / 'test_log.txt'

class TestGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Modular ECU Test Framework")
        self.root.geometry("800x600")
        self.setup_widgets()
        self.clear_logs_on_startup()

    def get_test_names(self):
        # Get tests from config.yaml
        with open(CONFIG_PATH) as f:
            config = yaml.safe_load(f)
        config_tests = [test['name'] for test in config['uds_tests']]

        # Get tests from tests directory
        test_files = glob.glob(str(Path(__file__).parent.parent / 'tests' / 'test_*.py'))
        pytest_tests = []
        for test_file in test_files:
            with open(test_file) as f:
                for line in f:
                    if line.strip().startswith("def test_"):
                        test_name = line.strip().split("(")[0][4:]
                        pytest_tests.append(test_name)

        return config_tests + pytest_tests

    def setup_widgets(self):
        main_frame = ttk.Frame(self.root, padding=15)
        main_frame.pack(expand=True, fill='both')

        title_label = ttk.Label(main_frame, text="Modular ECU Test Framework", font=("Segoe UI", 18, "bold"))
        title_label.pack(pady=(0, 10))

        test_frame = ttk.LabelFrame(main_frame, text="Select Tests", padding=10)
        test_frame.pack(fill='x', pady=10)

        self.test_vars = {}
        test_names = self.get_test_names()
        for name in test_names:
            var = tk.BooleanVar(value=True)
            self.test_vars[name] = var
            cb = ttk.Checkbutton(test_frame, text=name, variable=var)
            cb.pack(anchor='w', padx=5)

        # Add Unselect All button
        unselect_all_btn = ttk.Button(test_frame, text="Unselect All", command=self.unselect_all)
        unselect_all_btn.pack(anchor='w', padx=5, pady=5)

        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill='x', pady=10)

        self.run_btn = ttk.Button(control_frame, text="▶ Run Selected Tests", command=self.run_selected_tests)
        self.run_btn.pack(side='left', padx=5, expand=True, fill='x')

        self.view_report_btn = ttk.Button(control_frame, text="📄 View Markdown Report", command=self.view_report)
        self.view_report_btn.pack(side='left', padx=5, expand=True, fill='x')

        self.view_logs_btn = ttk.Button(control_frame, text="📝 View Logs", command=self.view_logs)
        self.view_logs_btn.pack(side='left', padx=5, expand=True, fill='x')

        status_frame = ttk.Frame(main_frame)
        status_frame.pack(fill='x', pady=10)

        self.status = ttk.Label(status_frame, text="Status: Ready", foreground="blue", font=("Segoe UI", 10, "italic"))
        self.status.pack(side='left')

        self.progress = ttk.Progressbar(status_frame, orient='horizontal', length=200, mode='determinate')
        self.progress.pack(side='right')

        log_frame = ttk.LabelFrame(main_frame, text="Log Output", padding=10)
        log_frame.pack(expand=True, fill='both', pady=(0, 5))

        self.log_text = tk.Text(log_frame, width=90, height=18, state='disabled', font=("Consolas", 9))
        self.log_scroll = ttk.Scrollbar(log_frame, orient='vertical', command=self.log_text.yview)
        self.log_text['yscrollcommand'] = self.log_scroll.set
        
        self.log_scroll.pack(side='right', fill='y')
        self.log_text.pack(expand=True, fill='both')
        
        self.refresh_logs()

    def unselect_all(self):
        for var in self.test_vars.values():
            var.set(False)

    def clear_logs_on_startup(self):
        if LOG_PATH.exists():
            LOG_PATH.unlink()
        self.refresh_logs()

    def run_selected_tests(self):
        self.status.config(text="Status: Running tests...", foreground="orange")
        self.progress['value'] = 0
        self.root.update()

        selected_tests = [test for test, var in self.test_vars.items() if var.get()]
        if not selected_tests:
            messagebox.showinfo("Info", "No tests selected.")
            self.status.config(text="Status: Ready", foreground="blue")
            return

        def _run():
            try:
                venv_python = os.path.join(os.path.dirname(sys.executable), 'python.exe')
                if not os.path.exists(venv_python):
                    venv_python = sys.executable
                
                log_path = Path(__file__).parent.parent / 'logs' / 'test_log.txt'
                if log_path.exists():
                    log_path.unlink()

                # Separate tests into config tests and pytest tests
                with open(CONFIG_PATH) as f:
                    config = yaml.safe_load(f)
                config_test_names = [test['name'] for test in config['uds_tests']]
                
                config_tests_to_run = [t for t in selected_tests if t in config_test_names]
                pytest_tests_to_run = [t for t in selected_tests if t not in config_test_names]

                # Run config tests
                if config_tests_to_run:
                    command = [venv_python, os.path.join("src", "main.py"), "--tests"] + config_tests_to_run
                    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1, universal_newlines=True)
                    with open(log_path, 'a') as log_file:
                        for line in process.stdout:
                            log_file.write(line)
                            self.refresh_logs()
                            self.root.update()
                    process.wait()

                # Run pytest tests
                if pytest_tests_to_run:
                    junitxml_path = os.path.join(os.path.dirname(__file__), '..', 'pytest_junit.xml')
                    command = [venv_python, "-m", "pytest", f"--junitxml={junitxml_path}"] + [f"-k {t}" for t in pytest_tests_to_run]
                    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1, universal_newlines=True)
                    with open(log_path, 'a') as log_file:
                        for line in process.stdout:
                            log_file.write(line)
                            self.refresh_logs()
                            self.root.update()
                    process.wait()

                self.refresh_logs()
                self.status.config(text="Status: Tests completed!", foreground="green")

            except Exception as e:
                self.status.config(text=f"Error: {e}", foreground="red")
        
        threading.Thread(target=_run, daemon=True).start()

    def view_report(self):
        if REPORT_PATH.exists():
            os.startfile(REPORT_PATH)
        else:
            messagebox.showinfo("Info", "No report found. Run tests first.")

    def view_logs(self):
        if LOG_PATH.exists():
            os.startfile(LOG_PATH)
        else:
            messagebox.showinfo("Info", "No log file found. Run tests first.")

    def refresh_logs(self):
        self.log_text.config(state='normal')
        self.log_text.delete(1.0, tk.END)
        
        if 'RESPONSE' not in self.log_text.tag_names():
            self.log_text.tag_config('INFO', foreground='blue')
            self.log_text.tag_config('WARNING', foreground='orange')
            self.log_text.tag_config('ERROR', foreground='red')
            self.log_text.tag_config('DEBUG', foreground='gray')
            self.log_text.tag_config('DEFAULT', foreground='black')
            self.log_text.tag_config('RESPONSE', foreground='green')

        if LOG_PATH.exists() and LOG_PATH.stat().st_size > 0:
            with open(LOG_PATH, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    if 'ERROR:' in line:
                        tag = 'ERROR'
                    elif 'WARNING:' in line:
                        tag = 'WARNING'
                    elif 'INFO:' in line:
                        tag = 'INFO'
                    elif 'DEBUG:' in line:
                        tag = 'DEBUG'
                    else:
                        tag = 'DEFAULT'
                    
                    self.log_text.insert(tk.END, line, tag)
        else:
            self.log_text.insert(tk.END, "No log file found. Run tests to generate logs.", 'DEFAULT')
        
        self.log_text.config(state='disabled')

if __name__ == "__main__":
    root = tk.Tk()
    app = TestGUI(root)
    root.mainloop()