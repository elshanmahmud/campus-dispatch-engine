def select_service_windows(intervals):
    intervals = sorted(intervals, key=lambda x: x["end"])

    selected = []
    last_end = None

    for interval in intervals:
        if last_end is None or interval["start"] >= last_end:
            selected.append(interval)
            last_end = interval["end"]

    return selected


if __name__ == "__main__":
    intervals = [
        {"id": "S1", "start": 1, "end": 4},
        {"id": "S2", "start": 3, "end": 5},
        {"id": "S3", "start": 0, "end": 6},
        {"id": "S4", "start": 5, "end": 7},
        {"id": "S5", "start": 8, "end": 9},
        {"id": "S6", "start": 5, "end": 9}
    ]

    result = select_service_windows(intervals)

    print("Selected service windows:")

    for interval in result:
        print(interval["id"], interval["start"], "-", interval["end"])