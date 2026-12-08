"""
한국천문연구원 특일 정보 API에서 올해와 내년 공휴일을 받아 holidays.json으로 저장.
GitHub Actions에서 실행되며, 인증키는 저장소 비밀값 DATA_GO_KR_KEY 에서 읽음.

holidays.json 형식:
{
  "updated": "2026-12-09",
  "source": "한국천문연구원 특일 정보 (공공데이터포털)",
  "years": { "2026": ["2026-12-25 기독탄신일", ...], "2027": [...] }
}
"""
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import date

BASE = "https://apis.data.go.kr/B090041/openapi/service/SpcdeInfoService/getRestDeInfo"
OUT = "holidays.json"


def fetch_year(key: str, year: int) -> list[str]:
    # Encoding 키(%가 들어 있음)는 그대로, Decoding 키는 인코딩해서 붙임
    k = key if "%" in key else urllib.parse.quote(key, safe="")
    url = f"{BASE}?serviceKey={k}&solYear={year}&numOfRows=100&pageNo=1&_type=json"
    with urllib.request.urlopen(url, timeout=20) as resp:
        body = resp.read().decode("utf-8")
    if not body.lstrip().startswith("{"):
        raise RuntimeError(f"JSON이 아닌 응답: {body[:300]}")
    root = json.loads(body)["response"]
    header = root["header"]
    if header.get("resultCode") != "00":
        raise RuntimeError(f"API 오류: {header}")
    items = root["body"].get("items")
    if not isinstance(items, dict):  # 결과가 없으면 빈 문자열
        return []
    item = items.get("item", [])
    if isinstance(item, dict):  # 결과가 하나면 객체
        item = [item]
    out = []
    for o in item:
        if o.get("isHoliday") != "Y":
            continue
        d = str(o["locdate"])
        out.append(f"{d[0:4]}-{d[4:6]}-{d[6:8]} {str(o.get('dateName', '')).strip()}")
    return sorted(set(out))


def main() -> int:
    key = os.environ.get("DATA_GO_KR_KEY", "").strip()
    if not key:
        print("DATA_GO_KR_KEY 비밀값이 없습니다", file=sys.stderr)
        return 1

    try:
        with open(OUT, encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        data = {}
    years = data.get("years", {})

    this_year = date.today().year
    for y in (this_year, this_year + 1):
        lst = fetch_year(key, y)
        print(f"{y}: {len(lst)}일")
        if lst:  # 내년 자료가 발표 전이라 비어 있으면 기존 것 유지
            years[str(y)] = lst

    # 2년 이상 지난 해는 정리
    years = {y: v for y, v in years.items() if int(y) >= this_year - 1}

    new = {
        "updated": date.today().isoformat(),
        "source": "한국천문연구원 특일 정보 (공공데이터포털)",
        "years": dict(sorted(years.items())),
    }
    # 매번 updated 날짜가 바뀌어 커밋이 생김 → 저장소가 "활동 중"으로 유지돼
    # GitHub이 60일 비활성 저장소의 예약 작업을 멈추지 않음
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(new, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("holidays.json 갱신")
    return 0


if __name__ == "__main__":
    sys.exit(main())
