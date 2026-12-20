"""Tính điểm đánh giá trung bình của tài xế."""


def _normalize_driver(driver):
    """Chuẩn hóa mã tài xế; O(độ dài mã)."""
    if not isinstance(driver, str):
        return None
    driver = driver.strip().upper()
    return driver if driver else None


def _unpack_rating(rating):
    """Đọc tuple/list (mã, sao) hoặc dict; kiểm tra đánh giá hợp lệ O(1)."""
    if isinstance(rating, (tuple, list)) and len(rating) >= 2:
        driver, stars = rating[0], rating[1]
    elif isinstance(rating, dict):
        driver = rating.get("driver", rating.get("driver_id"))
        stars = rating.get("stars", rating.get("rating"))
    else:
        return None, None

    driver = _normalize_driver(driver)
    if driver is None or isinstance(stars, bool):
        return None, None
    if not isinstance(stars, (int, float)) or not float(stars).is_integer() or not 1 <= stars <= 5:
        return None, None
    return driver, stars


def averages_v1(ratings, drivers):
    """Giải pháp 1: chuẩn hóa trước, sau đó mỗi tài xế quét toàn bộ đánh giá.
    Thời gian O(n + k*n), bộ nhớ phụ O(n+k).
    """
    prepared = []
    for rating in ratings:
        prepared.append(_unpack_rating(rating))

    result = {}
    for driver in drivers:
        driver_code = _normalize_driver(driver)
        if driver_code is None or driver_code in result:
            continue
        total = 0
        count = 0
        for rating_driver, stars in prepared:
            if rating_driver == driver_code and stars is not None:
                total += stars
                count += 1
        if count == 0:
            result[driver_code] = (None, 0)
        else:
            result[driver_code] = (round(total / count, 2), count)
    return result


def averages_v2(ratings, drivers):
    """Giải pháp 2: duyệt ratings một lần, gom tổng và số lượng bằng dict.
    Thời gian trung bình O(n+k), bộ nhớ phụ O(k).
    """
    driver_codes = []
    driver_set = set()
    for driver in drivers:
        driver_code = _normalize_driver(driver)
        if driver_code is not None and driver_code not in driver_set:
            driver_codes.append(driver_code)
            driver_set.add(driver_code)

    totals = {}
    counts = {}
    for rating in ratings:
        rating_driver, stars = _unpack_rating(rating)
        if stars is not None and rating_driver in driver_set:
            totals[rating_driver] = totals.get(rating_driver, 0) + stars
            counts[rating_driver] = counts.get(rating_driver, 0) + 1

    result = {}
    for driver_code in driver_codes:
        count = counts.get(driver_code, 0)
        if count == 0:
            result[driver_code] = (None, 0)
        else:
            result[driver_code] = (round(totals[driver_code] / count, 2), count)
    return result


def warning_lines(ratings, drivers, threshold):
    """Dùng giải pháp một lượt để tạo cảnh báo theo thứ tự drivers.
    Thời gian trung bình O(n+k), bộ nhớ phụ O(k).
    """
    averages = averages_v2(ratings, drivers)
    lines = []
    for driver in drivers:
        driver_code = _normalize_driver(driver)
        if driver_code is None:
            continue
        average, count = averages.get(driver_code, (None, 0))
        if count >= 3 and average < threshold:
            lines.append(
                f"{driver_code}: {average:.2f} sao ({count} đánh giá) - cần nhắc nhở"
            )
    return "\n".join(lines) if lines else "Không có tài xế cần nhắc nhở"


if __name__ == "__main__":
    drivers = ["TX1001", "TX1002", "TX1003", "TX1004"]
    ratings = [
        ("tx1001", 5), ("TX1001", 5), ("TX1001", 4),
        ("TX1002", 3), ("TX1002", 3), ("TX1002", 4),
        ("TX1003", 4), ("TX1003", 4), ("TX1003", 3),
        ("TX9999", 5), ("TX1004", 0), ("TX1004", "5"),
    ]
    print(averages_v2(ratings, drivers))
    print(warning_lines(ratings, drivers, 4.0))
    print(averages_v1(ratings, drivers) == averages_v2(ratings, drivers))
