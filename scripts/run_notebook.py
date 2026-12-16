"""Run the guided notebook using the same Python environment as this script."""
from pathlib import Path
import argparse
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
project_python = ROOT / '.venv' / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
if project_python.exists() and Path(sys.executable).resolve() != project_python.resolve():
    # Use the prepared project environment, even if launched with the system Python.
    completed = subprocess.run([str(project_python), str(Path(__file__).resolve()), *sys.argv[1:]])
    raise SystemExit(completed.returncode)
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--check-setup', action='store_true',
                    help='Run only section 1 to verify the environment and read the data.')
args = parser.parse_args()
RUNTIME = ROOT / 'outputs' / '.jupyter_runtime'
RUNTIME.mkdir(parents=True, exist_ok=True)
os.environ['JUPYTER_RUNTIME_DIR'] = str(RUNTIME)
os.environ['IPYTHONDIR'] = str(RUNTIME / 'ipython')
os.environ['MPLCONFIGDIR'] = str(ROOT / 'outputs' / '.matplotlib')
os.environ['MPLBACKEND'] = 'module://matplotlib_inline.backend_inline'

import nbformat
from nbclient import NotebookClient
from jupyter_client import KernelManager

path = ROOT / 'notebooks' / 'Retail_Analytics_Guided.ipynb'
notebook = nbformat.read(path, as_version=4)
full_notebook = notebook
setup_end = next(i for i, cell in enumerate(notebook.cells)
                 if cell.cell_type == 'markdown' and 'id="section-2"' in cell.source)
if args.check_setup:
    notebook = nbformat.from_dict(dict(full_notebook))
    notebook.cells = full_notebook.cells[:setup_end]
kernel_name = 'retail-analytics' if (ROOT / '.venv').exists() else 'python3'
manager = KernelManager(kernel_name=kernel_name)
# Use the active interpreter, even if a globally registered kernel points elsewhere.
manager.kernel_spec.argv = [sys.executable, '-m', 'ipykernel_launcher', '-f', '{connection_file}']

def progress(cell, cell_index, **kwargs):
    first_line = cell.source.splitlines()[0] if cell.source else ''
    print(f'Cell {cell_index + 1}/{len(notebook.cells)}: {first_line[:90]}', flush=True)

class ProgressClient(NotebookClient):
    def process_message(self, msg, cell, cell_index):
        if msg['msg_type'] == 'stream':
            print(msg['content']['text'], end='', flush=True)
        return super().process_message(msg, cell, cell_index)


client = ProgressClient(notebook, km=manager, timeout=600,
                        resources={'metadata': {'path': str(ROOT)}},
                        on_cell_execute=progress)
try:
    client.execute()
finally:
    # Keep successful outputs and any error visible for diagnosis.
    if args.check_setup:
        full_notebook.cells[:setup_end] = notebook.cells
        nbformat.write(full_notebook, path)
    else:
        nbformat.write(notebook, path)
    if manager.has_kernel:
        manager.shutdown_kernel(now=True)
    manager.cleanup_resources()
nbformat.validate(notebook)
errors = [output for cell in notebook.cells if cell.cell_type == 'code'
          for output in cell.get('outputs', []) if output.output_type == 'error']
assert not errors, 'The notebook contains execution errors.'
if args.check_setup:
    print('Setup check passed using:', sys.executable, flush=True)
else:
    print('Completed: notebook, report, tables, figures, and models.', flush=True)
