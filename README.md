# archilable.com 새 사이트

- 글: `data/site.json` 한 파일. 한 문장마다 국문(ko)과 영문(en)이 나란히 있다. 글은 여기만 고친다.
- 만들기: `python3 build.py` (추가 설치 없음) → `dist/` 에 국문 `/`, 영문 `/en/`
- 미리보기: `python3 build.py --preview` → `preview/index.html` 한 장에 두 언어
- 점검: `python3 tools/check.py` (태그 짝, 두 언어 구조, 영문 쪽 한글 여부)
- 사진: `src/images/`. 새 사진은 같은 이름으로 바꿔 넣고 다시 만든다.
- Cloudflare Pages 설정: 빌드 명령 없음, 출력 폴더 `dist` (노모어와 같음)


