# 데이터 출처 및 집계 명세 (Data Provenance)

## 1. 원천 데이터 출처
1. **Transfermarkt Open Datasets (`dcaribou/transfermarkt-datasets`)**
   - 저장소: https://github.com/dcaribou/transfermarkt-datasets
   - 라이선스: **CC0 1.0 Universal (Public Domain)** — 개인정보 미포함 공개 스포츠 데이터
   - 활용 테이블 (8종):
     - `competitions.csv.gz` — 유럽 5대 정규리그 및 UEFA 챔피언스리그 대회 코드
     - `clubs.csv.gz` — 구단 기본 메타데이터
     - `players.csv.gz` (50,149행) — 선수 포지션(`position`, `sub_position`) 프로필
     - `transfers.csv.gz` (175,165행) — 이적 시즌, 지불 이적료(`transfer_fee`), 당시 시장가치(`market_value_in_eur`)
     - `games.csv.gz` (88,958행) & `club_games.csv.gz` — 경기별 득·실점, 라운드, 담당 감독(`manager_name`)
     - `player_valuations.csv.gz` — 시계열 선수 시장가치
     - `appearances.csv.gz` (1,894,350행) — 선수별 경기 출전시간(`minutes_played`), 연차별 구단 잔류율 실측
2. **유럽 5대 리그 역사 이적 아카이브 (`ewenme/transfers`)**
   - 저장소: https://github.com/ewenme/transfers (Transfermarkt 기반 1992–2022 시즌별 아카이브, 은퇴 선수 생존 편향 제거용 병합)
3. **Football-Data.co.uk 공식 경기 결과 아카이브 (`2006/07 ~ 2011/12`)**
   - 출처: https://www.football-data.co.uk/ — 유럽 5대 정규리그 매치 결과 보완 및 UEFA 공식 챔피언스리그 토너먼트 기록 병합

## 2. 수집 범위 및 집계 기준
- **분석 기간**: **2006/07 ~ 2025/26 (20개 시즌 전수)**
- **분석 대상 대회**: 유럽 5대 정규리그 (`EPL`, `La Liga`, `Bundesliga`, `Serie A`, `Ligue 1`) 및 **UEFA 챔피언스리그 본선~결승** *(국내 FA컵·리그컵·슈퍼컵 전량 제외)*
- **최종 정제 표본**:
  - 구단-시즌 패널 (`data/processed/club_seasons_v2.csv`): **1,954개 구단-시즌**
  - 포지션 매핑 유료 영입 (`data/processed/transfers_20yr_4231.csv`): **8,411건** (총 이적료 명목 `€66.2B` / 2025 실질 가치 `€135.0B`, 4-2-3-1 고정 8개 역할군 `GK, FB, CB, DM, CM, AM, WG, ST` 100% 매핑)
  - 연차별 잔류율 코호트 (`data/processed/retention_curve.csv`): 유료 영입(`≥€5M`, `2012–2019`) **1,236명** 1~8년차 추적
