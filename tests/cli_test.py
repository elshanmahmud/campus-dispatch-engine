import os, sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.cli import CommandInterface


def run_tests():
    sim = CommandInterface()

    assert sim.run("   ") is None
    assert sim.event_num == 0


    assert sim.run("ADD_VERTEX A") == "1: OK vertex A"
    assert sim.run("ADD_VERTEX B") == "2: OK vertex B"
    assert "ERROR" in sim.run("ADD_VERTEX A")          # duplicate vertex
    assert "ERROR" in sim.run("ADD_VERTEX bad/id")     # invalid ID
    assert "ERROR" in sim.run("ADD_VERTEX")            # missing arg
    assert sim.run("ADD_EDGE A B 2") == "6: OK road A to B"

    assert sim.run("ADD_PACKAGE P1 B") == "7: OK package P1"
    assert "ERROR" in sim.run("ADD_PACKAGE P1 B")      # duplicate package
    assert "ERROR" in sim.run("ADD_PACKAGE P2 Z")      # unknown destination

    assert sim.run("ADD_VEHICLE V1 A both") == "10: OK vehicle V1"
    assert "ERROR" in sim.run("ADD_VEHICLE V1 A both") # duplicate vehicle
    assert "ERROR" in sim.run("ADD_VEHICLE V2 Z both") # unknown vertex
    assert "ERROR" in sim.run("ADD_VEHICLE V2 A flying")# bad capability

    assert sim.run("ADD_ROUTINE R1 B P1") == "14: OK routine R1"
    assert "ERROR" in sim.run("ADD_ROUTINE R1 B P1")   # duplicate request
    assert "ERROR" in sim.run("ADD_ROUTINE R2 B NO_PKG")# missing package

    assert sim.run("ADD_EMERGENCY E1 B 5") == "17: OK emergency E1"
    assert "ERROR" in sim.run("ADD_EMERGENCY E2 B 0")  # urgency too low
    assert "ERROR" in sim.run("ADD_EMERGENCY E3 B 6")  # urgency too high
    assert "ERROR" in sim.run("ADD_EMERGENCY E4 B abc")# non-integer urgency

    assert "ERROR" in sim.run("COMPLETE R1")           # not assigned yet
    assert "OK assigned R1 to V1" in sim.run("ASSIGN R1 V1")
    assert "ERROR" in sim.run("ASSIGN R1 V1")           # already assigned
    assert "ERROR" in sim.run("CANCEL R1")             # cannot cancel assigned
    assert "OK cancelled E1" in sim.run("CANCEL E1")
    assert "ERROR" in sim.run("CANCEL E1")             # already cancelled

    assert "OK completed R1" in sim.run("COMPLETE R1")
    assert sim.requests["R1"].state == "completed"
    assert sim.vehicles.find("V1").status == "available"
    assert sim.vehicles.find("V1").location == "B"

    assert "R1:completed" in sim.run("SHOW_REQUESTS")
    assert "V1:available@B" in sim.run("SHOW_VEHICLES")
    assert "ERROR" in sim.run("NO_SUCH_CMD")
    assert sim.run("SHOW_LOG").startswith("LOG:")

    print("All CLI tests passed!")

run_tests()
