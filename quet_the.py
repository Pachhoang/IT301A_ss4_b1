"""Nghiệp vụ nhật ký quẹt thẻ ra vào tòa nhà văn phòng Viettel Tower.

Mỗi lượt quẹt là một list: [mã thẻ, giờ quẹt tính bằng phút từ 00:00]. Nhật ký xếp theo thời gian, cũ trước mới sau.
"""
import timeit

SAMPLE_LOGS = [
    ["VT1024", 470], ["VT2048", 475], ["VT1024", 485], ["VT3001", 490],
    ["VT2048", 520], ["VT1024", 720], ["VT3001", 725], ["VT4096", 810],
]

DIGITS = "0123456789"
TIME_ERROR = "Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59"
CARD_ERROR = "Mã thẻ phải gồm VT và 4 chữ số"


def make_logs():
    """Có sẵn. Trả về bản sao nhật ký mẫu."""
    return [log[:] for log in SAMPLE_LOGS]


def make_big_logs(n):
    """Có sẵn. Nhật ký giả lập n lượt (xếp theo thời gian) dùng để đo hiệu năng."""
    return [[f"VT{1000 + k % 500}", k * 1440 // n] for k in range(n)]


def to_text(minute):
    """Có sẵn. 485 -> "08:05"."""
    return f"{minute // 60:02d}:{minute % 60:02d}"


def parse_time(text):
    """Đổi "HH:MM" thành số phút từ 00:00. Sai dạng hoặc ngoài 00:00-23:59 báo
    ValueError("Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59")."""
    text = text.strip()
    if len(text) != 5 or text[2] != ":":
        raise ValueError(TIME_ERROR)
    hour_text = text[:2]
    minute_text = text[3:]
    # Chỉ nhận chữ số 0-9: int() còn chấp nhận " 9", "+9", "-0".
    if any(char not in DIGITS for char in hour_text + minute_text):
        raise ValueError(TIME_ERROR)
    hour = int(hour_text)
    minute = int(minute_text)
    if hour > 23 or minute > 59:
        raise ValueError(TIME_ERROR)
    return hour * 60 + minute


def latest(logs, k):
    """List k lượt gần nhất, mới nhất trước (ít hơn k thì trả tất cả); không làm đổi logs."""
    # Đi lùi từ cuối và chỉ tạo list k phần tử (không đảo cả nhật ký): thời gian và bộ nhớ O(k).
    newest = len(logs) - 1
    stop = max(len(logs) - k, 0) - 1
    return [logs[i] for i in range(newest, stop, -1)]


def add_swipe(logs, card, time_text):
    """Ghi lượt quẹt vào cuối nhật ký, trả về lượt mới. Lỗi (nhật ký giữ nguyên):
    "Mã thẻ phải gồm VT và 4 chữ số", thông báo của parse_time,
    "Giờ quẹt không được sớm hơn lượt trước (<HH:MM>)"."""
    card = card.strip().upper()
    if len(card) != 6 or not card.startswith("VT") or any(char not in DIGITS for char in card[2:]):
        raise ValueError(CARD_ERROR)
    minute = parse_time(time_text)
    # Nhật ký luôn xếp theo thời gian nên chỉ cần so với lượt cuối: O(1).
    if logs and minute < logs[-1][1]:
        raise ValueError(f"Giờ quẹt không được sớm hơn lượt trước ({to_text(logs[-1][1])})")
    # Kiểm tra xong mới ghi, nên lỗi không làm đổi nhật ký.
    swipe = [card, minute]
    logs.append(swipe)
    return swipe


def count_card(logs, card):
    """Số lượt quẹt của một thẻ (không phân biệt hoa thường)."""
    wanted = card.strip().upper()
    count = 0
    # Thời gian O(n) (phải xét từng lượt), bộ nhớ phụ O(1).
    for log in logs:
        if log[0].upper() == wanted:
            count += 1
    return count


def busiest_hour(logs):
    """(giờ đông nhất 0-23, số lượt trong giờ đó); bằng nhau lấy giờ sớm hơn; nhật ký rỗng trả (None, 0).
    Dùng một list 24 bộ đếm: bộ nhớ phụ không tăng theo số lượt."""
    # Đúng 24 ô, không phụ thuộc số lượt: bộ nhớ phụ O(1); duyệt một lần: thời gian O(n).
    counts = [0] * 24
    for log in logs:
        counts[log[1] // 60] += 1
    peak_hour = 0
    for hour in range(1, 24):
        # Dùng ">" để khi bằng nhau vẫn giữ giờ sớm hơn.
        if counts[hour] > counts[peak_hour]:
            peak_hour = hour
    if counts[peak_hour] == 0:
        return None, 0
    return peak_hour, counts[peak_hour]


def benchmark(sizes, number=10):
    """Đo bằng timeit trên make_big_logs(n) với từng n trong sizes. Trả về list bộ
    (n, ms một lần count_card(logs, "VT1000"), ms một lần busiest_hour(logs))."""
    rows = []
    for n in sizes:
        logs = make_big_logs(n)  # Dựng dữ liệu ngoài phần đo thời gian.
        # Mỗi phép đo chạy 5 lượt, lấy lượt nhanh nhất để bớt nhiễu do máy bận việc khác.
        count_seconds = min(timeit.repeat(lambda: count_card(logs, "VT1000"), number=number, repeat=5)) / number
        busiest_seconds = min(timeit.repeat(lambda: busiest_hour(logs), number=number, repeat=5)) / number
        rows.append((n, count_seconds * 1000, busiest_seconds * 1000))
    return rows
