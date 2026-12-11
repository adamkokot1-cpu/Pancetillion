"""Buduje index.html z szablonu i bazy pytań.  Użycie: python3 src/make.py"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable, os.path.join(HERE, "build.py")], check=True, stdout=subprocess.DEVNULL)
tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
data = open(os.path.join(HERE, "questions.json"), encoding="utf-8").read()
with open(os.path.join(HERE, "..", "index.html"), "w", encoding="utf-8") as f:
    f.write(tpl.replace("/*DATA*/", data))
print("index.html gotowy")
