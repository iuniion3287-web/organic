1. 합성 보고서 작성 시 사용한 데이터 출처(실험 결과 JSON, figures/captions.json)에서 캡션을 그대로 가져왔고, 이미지가 문서에 포함되지 못할 경우 대체 경로로 PNG 상대경로를 명시함.
2. base64 데이터 URI는 HTML embed 시 사용해야 하는데, 일반 마크다운 renderers에서 렌더링되지 않거나 크기 제한 때문에 문서에 직접 넣지 않음. 대신 각 figure에 대해 캡션과 `experiment/.../figures/<file>.png` 상대경로를 기록함.

요약:
- celecoxib.md: 11개 섹션, figure 캡션 3건 포함, 이미지 상대경로 fallback 명시.
- vortioxetine.md: 11개 섹션, figure 캡션 4건 포함, 이미지 상대경로 fallback 명시.
- base64 JSON: out/celecoxib_imgs.json, out/vortioxetine_imgs.json (데이터 URI + caption).
