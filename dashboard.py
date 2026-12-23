import csv
from pathlib import Path

THRESHOLD = 58
BAR_BASE_TEMPERATURE = 45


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


if __name__ == "__main__":
    main()
