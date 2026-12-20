import pytest
from diem_danh_gia import averages_v1, averages_v2, warning_lines


def test_ket_qua_co_ban():
    ratings = [
        ("tx1001", 5), ("TX1001", 5), ("TX1001", 4),
        ("TX1002", 3), ("TX1002", 3), ("TX1002", 4),
        ("TX1003", 4), ("TX1003", 4), ("TX1003", 3),
    ]
    expected = {
        "TX1001": (4.67, 3), "TX1002": (3.33, 3),
        "TX1003": (3.67, 3), "TX1004": (None, 0),
    }
    assert averages_v1(ratings, ["TX1001", "TX1002", "TX1003", "TX1004"]) == expected
    assert averages_v2(ratings, ["TX1001", "TX1002", "TX1003", "TX1004"]) == expected


def test_bo_qua_sao_khong_hop_le():
    ratings = [("TX1", 0), ("TX1", 6), ("TX1", 4.5),
               ("TX1", "5"), ("TX1", True), ("TX1", 5)]
    expected = {"TX1": (5.0, 1)}
    assert averages_v1(ratings, ["TX1"]) == expected
    assert averages_v2(ratings, ["TX1"]) == expected


def test_chuan_hoa_va_tai_xe_ngoai_danh_sach():
    ratings = [(" tx1 ", 4), ("TX9999", 1), ("tx1", 2)]
    assert averages_v1(ratings, ["TX1"]) == {"TX1": (3.0, 2)}
    assert averages_v2(ratings, ["TX1"]) == {"TX1": (3.0, 2)}


def test_tai_xe_chua_co_danh_gia():
    assert averages_v1([], ["TX1"]) == {"TX1": (None, 0)}
    assert averages_v2([], ["TX1"]) == {"TX1": (None, 0)}
    assert warning_lines([], ["TX1"], 4) == "Không có tài xế cần nhắc nhở"


def test_warning_can_danh_gia_va_dung_thu_tu():
    ratings = [
        ("TX2", 2), ("TX2", 3), ("TX2", 3),
        ("TX1", 1), ("TX1", 2), ("TX1", 3),
        ("TX3", 1), ("TX3", 2),
    ]
    assert warning_lines(ratings, ["TX1", "TX2", "TX3"], 4) == (
        "TX1: 2.00 sao (3 đánh giá) - cần nhắc nhở\n"
        "TX2: 2.67 sao (3 đánh giá) - cần nhắc nhở"
    )


def test_dict_va_ma_trung_sau_chuan_hoa():
    ratings = [{"driver": "tx1", "stars": 4},
               {"driver_id": "TX1", "rating": 2}]
    assert averages_v2(ratings, ["TX1", "tx1"]) == {"TX1": (3.0, 2)}
