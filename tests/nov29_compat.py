"""Exact Nov29 inverse for frozen release snapshots; actual current locks separate."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1]
L=json.loads((R/"tests/nov29_maintenance.json").read_text())
def restore_nov29(text,name):
 from nov30_compat import restore_nov30
 text=restore_nov30(text,name)
 for p in reversed(L["pages"].get(name,[])):
  if text.count(p["after"])==1:text=text.replace(p["after"],p["before"],1)
  else:assert text.count(p["before"])==1,(name,"unapproved Nov29 maintenance bytes")
 return text
