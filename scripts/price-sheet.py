#!/usr/bin/env python3
"""Build a standalone Excel form. No macros, external data connections or customer input."""

import os
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

import xlsxwriter

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "web/public/examples/rates.xlsx"
ORIGIN = os.environ.get("MACHIM_ORIGIN", "https://machimcut.jdnam.chatgpt.site").rstrip(
    "/"
)
if (
    urlsplit(ORIGIN).scheme != "https"
    or not urlsplit(ORIGIN).hostname
    or urlsplit(ORIGIN).username
):
    raise ValueError("The printable worksheet needs a public HTTPS address.")


def build():
    DEST.parent.mkdir(parents=True, exist_ok=True)
    with xlsxwriter.Workbook(
        DEST, {"strings_to_urls": False, "strings_to_formulas": False}
    ) as book:
        book.set_properties(
            {
                "title": "청소업체 추가 작업 단가표",
                "author": "마침컷",
                "comments": "작업 이름과 원 단위 단가를 20개까지 정리합니다.",
                "created": datetime(2026, 12, 31, 15, 0),
            }
        )
        sheet = book.add_worksheet("추가 작업 단가표")
        sheet.hide_gridlines(2)
        sheet.set_paper(9)
        sheet.set_portrait()
        sheet.center_horizontally()
        sheet.set_margins(0.35, 0.35, 0.4, 0.4)
        sheet.fit_to_pages(1, 1)
        sheet.print_area("A1:E33")
        sheet.set_zoom(90)
        sheet.set_tab_color("#007354")
        sheet.freeze_panes(8, 1)
        sheet.set_selection("B9")
        sheet.set_default_row(29)
        for i, w in enumerate([6.4, 33, 16, 25, 16]):
            sheet.set_column(i, i, w)

        def fmt(**overrides):
            return book.add_format(
                {
                    "font_name": "Malgun Gothic",
                    "font_size": 11,
                    "font_color": "#19362D",
                    "valign": "vcenter",
                    **overrides,
                }
            )

        title = fmt(font_size=19, bold=True, font_color="#0C4935", indent=1)
        tagline = fmt(font_size=10, font_color="#375950", indent=1)
        left = fmt(bg_color="#EDF5F0", bold=True, indent=1)
        right = fmt(bg_color="#EDF5F0", bold=True, align="center")
        strong = fmt(
            fg_color="#105A44",
            pattern=1,
            font_color="#FFFFFF",
            align="center",
            bold=True,
        )
        hint = fmt(font_color="#405D55", font_size=10, indent=1)
        note = fmt(font_color="#294D43", font_size=10, bg_color="#EFF5F2", indent=1)
        link = fmt(font_color="#00664D", underline=1, bold=True, indent=1)
        line = {"bottom": 1, "bottom_color": "#D9E6E1", "shrink": True}
        number = fmt(
            **line, font_color="#497264", align="center", num_format="00", font_size=10
        )
        name = fmt(**line, indent=1, bg_color="#F2F8F5", align="left", num_format="@")
        cash = fmt(
            **line, indent=1, bg_color="#F2F8F5", num_format="General", align="right"
        )
        extra = fmt(**line, indent=1, align="left", font_size=10, num_format="@")
        verdict = fmt(
            **line, align="center", font_size=10, font_color="#00634A", bold=True
        )
        problem = book.add_format({"bg_color": "#FCEBE6", "font_color": "#912F16"})
        sheet.set_row(0, 35)
        sheet.merge_range("A1:E1", "청소 추가 작업 단가표", title)
        sheet.merge_range(
            "A2:E2",
            "연한 녹색 칸에 작업 이름과 단가를 적으세요. 현장마다 같은 기준으로 안내할 항목을 20개까지 정리할 수 있습니다.",
            tagline,
        )
        sheet.set_row(2, 6)
        sheet.merge_range("A4:B4", "업체명", left)
        sheet.merge_range("C4:D4", "단가 적용일", left)
        sheet.write("E4", "입력 완료", right)
        sheet.merge_range("A5:B5", "", name)
        sheet.merge_range(
            "C5:D5",
            "",
            fmt(**line, align="center", bg_color="#F2F8F5", num_format="yyyy-mm-dd"),
        )
        sheet.write_formula(
            "E5",
            '=COUNTIF(E9:E28,"완료")',
            fmt(**line, bold=True, align="center", num_format='0" / 20"'),
            0,
        )
        sheet.set_row(5, 6)
        sheet.merge_range(
            "A7:E7",
            "작성 예시     욕실 곰팡이 제거 (1곳)     30,000원     ·     예시 금액입니다. 실제 작업 기준과 가격을 정해 입력하세요.",
            hint,
        )
        for col, heading in enumerate(
            ["번호", "추가 작업 이름", "단가 (원)", "메모 (내부용)", "입력 확인"]
        ):
            sheet.write(7, col, heading, strong)
        for row in range(9, 29):
            sheet.write_number(row - 1, 0, row - 8, number)
            for i, style in enumerate([name, cash, extra], start=1):
                sheet.write_blank(row - 1, i, None, style)
            check = (
                f'=IF(COUNTA(B{row}:C{row})=0,"",IF(OR(NOT(ISTEXT(B{row})),LEN(TRIM(B{row}))=0,LEN(B{row})>40,B{row}<>TRIM(B{row})),"이름 확인",'
                f'IF(SUMPRODUCT(--($B$9:$B$28=B{row}))>1,"이름 중복",'
                f'IF(NOT(ISNUMBER(C{row})),"단가 확인",IF(OR(C{row}<>INT(C{row}),C{row}<1,C{row}>99999999),"단가 확인","완료")))))'
            )
            sheet.write_formula(row - 1, 4, check, verdict, "")
        sheet.data_validation(
            "B9:B28",
            {
                "validate": "length",
                "criteria": "between",
                "minimum": 1,
                "maximum": 40,
                "error_title": "작업 이름 확인",
                "error_message": "공백을 포함해 40자 이내로 적어 주세요.",
            },
        )
        sheet.data_validation(
            "C9:C28",
            {
                "validate": "integer",
                "criteria": "between",
                "minimum": 1,
                "maximum": 99999999,
                "error_title": "단가 확인",
                "error_message": "1~99,999,999원 사이의 정수를 숫자만 입력해 주세요.",
            },
        )
        sheet.conditional_format(
            "E9:E28",
            {
                "type": "formula",
                "criteria": '=AND(E9<>"",E9<>"완료")',
                "format": problem,
            },
        )
        sheet.conditional_format(
            "C9:C28",
            {
                "type": "formula",
                "criteria": '=$E9="단가 확인"',
                "format": book.add_format(
                    {
                        "num_format": "General",
                        "bg_color": "#FCEBE6",
                        "font_color": "#912F16",
                    }
                ),
            },
        )
        sheet.set_row(28, 7)
        sheet.merge_range(
            "A30:E30",
            "작업 단위가 다르면 이름에 ‘욕실 1곳’처럼 표시하세요. 내부 메모는 고객에게 보내거나 양식 제작에 사용하지 않습니다.",
            note,
        )
        sheet.merge_range(
            "A31:E31",
            "필요한 작업의 B열과 C열만 복사하세요. 아래 링크에서 ‘단가표 붙여넣기’를 누르면 고객에게 보낼 문구를 만들 수 있어요.",
            note,
        )
        sheet.merge_range(
            "A32:E32",
            "고객 이름과 주소, 연락처는 적지 마세요. 추가 작업은 금액을 먼저 안내하고 답장을 확인한 뒤 진행하세요.",
            note,
        )
        for pos, span, label, url in [
            (
                "A33",
                "A33:C33",
                "마침컷에서 추가 요금 안내 문구 만들기",
                "/extra-fee?from=guide#rates",
            ),
            ("D33", "D33:E33", "업체용 양식 알아보기", "/team?from=guide"),
        ]:
            sheet.merge_range(span, "", link)
            sheet.write_url(pos, ORIGIN + url, link, label)


if __name__ == "__main__":
    build()
    print("Excel form generated at", DEST.relative_to(ROOT))
