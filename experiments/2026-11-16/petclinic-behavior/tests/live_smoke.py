"""Explicit live smoke entry: starts real services and validates the frozen model."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import conformance

class RealPetclinicSmoke(unittest.TestCase):
    def test_frozen_model_on_new_processes_databases_and_sequences(self):
        conformance.main()

if __name__=='__main__':unittest.main(verbosity=2)
