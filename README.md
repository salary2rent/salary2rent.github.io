# 간추린 뉴스

매일 아침 부동산 · 경제 뉴스를 간추려 올리는 사이트입니다. https://salary2rent.github.io

- 글: `news/YYYY-MM-DD/` (body.txt, meta.json, thumb.jpg, numbers.json(숫자로 보는 오늘, 선택))
- 경매 지표: `data/auction.json`(매달 상세, 예약 작업이 추가) + `data/auction_history.json`(2026년 1~9월 기본 지표)
- 빌드: `python3 build.py` → 각 날짜 페이지, index.html, auction/(경매 추이), topics/(주제별), numbers/(숫자 추이), feed.xml(RSS), sitemap.xml 생성
- 방문 통계는 build.py의 `GOATCOUNTER`에 코드를 넣으면 켜집니다.
- 검색엔진 확인 태그는 build.py 맨 위 `VERIFY` 목록에 넣으면 모든 페이지에 들어갑니다.
