"""Bảng kê bưu phẩm Viettel Post: nhận bưu phẩm, trộn các bưu cục, lọc theo khung giờ."""

import re


def make_offices():
    """DỮ LIỆU TẠM: hãy thay bằng hàm make_offices() trong file gốc của đề.

    Mỗi bưu cục là (tên, list (giờ, mã)), list đã xếp theo giờ tăng dần.
    """
    return [
        ("Cầu Giấy", [("07:10", "VP1001"), ("08:00", "VP1004"), ("10:05", "VP1007")]),
        ("Hà Đông", [("07:10", "VP1002"), ("08:50", "VP1005")]),
        ("Long Biên", [("06:55", "VP1003"), ("08:40", "VP1006"), ("11:30", "VP1008")]),
    ]


def check_time(time_text):
    """Trả giờ dạng HH:MM từ 06:00 đến 21:00; sai thì ValueError."""
    time = time_text.strip()
    valid = re.fullmatch(r"([01][0-9]|2[0-3]):[0-5][0-9]", time)
    if not valid or not "06:00" <= time <= "21:00":
        raise ValueError("Giờ phải có dạng HH:MM từ 06:00 đến 21:00")
    return time


def add_parcel(offices, office_text, code, time_text):
    """Thêm bưu phẩm vào cuối một bưu cục; trả (mã, tên bưu cục)."""
    office_text = office_text.strip()
    numbers = [str(k) for k in range(1, len(offices) + 1)]
    if office_text not in numbers:
        raise ValueError("Bưu cục phải từ 1 đến %d" % len(offices))
    name, parcels = offices[int(office_text) - 1]

    code = code.strip().upper()
    if not re.fullmatch(r"VP[0-9]{4}", code):
        raise ValueError("Mã bưu phẩm phải có dạng VP và 4 chữ số")
    for _, office_parcels in offices:
        for _, old_code in office_parcels:
            if old_code == code:
                raise ValueError("Mã bưu phẩm đã có: " + code)

    time = check_time(time_text)
    if parcels and time < parcels[-1][0]:  # giữ bưu cục luôn đã xếp
        raise ValueError(
            "Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (%s)"
            % parcels[-1][0]
        )
    parcels.append((time, code))
    return (code, name)


def merge_two(left, right):
    """Trộn hai list đã xếp theo giờ; trả (list mới, số phép so sánh)."""
    result = []
    i = j = count = 0
    while i < len(left) and j < len(right):
        count += 1
        if left[i][0] <= right[j][0]:  # cùng giờ thì lấy bên trái trước
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])  # chép phần còn lại, không cần so sánh
    result.extend(right[j:])
    return result, count


def merge_all(offices):
    """Trộn lần lượt từng bưu cục vào bảng kê chung; trả (list mới, tổng số phép so sánh)."""
    rows = []
    total = 0
    for _, parcels in offices:
        rows, count = merge_two(rows, parcels)
        total += count
    return rows, total


def in_window(offices, start_text, end_text):
    """Các bưu phẩm có giờ nhận từ start đến end (tính cả hai đầu)."""
    start = check_time(start_text)
    end = check_time(end_text)
    if start > end:
        raise ValueError("Giờ bắt đầu không được muộn hơn giờ kết thúc")
    rows, _ = merge_all(offices)
    return [row for row in rows if start <= row[0] <= end]
