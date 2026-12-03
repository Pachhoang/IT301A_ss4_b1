"""Tìm giao dịch lớn nhất trong tháng cho màn hình "Quản lý chi tiêu" của ví MoMo."""


def largest(transactions):
    # Số tiền lớn nhất trong list transactions. List rỗng: trả về None.
    # Cơ sở 1: list rỗng, ứng dụng ẩn thẻ nên trả về None.
    if len(transactions) == 0:
        return None
    # Cơ sở 2: một phần tử thì chính nó là lớn nhất (cũng là điểm dừng của đệ quy).
    if len(transactions) == 1:
        return transactions[0]
    # Gọi đệ quy ĐÚNG MỘT LẦN và lưu kết quả vào biến: n phần tử chỉ cần n lời gọi.
    # (Gọi hai lần trên cùng phần còn lại làm số lời gọi nhân đôi sau mỗi tầng.)
    rest_largest = largest(transactions[1:])
    if transactions[0] > rest_largest:
        return transactions[0]
    return rest_largest


if __name__ == "__main__":
    june = [150000, 2500000, 49000, 1000000, 320000]
    print("Giao dịch lớn nhất tháng 6:", largest(june))
    print("Một giao dịch:", largest([75000]))
    print("Tháng chưa có giao dịch:", largest([]))
    growing = [10000 * k for k in range(1, 31)]
    print("30 giao dịch tăng dần:", largest(growing))
    print("Số giao dịch tháng 6 không đổi:", len(june))
