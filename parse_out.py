import re

txt = open("run_out.txt", encoding="utf-8", errors="replace").read()
for m in re.finditer(r"business_name='([^']+)', business_category='([^']*)', address='([^']*)'", txt):
    print("NAME:", m.group(1))
    print("  CAT:", m.group(2))
    print("  ADDR:", m.group(3))
