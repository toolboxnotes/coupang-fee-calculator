# coupang-fee-calculator

쿠팡 판매 수수료 · 로켓그로스 비용 계산기 (Toolbox Notes)

아마존 FBA 계산기(toolboxnotes.com/ko/tools/fba-calculator/)와 같은 방식으로,
쿠팡 판매가·원가·상품 크기를 넣으면 **판매 수수료 + 입출고비 + 배송비 + 보관비 + 반품비**를 빼고
개당 순이익·이익률·손익분기 광고비를 보여주는 계산기입니다.

## 상태

- [x] 공식 자료 수집 (`docs/official-sources.md`)
- [x] 쿠팡 Wing 로그인 후 입출고/배송 비용 표 수집 (`data/`)
- [x] 계산 로직 · 화면: [toolboxnotes/toolbox-notes](https://github.com/toolboxnotes/toolbox-notes)의 `src/lib/coupang-calc/`, `src/components/tools/CoupangCalculator.svelte`
  (공개 주소: https://toolboxnotes.com/ko/tools/coupang-fee-calculator/)

## 폴더

| 경로 | 내용 |
|---|---|
| `docs/official-sources.md` | 공식 자료 목록과 정리 (공개 페이지 + Wing) |
| `docs/wing-fee-details.md` | Wing「로켓그로스 비용/수수료」페이지 정리 |
| `data/` | Wing에서 수집한 요금표 (JSON) |
| `scripts/` | 수집 데이터 정리 스크립트. `export_site_data.py`는 계산기용 `rg-fees.json`을 만듭니다 |

## 출처 원칙

- 쿠팡 공식 자료만 사용합니다 (marketplace.coupang.com, cloud.mkt.coupang.com, wing.coupang.com).
- Wing 요금표는 판매자 로그인 후 화면에서 확인한 값입니다. 요금은 바뀔 수 있으니 Wing 공지사항을 확인하세요.
- 모든 로켓그로스 비용은 **VAT 별도**입니다 (반출 배송 서비스만 VAT 포함).
