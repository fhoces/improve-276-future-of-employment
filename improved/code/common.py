"""Readers shared by the scripts. All inputs are read inside their zip files, unchanged."""
import csv, io, zipfile
import openpyxl
import xlrd


def appendix(path):
    """Appendix A of the article: {soc: row}"""
    with open(path, encoding="utf-8") as f:
        return {r["soc"]: r for r in csv.DictReader(f)}


def onet_table(zip_path, name):
    """One text table of an O*NET release, as a list of dicts"""
    z = zipfile.ZipFile(zip_path)
    member = [m for m in z.namelist() if m.endswith("/" + name + ".txt") or m == name + ".txt"]
    assert len(member) == 1, member
    text = z.read(member[0]).decode("cp1252")
    return list(csv.DictReader(io.StringIO(text), delimiter="\t", quoting=csv.QUOTE_NONE))


def _member(zip_path, end):
    z = zipfile.ZipFile(zip_path)
    member = [m for m in z.namelist() if m.endswith(end)]
    assert len(member) == 1, member
    return z.read(member[0])


def bls_occupations(zip_path):
    """Employment in 2010, thousands. Returns (total, {code: employment of detailed occupations}, {all codes: employment}, {code: title}).
    Table 1.2 has summary and detailed rows. The detailed codes are the ones listed in Table 1.12."""
    wb = openpyxl.load_workbook(io.BytesIO(_member(zip_path, "/occupation.xlsx")), data_only=True, read_only=True)
    every, title = {}, {}
    for r in wb["Table 1.2"].iter_rows(min_row=5, values_only=True):
        if r[1]:
            every[r[1].strip()] = float(r[2])
            title[r[1].strip()] = r[0].strip()
    detailed = {}
    for r in wb["Table 1.12"].iter_rows(min_row=4, values_only=True):
        if r[1]:
            c = r[1].strip()
            title.setdefault(c, r[0].strip())
            detailed[c] = every.get(c)          # None: listed as an occupation, employment not shown in Table 1.2
    return every["00-0000"], detailed, every, title


def bls_crosswalk(zip_path):
    """O*NET-SOC 2010 code -> occupation code of the 2010-20 matrix (Bureau of Labor Statistics, 1 February 2012)"""
    sh = xlrd.open_workbook(file_contents=_member(zip_path, "nem_onet_to_soc_crosswalk.xls")).sheet_by_index(0)
    out = {}
    for i in range(5, sh.nrows):
        a, b = str(sh.cell_value(i, 0)).strip(), str(sh.cell_value(i, 2)).strip()
        if a and b:
            assert a not in out
            out[a] = b
    return out
