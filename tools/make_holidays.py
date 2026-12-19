#!/usr/bin/env python3
"""index.html 의 한국 공휴일 표(KR_HOLIDAYS)를 새로 만듭니다.

공휴일 자료는 파이썬 `holidays` 패키지(설·추석·부처님오신날 음력 계산, 대체공휴일,
선거일·임시공휴일 포함)를 씁니다. 나라에서 임시공휴일을 새로 정하면 패키지가
업데이트된 뒤 이 스크립트를 다시 돌리면 됩니다.

    pip install -U holidays
    python3 tools/make_holidays.py            # 2020~2035년
    python3 tools/make_holidays.py 2020 2040  # 범위 지정
"""
import json
import pathlib
import re
import sys

import holidays

HERE = pathlib.Path(__file__).resolve().parent.parent
TARGET = HERE / "index.html"
BEGIN = "/* KR_HOLIDAYS:BEGIN — tools/make_holidays.py 가 만듭니다. 손으로 고치지 마세요. */"
END = "/* KR_HOLIDAYS:END */"

# 달력 칸에 들어가도록 짧게 (긴 이름은 날짜를 누르면 보이는 목록에 그대로)
RENAME = {
    "신정연휴": "신정",
    "기독탄신일": "성탄절",
}


def short(name):
    name = RENAME.get(name, name)
    return name.replace(" 대체 휴일", " 대체공휴일")


def main():
    first = int(sys.argv[1]) if len(sys.argv) > 1 else 2020
    last = int(sys.argv[2]) if len(sys.argv) > 2 else 2035
    kr = holidays.KR(years=range(first, last + 1), language="ko")
    table = {}
    for day, names in sorted(kr.items()):
        parts = [short(n.strip()) for n in names.split(";") if n.strip()]
        table[day.isoformat()] = " · ".join(dict.fromkeys(parts))
    body = json.dumps(table, ensure_ascii=False, separators=(",", ":"))
    block = (BEGIN + "\n  var KR_HOLIDAYS_RANGE = [" + str(first) + ", " + str(last) + "];\n"
             + "  var KR_HOLIDAYS = " + body + ";\n  " + END)
    html = TARGET.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(BEGIN) + r".*?" + re.escape(END), re.S)
    if not pattern.search(html):
        raise SystemExit("index.html 에서 KR_HOLIDAYS 자리를 찾지 못했습니다.")
    TARGET.write_text(pattern.sub(lambda _m: block, html), encoding="utf-8")
    print(f"{first}~{last}년 공휴일 {len(table)}일 (holidays {holidays.__version__})")


if __name__ == "__main__":
    main()
