"""Real original stack smoke. Requires infra.py and run_stack.py running first."""
import pathlib,sys,runpy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
runpy.run_path(str(pathlib.Path(__file__).resolve().parents[1]/"test_business.py"),run_name="__main__")
