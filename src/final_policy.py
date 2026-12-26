"""Final 2026-11-01 Public-guided search around the day-31 prod40 winner."""
from __future__ import annotations

from collections import Counter
import importlib.util
import re
import zipfile
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "model"
VARIANT = "p40a"


def locate(name):
    for directory in (ROOT / "data", ROOT / "open"):
        path = directory / name
        if path.is_file():
            return path
    raise FileNotFoundError(name)


def load_day31():
    runtime = ROOT / "output" / "_d31_runtime"
    marker = runtime / "script.py"
    if not marker.is_file():
        runtime.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(MODEL / "base_prod40.zip") as archive:
            archive.extractall(runtime)
    spec = importlib.util.spec_from_file_location("embedded_day31", marker)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


THRESHOLDS = {
    "p01": .01,
    "p03": .03,
    "p046": .04625,
    "p06": .06,
    "p09": .09,
    "p11": .11,
    "p28": .28,
    "p60": .60,
    "p80": .80,
}


def choose(variant, base, ind, expert):
    p85, p87 = ind["p85"], ind["p87"]
    assign, symbol = expert["assign"], expert["symbol"]
    amargin, smargin = expert["amargin"], expert["smargin"]
    core = p85 == p87 and p85 != base
    symbolic = assign == symbol and assign != base
    product40 = symbolic and amargin * smargin >= .40
    positive_a = p85 == assign and p85 != base and ind["fmargin"] < .09

    if variant == "p40a":
        trigger = product40 or positive_a
    elif variant in THRESHOLDS:
        trigger = symbolic and amargin * smargin >= THRESHOLDS[variant]
    else:
        raise ValueError(variant)
    return p85 if core else (assign if trigger else base)


def main():
    test = pd.read_csv(locate("test.csv"), encoding="utf-8-sig")
    catalog_path = locate("vessel_catalog.csv")
    catalog = pd.read_csv(catalog_path, encoding="utf-8-sig")
    day31 = load_day31()
    day30 = day31.load_day30()
    day29 = day30.load_day29()
    v84 = day29.load_v84()
    predictions, audit = v84.predict(test, catalog, catalog_path)
    predictions = list(map(str, predictions))
    independent, memory, flags, types, heuristic, imodels, specialist, smodels = day29.load_models(catalog)
    changed = 0
    reasons = Counter()
    for index, row in enumerate(test.to_dict("records")):
        if re.search("[가-힣]", str(row.get("vessel_name", ""))):
            continue
        base = predictions[index]
        ind = day29.independent_details(independent, memory, flags, types, imodels, row, base)
        expert = day29.specialist_details(specialist, smodels, row)
        candidate = choose(VARIANT, base, ind, expert)
        reasons["change" if candidate != base else "base"] += 1
        changed += int(candidate != base)
        predictions[index] = candidate
    assert test.sample_id.is_unique and len(predictions) == len(test)
    assert set(predictions).issubset(set(catalog.vessel_id.astype(str)))
    destination = ROOT / "output" / "submission.csv"
    destination.parent.mkdir(exist_ok=True)
    pd.DataFrame({"sample_id": test.sample_id, "target_vessel_id": predictions}).to_csv(destination, index=False)
    print(f"saved={len(predictions)} variant={VARIANT} changed={changed} reasons={dict(reasons)} audit={audit}")


if __name__ == "__main__":
    main()
