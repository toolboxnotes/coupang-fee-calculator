"""data/rg-fees.json -> docs/rg-fee-tables.md (사람이 읽는 요금표)

사용법: python scripts/make_tables_md.py data/rg-fees.json > docs/rg-fee-tables.md
"""
import json
import sys

SIZE_KO = {"MINI": "극소형", "SMALL": "소형", "MEDIUM": "중형", "LARGE1": "대형1", "LARGE2": "대형2", "XLARGE": "특대형"}


def band_label(bands, i):
    lo = bands[i]
    if len(bands) == 1:
        return "전체"
    if i + 1 < len(bands):
        return f"{lo:,}~{bands[i + 1]:,}"
    return f"{lo:,}~"


def cell(t, kind, size, i):
    try:
        return f"{t[kind][size][i]:,}"
    except (KeyError, IndexError, TypeError):
        return "-"


def render(t, sizes, title, lines, subtract=None):
    if not t:
        return
    lines.append(f"**{title}** (정상가 → 프로모션가, 원)\n")
    lines.append("| 판매가 | " + " | ".join(SIZE_KO[s] for s in sizes) + " |")
    lines.append("|---|" + "---|" * len(sizes))
    for i in range(len(t["bands"])):
        row = []
        for s in sizes:
            if subtract:
                try:
                    r = t["regular"][s][i] - subtract["regular"][s][i]
                    p = t["promo"][s][i] - subtract["promo"][s][i]
                    row.append(f"{r:,} → {p:,}")
                except (KeyError, IndexError, TypeError):
                    row.append("-")
            else:
                row.append(f"{cell(t, 'regular', s, i)} → {cell(t, 'promo', s, i)}")
        lines.append(f"| {band_label(t['bands'], i)} | " + " | ".join(row) + " |")
    lines.append("")


def main():
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    sizes = d["sizes"]
    lines = [
        "# 로켓그로스 입출고비·배송비 요금표 (카테고리별)",
        "",
        f"출처: Wing 로켓그로스 비용/수수료 (판매자 로그인) · 수집 {d['collectedAt'][:10]} · VAT 별도",
        "",
        "- 판매가 = 판매자 할인 쿠폰 적용 후 최종 소비자 판매가. 구간은 '이상~미만'.",
        "- 각 칸: 정상가 → 프로모션 적용가 (프로모션 2027-01-31까지).",
        "- 배송비 = 합계 − 입출고비.",
        "",
        "## 목차",
        "",
    ]
    keys = sorted(d["categories"])
    for k in keys:
        lines.append(f"- [{k}](#{k.lower().replace('|', '').replace(' ', '-').replace('&', '').replace(',', '').replace('.', '')})")
    lines.append("")
    for k in keys:
        c = d["categories"][k]
        n = c.get("names", {})
        lines.append(f"## {k}\n")
        if n.get("wingPaths"):
            lines.append("Wing 카테고리: " + ", ".join(n["wingPaths"]) + "\n")
        if n.get("kanExamples"):
            lines.append("예: " + " / ".join(n["kanExamples"]) + "\n")
        if c.get("lowPricePolicyAt13999"):
            lines.append("> 저가 상품 전용 할인 대상 (14,000원 미만)\n")
        render(c.get("total"), sizes, "입출고비 + 배송비 합계", lines)
        render(c.get("warehousing"), sizes, "입출고비", lines)
        if c.get("total") and c.get("warehousing"):
            render(c["total"], sizes, "배송비 (합계 − 입출고비)", lines, subtract=c["warehousing"])
        if c.get("lowPricePolicyAt13999") and c.get("lowPriceTotal"):
            render(c["lowPriceTotal"], sizes, "저가 상품 전용 할인 — 합계", lines)
            render(c.get("lowPriceWarehousing"), sizes, "저가 상품 전용 할인 — 입출고비", lines)
        render(c.get("returnPickup"), sizes, "반품 회수비", lines)
    sys.stdout.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
