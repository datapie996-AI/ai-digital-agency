import re

t = open("run_out2.txt", encoding="utf-16").read()
blocks = re.findall(r"NormalizedBusiness\((.*?)\)", t, re.DOTALL)
print("blocks:", len(blocks))
for b in blocks:
    name = re.search(r"business_name='([^']*)'", b)
    cat = re.search(r"business_category='([^']*)'", b)
    addr = re.search(r"address='([^']*)'", b)
    web = re.search(r"website='([^']*)'", b)
    print("NAME :", name.group(1) if name else "?")
    print("  CAT :", cat.group(1) if cat else "?")
    print("  ADDR:", addr.group(1) if addr else "?")
    print("  WEB :", web.group(1) if web else "?")
    print("-" * 40)
