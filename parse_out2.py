import re

txt = open("run_out.txt", encoding="utf-8", errors="replace").read()
# Match each NormalizedBusiness block
blocks = re.findall(r"NormalizedBusiness\((.*?)\)", txt, re.DOTALL)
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
