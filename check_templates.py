import re, glob
pattern = re.compile(r"\{%[^%]*\n[^%]*%\}|\{\{[^}]*\n[^}]*\}\}")
found = False
for f in glob.glob("templates/**/*.html", recursive=True):
    t = open(f, encoding="utf-8").read()
    for m in pattern.finditer(t):
        found = True
        print(f, "line", t.count("\n", 0, m.start()) + 1)
print("No problem" if not found else "Please set base upper things")