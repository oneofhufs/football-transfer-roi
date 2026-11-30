# 데이터 출처 및 명세 (Data Provenance)

- **원천 데이터**: Transfermarkt Open Dataset (`dcaribou/transfermarkt-datasets`)
- **공식 저장소**: https://github.com/dcaribou/transfermarkt-datasets
- **배포 스토리지**: `https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data/`
- **라이선스**: CC0 1.0 Universal (Public Domain — 개인정보 미포함 공개 스포츠 산업 데이터)
- **수집 범위**: 유럽 5대 프로축구 리그 (`GB1` 프리미어리그, `ES1` 라리가, `IT1` 세리에A, `L1` 분데스리가, `FR1` 리그1), 2012/13 ~ 2025/26 (총 14개 풀 시즌)
- **수집 테이블 (8종)**:
  1. `competitions.csv.gz` (65행) — 리그 및 대회 메타데이터
  2. `clubs.csv.gz` (796행) — 구단 기본 정보
  3. `players.csv.gz` (50,149행) — 선수 포지션(`position`, 13개 `sub_position`) 및 프로필
  4. `transfers.csv.gz` (175,165행) — 선수 이적 일자, 시즌, 이적료(`transfer_fee`), 당시 시장가치(`market_value_in_eur`)
  5. `games.csv.gz` (88,958행) — 경기별 스코어, 일자, 감독, 포메이션
  6. `club_games.csv.gz` (177,916행) — 구단 관점 경기별 승패 기록
  7. `player_valuations.csv.gz` (656,301행) — 선수별 시계열 시장가치 추이
  8. `appearances.csv.gz` (1,894,350행) — 경기별 선수 출전시간(`minutes_played`), 득점, 도움
