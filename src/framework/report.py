import json
import logging
from pathlib import Path

class Report:
    def __init__(self, path):
        self.path = Path(path)
        self.results = []

    def add_result(self, name, result):
        self.results.append({'test': name, **result})
        logging.info(f"Test {name}: {result}")

    def save(self):
        # Save JSON as before
        with open(self.path, 'w') as f:
            json.dump(self.results, f, indent=2)
        logging.info(f"Report saved to {self.path}")
        # Also save as Markdown
        self.save_markdown()

    def save_markdown(self):
        md_path = self.path.with_suffix('.md')
        lines = [
            '# ECU Test Report',
            '',
            '| Test | Service | Success | Response |',
            '|------|---------|---------|----------|'
        ]
        for r in self.results:
            test = r.get('test', '')
            service = r.get('service', '')
            success = '✅' if r.get('success') else '❌'
            response = r.get('response', '').replace('|', '\|')
            lines.append(f'| {test} | {service} | {success} | {response} |')

        # --- Parse pytest JUnit XML and append results ---
        import xml.etree.ElementTree as ET
        junitxml_path = Path(__file__).parent.parent.parent / 'pytest_junit.xml'
        if junitxml_path.exists():
            try:
                tree = ET.parse(junitxml_path)
                root = tree.getroot()
                for testcase in root.iter('testcase'):
                    name = testcase.attrib.get('name', '')
                    classname = testcase.attrib.get('classname', '')
                    status = '✅'
                    response = ''
                    for child in testcase:
                        if child.tag == 'failure':
                            status = '❌'
                            response = child.attrib.get('message', '') or child.text or ''
                        elif child.tag == 'error':
                            status = '❌'
                            response = child.attrib.get('message', '') or child.text or ''
                    lines.append(f'| {name} | {classname} | {status} | {response.strip().replace("|", ",")} |')
            except Exception as e:
                lines.append(f'| Pytest XML Parse Error | | ❌ | {e} |')
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        logging.info(f"Markdown report saved to {md_path}")
