"""Exact Nov30 inverse for frozen release snapshots; actual current locks separate."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1]
L=json.loads((R/"tests/nov30_maintenance.json").read_text())
def restore_nov30(text,name):
 from dec01_compat import restore_dec01
 text=restore_dec01(text,name)
 for p in reversed(L["pages"].get(name,[])):
  if text.count(p["after"])==1:text=text.replace(p["after"],p["before"],1)
  else:assert text.count(p["before"])==1,(name,"unapproved Nov30 maintenance bytes")
 return text
