"""data/rg-fees.json -> 계산기(toolbox-notes)용 압축 JSON

사용법:
    python scripts/export_site_data.py data/rg-fees.json > ../toolbox-notes/src/lib/coupang-calc/rg-fees.json

출력 구조:
    groups[key] = {
        "low": 저가 상품 전용 할인 대상 여부(13,999원 기준),
        "reg":  입출고비+배송비 정상가      {"b": [구간 하한...], "v": [[MINI...], [SMALL...], ...]}
        "pro":  입출고비+배송비 프로모션가  (저가 할인 대상이면 저가 할인 표, 없으면 null)
        "whReg", "whPro": 입출고비만 (같은 구조)
    }
    paths = [[1차, 2차, key], ...]   Wing 카테고리 경로 -> 요금 그룹
금액은 모두 원, VAT 별도.
"""
import json
import sys

SIZES = ["MINI", "SMALL", "MEDIUM", "LARGE1", "LARGE2", "XLARGE"]
# 같은 2차 카테고리를 쓰는데 입출고비 표가 따로 없는 그룹 -> 같은 2차의 다른 그룹 표를 씀
WH_FALLBACK = {"Baby Convenience|Baby Safety": "Baby Convenience|Strollers & Carseats"}


def pack(t, kind):
    if not t or not t.get(kind):
        return None
    return {"b": t["bands"], "v": [t[kind][s] for s in SIZES]}


def main():
    src = json.load(open(sys.argv[1], encoding="utf-8"))
    cats = src["categories"]
    groups = {}
    paths = []
    seen = set()
    for key, c in cats.items():
        low = bool(c.get("lowPricePolicyAt13999"))
        tot = c["total"]
        wh = c.get("warehousing") or cats[WH_FALLBACK[key]]["warehousing"]
        ltot = c.get("lowPriceTotal") if low else None
        lwh = (c.get("lowPriceWarehousing") if low else None) or wh
        groups[key] = {
            "low": low,
            "reg": pack(tot, "regular"),
            "pro": pack(ltot or tot, "promo"),
            "whReg": pack(wh, "regular"),
            "whPro": pack(lwh if ltot else wh, "promo"),
        }
        for p in c["names"].get("wingPaths", []):
            if p in seen:
                continue
            seen.add(p)
            a, b = p.split(">", 1)
            paths.append([a, b, key])
    out = {
        "source": src.get("source"),
        "collectedAt": src.get("collectedAt", "")[:10],
        "vat": "excluded",
        "sizes": SIZES,
        "groups": groups,
        "paths": paths,
    }
    json.dump(out, sys.stdout, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
