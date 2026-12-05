"""Convenient entry point to validate and rebuild the workbook."""
from pathlib import Path
import runpy
root=Path(__file__).parent
runpy.run_path(str(root/'Python'/'validation.py'),run_name='__main__')
runpy.run_path(str(root/'Python'/'build_workbook.py'),run_name='__main__')
