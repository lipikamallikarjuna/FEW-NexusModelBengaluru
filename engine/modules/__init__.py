"""Scenario modules. Each module exposes:
  ID          short id used in parameters and case levers
  METHODS     ids of methods in the methods library it implements
  REQUIRES    parameter ids it reads
  run(p, years) -> list of dicts (one per year) whose keys include topic indicator ids
Adding a module = adding a file here and registering it in MODULES."""
from . import water, waste, traffic, dogs, household, budget, air, rabies
MODULES = {m.ID: m for m in (water, waste, traffic, dogs, household, budget, air, rabies)}
TIME_MODULES = ("water", "waste", "traffic", "dogs")
