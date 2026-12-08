# pillcheck-holidays

복약체크 앱이 읽어 가는 한국 공휴일 목록(`holidays.json`)을 자동으로 갱신하는 저장소.

- 출처: 한국천문연구원 특일 정보 (공공데이터포털)
- 갱신: GitHub Actions가 매달 1일·15일에 올해와 내년 공휴일을 받아와서 커밋
- 대체공휴일, 임시공휴일, 선거일 포함

## 처음 설정

1. 이 폴더를 GitHub에 **공개(Public)** 저장소로 올린다. (예: `pillcheck-holidays`)
2. 저장소 → Settings → Secrets and variables → Actions → **New repository secret**
   - Name: `DATA_GO_KR_KEY`
   - Secret: 공공데이터포털 일반 인증키 (Decoding)
3. Actions 탭 → "공휴일 업데이트" → **Run workflow**로 한 번 실행
4. `holidays.json`이 생기면 아래 주소를 앱의 `HolidaySync.FEED_URL`에 넣는다.

```
https://raw.githubusercontent.com/<GitHub 아이디>/pillcheck-holidays/main/holidays.json
```

## 참고

- 인증키는 GitHub 비밀값에만 있고 앱이나 저장소 파일에는 들어가지 않는다.
- GitHub은 60일 동안 활동이 없는 저장소의 예약 작업을 멈출 수 있다. 실행할 때마다 `updated` 날짜가 바뀌어 커밋이 생기므로 보통은 멈추지 않지만, 멈췄다는 메일이 오면 Actions 탭에서 다시 켜면 된다.
