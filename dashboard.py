import csv
from html import escape
from pathlib import Path

THRESHOLD = 58
BAR_BASE_TEMPERATURE = 45


def build_report(records):
    """Return a self-contained HTML dashboard for the sensor records."""
    ordered_records = sorted(records, key=lambda item: item["시간"])
    temperatures = [float(record["온도"]) for record in ordered_records]
    record_count = len(ordered_records)
    average_temperature = (
        sum(temperatures) / record_count if record_count else 0.0
    )
    exceeded_count = sum(
        temperature > THRESHOLD for temperature in temperatures
    )
    hottest_record = (
        max(ordered_records, key=lambda item: float(item["온도"]))
        if ordered_records
        else None
    )

    hottest_summary = (
        f'{float(hottest_record["온도"]):.1f}도 · {escape(hottest_record["시간"])}'
        if hottest_record
        else "기록 없음"
    )

    chart_rows = []
    table_rows = []
    for record in ordered_records:
        time = escape(record["시간"])
        temperature = float(record["온도"])
        is_alert = temperature > THRESHOLD
        # A fixed 70-degree scale keeps every bar comparable.
        width = min(100, max(0, temperature / 70 * 100))
        bar_class = "bar alert" if is_alert else "bar"
        status = '<span class="status alert-text">경보</span>' if is_alert else '<span class="status">정상</span>'
        chart_rows.append(
            f"""
            <div class="chart-row">
              <span class="chart-time">{time}</span>
              <div class="track"><div class="{bar_class}" style="width: {width:.1f}%"></div></div>
              <strong class="chart-value">{temperature:.1f}°</strong>
            </div>"""
        )
        table_rows.append(
            f"<tr><td>{time}</td><td>{temperature:.1f}°</td><td>{status}</td></tr>"
        )

    chart_content = "\n".join(chart_rows) or '<p class="empty">표시할 기록이 없습니다.</p>'
    table_content = "\n".join(table_rows) or '<tr><td colspan="3" class="empty">기록이 없습니다.</td></tr>'

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>우리 공장 온도 관제판</title>
  <style>
    :root {{
      color-scheme: light;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      color: #172b4d;
      background: #f3f6fb;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; padding: 36px 20px 56px; }}
    main {{ max-width: 1080px; margin: 0 auto; }}
    header {{ margin-bottom: 26px; }}
    h1 {{ margin: 0 0 8px; color: #174ea6; font-size: clamp(1.7rem, 4vw, 2.35rem); }}
    .subtitle {{ margin: 0; color: #64748b; }}
    .cards {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px; margin-bottom: 20px; }}
    .card, .panel {{ background: #fff; border: 1px solid #e2e8f0; border-radius: 14px; box-shadow: 0 4px 16px rgba(30, 64, 120, .05); }}
    .card {{ padding: 20px; min-height: 118px; }}
    .card-label {{ display: block; color: #64748b; font-size: .9rem; margin-bottom: 12px; }}
    .card-value {{ color: #174ea6; font-size: 1.55rem; font-weight: 750; overflow-wrap: anywhere; }}
    .card-value.compact {{ font-size: 1.15rem; line-height: 1.5; }}
    .panel {{ padding: 24px; margin-top: 20px; }}
    h2 {{ margin: 0 0 20px; font-size: 1.2rem; }}
    .chart {{ display: grid; gap: 14px; }}
    .chart-row {{ display: grid; grid-template-columns: 56px minmax(0, 1fr) 58px; align-items: center; gap: 12px; }}
    .chart-time {{ color: #64748b; font-variant-numeric: tabular-nums; }}
    .track {{ height: 18px; overflow: hidden; background: #eaf0f8; border-radius: 999px; }}
    .bar {{ height: 100%; background: #3478d4; border-radius: 999px; }}
    .bar.alert {{ background: #dc4545; }}
    .chart-value {{ text-align: right; font-variant-numeric: tabular-nums; }}
    .table-wrap {{ overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; text-align: left; }}
    th, td {{ padding: 13px 14px; border-bottom: 1px solid #e8edf4; }}
    th {{ color: #52657f; background: #f7f9fc; font-size: .9rem; }}
    td {{ font-variant-numeric: tabular-nums; }}
    .status {{ color: #28734a; font-weight: 650; }}
    .alert-text {{ color: #c53030; }}
    .empty {{ color: #94a3b8; text-align: center; padding: 18px; }}
    .legend {{ margin: 16px 0 0; color: #64748b; font-size: .85rem; }}
    .legend-dot {{ display: inline-block; width: 9px; height: 9px; margin: 0 5px 0 12px; border-radius: 50%; background: #3478d4; }}
    .legend-dot.alert {{ background: #dc4545; }}
    @media (max-width: 760px) {{
      body {{ padding: 24px 14px 40px; }}
      .cards {{ grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }}
      .card {{ padding: 16px; min-height: 105px; }}
      .panel {{ padding: 18px 14px; }}
    }}
    @media (max-width: 380px) {{
      .chart-row {{ grid-template-columns: 45px minmax(0, 1fr) 48px; gap: 7px; }}
    }}
  </style>
</head>
<body>
  <main>
    <header>
      <h1>우리 공장 온도 관제판</h1>
      <p class="subtitle">센서 온도 기록을 한눈에 확인하는 실시간 관제 리포트</p>
    </header>

    <section class="cards" aria-label="온도 기록 요약">
      <article class="card">
        <span class="card-label">기록 수</span>
        <div class="card-value">{record_count}건</div>
      </article>
      <article class="card">
        <span class="card-label">평균 온도</span>
        <div class="card-value">{average_temperature:.1f}°</div>
      </article>
      <article class="card">
        <span class="card-label">가장 높은 온도와 시간</span>
        <div class="card-value compact">{hottest_summary}</div>
      </article>
      <article class="card">
        <span class="card-label">경보 수 · {THRESHOLD}도 초과</span>
        <div class="card-value">{exceeded_count}회</div>
      </article>
    </section>

    <section class="panel">
      <h2>시간별 온도 그래프</h2>
      <div class="chart">
        {chart_content}
      </div>
      <p class="legend"><span class="legend-dot"></span>정상 <span class="legend-dot alert"></span>{THRESHOLD}도 초과 경보</p>
    </section>

    <section class="panel">
      <h2>전체 기록</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th scope="col">시간</th><th scope="col">온도</th><th scope="col">상태</th></tr></thead>
          <tbody>{table_content}</tbody>
        </table>
      </div>
    </section>
  </main>
</body>
</html>
"""


def main():
    csv_path = Path(__file__).with_name("sensor_log.csv")

    with csv_path.open(newline="", encoding="utf-8") as file:
        records = list(csv.DictReader(file))

    temperatures = [float(record["온도"]) for record in records]
    record_count = len(records)
    average_temperature = (
        sum(temperatures) / record_count if record_count else 0.0
    )
    exceeded_count = sum(
        temperature > THRESHOLD for temperature in temperatures
    )

    print("우리 공장 온도 관제판")
    print(f"기록 수: {record_count}건")
    print(f"평균 온도: {average_temperature:.1f}도")

    if records:
        hottest_record = max(records, key=lambda record: float(record["온도"]))
        print(
            f"가장 높은 온도: {float(hottest_record['온도']):.1f}도 "
            f"({hottest_record['시간']})"
        )
    else:
        print("가장 높은 온도: 기록 없음")

    print(f"{THRESHOLD}도 초과 횟수: {exceeded_count}회")

    for record in sorted(records, key=lambda item: item["시간"]):
        temperature = float(record["온도"])
        bar_length = max(0, int(temperature) - BAR_BASE_TEMPERATURE)
        line = f"{record['시간']} {temperature:.1f}도 {'■' * bar_length}"
        if temperature > THRESHOLD:
            line += " 경보"
        print(line)

    report_path = Path(__file__).with_name("report.html")
    report_path.write_text(build_report(records), encoding="utf-8")


if __name__ == "__main__":
    main()
