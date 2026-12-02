"""Wing에서 받은 원본 JSON(coupang-rg-fees.json 등)을 계산기용 압축 JSON으로 정리합니다.

사용법:
    python scripts/normalize_fees.py <coupang-rg-fees.json> [<return-fees.json>] > data/rg-fees.json

원본 응답 구조 (accounting-fee/revamp/*-fee):
    configuredFee.amount.amount      = 할인 금액
    configuredFee.finalAmount.amount = 프로모션 적용가
    calculatedFeesBeforePromotion    = 정상가(프로모션 전)
금액은 모두 원, VAT 별도.
"""
import json
import sys

SIZES = ["MINI", "SMALL", "MEDIUM", "LARGE1", "LARGE2", "XLARGE"]


def table(res_text):
    """응답 텍스트 -> {"bands": [...], "regular": {size: [...]}, "promo": {size: [...]}}"""
    if not res_text:
        return None
    j = json.loads(res_text)
    rows = j[next(iter(j))]
    if not rows:
        return None
    e = rows[0]
    out = {"bands": None, "regular": {}, "promo": {}}
    for kind, src in (("regular", "calculatedFeesBeforePromotion"), ("promo", "calculatedFeesAfterPromotion")):
        block = e.get(src)
        if not block:
            continue
        for c in block["calculatedFees"]:
            bands = [int(p["minPrice"]["amount"]) for p in c["feeByMinPrice"]]
            if out["bands"] is None:
                out["bands"] = bands
            elif out["bands"] != bands:
                raise ValueError("price bands differ inside one table")
            if kind == "regular":
                vals = [int(p["configuredFee"]["finalAmount"]["amount"]) for p in c["feeByMinPrice"]]
            else:
                vals = [int(p["configuredFee"]["finalAmount"]["amount"]) for p in c["feeByMinPrice"]]
            out[kind][c["capacityType"]] = vals
    return out


def main():
    raw = json.load(open(sys.argv[1], encoding="utf-8"))
    ret = json.load(open(sys.argv[2], encoding="utf-8")) if len(sys.argv) > 2 else {}

    # 카테고리 이름(한국어 경로)과 KAN 경로
    names = {}
    for m in raw["categoryMap"]:
        if not m.get("key") or m.get("mode") != "total":
            continue
        n = names.setdefault(m["key"], {"wingPaths": [], "kanExamples": []})
        if m["path"] not in n["wingPaths"]:
            n["wingPaths"].append(m["path"])
        if m.get("kan"):
            k = json.loads(m["kan"])
            fp = k.get("fullPathName")
            if fp and fp not in n["kanExamples"] and len(n["kanExamples"]) < 3:
                n["kanExamples"].append(fp)

    cats = {}
    for key, f in raw["fees"].items():
        item = {"names": names.get(key, {})}
        tot = f.get("m_total") or {"revamp": f.get("revamp"), "lowasp": f.get("lowasp")}
        wh = f.get("m_wh") or {}
        item["total"] = table(tot.get("revamp"))
        item["warehousing"] = table(wh.get("revamp"))
        item["lowPriceTotal"] = table(tot.get("lowasp"))
        item["lowPriceWarehousing"] = table(wh.get("lowasp"))
        pol = json.loads(f["policy"]) if f.get("policy") else {}
        item["lowPricePolicyAt13999"] = bool(pol.get("appliedPolicies"))
        r = ret.get(key) or {}
        for u, t in r.items():
            if u.endswith("revamp/fulfillment-fee"):
                item["returnPickup"] = table(t)
            elif u.endswith("lowasp/fulfillment-fee"):
                item["lowPriceReturnPickup"] = table(t)
        cats[key] = item

    out = {
        "source": raw.get("source"),
        "collectedAt": raw.get("collectedAt"),
        "vat": "excluded",
        "sizes": SIZES,
        "categories": cats,
    }
    json.dump(out, sys.stdout, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
