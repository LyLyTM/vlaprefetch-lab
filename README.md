# vlaprefetch-lab

Mô hình đồ chơi chính xác (exact toy models) quanh các con số headline
về lập lịch prefetch kế hoạch cho tác tử VLA phân cấp.

**English summary:** Exact, standard-library-only toy models around the
headline numbers of arXiv:2612.41960: with a 17.6 s reasoning planner,
latency-aware plan prefetching lifts on-time success from 2.9% to 9.7%,
while a 1.4 s local planner shows no significant improvement; a frozen
per-condition rule selector falls behind in 15 of 18 transfers after
latency or deadline changes, by up to 38 and 12 points respectively.
No planner, VLA policy, benchmark or simulation from the paper is
reproduced.

## Nguồn số liệu

Chỉ đọc abstract của arXiv:2612.41960, "Don't Wait for the Brain:
Latency-Aware Plan Prefetching and Re-grounding for Hierarchical VLA
Agents" (Junyan Liu, Cheng Peng, Song Hu, Kun Zou, Peijie Huang,
Bowen Zhang, Xiaojiang Peng, Ah Chung Tsoi, nộp 25/12/2026): tác tử
robot phân cấp ghép planner thị giác–ngôn ngữ chậm với chính sách VLA
nhanh; bộ lập lịch không cần huấn luyện lại, xin kế hoạch trước khi
cần, chọn độ nhìn trước từ độ chính xác lookahead của planner, thời
gian còn lại và độ trễ, rồi re-ground subgoal đã cache trên ảnh hiện
tại khi áp dụng. Đối chứng mạnh là chọn một rule cố định cho từng
điều kiện triển khai trên validation: bộ lập lịch ngang selector đó
với planner thật mà không cần tìm kiếm theo điều kiện (selector hơn
tối đa **6 điểm** với planner tổng hợp); khi độ trễ hoặc deadline đổi
sau khi chọn, rule đóng băng tụt lại ở **15/18** transfer, tối đa
**38 điểm** sau khi đổi độ trễ và **12 điểm** sau khi đổi deadline.
Với thành phần học được và tính toán đo thật, lợi ích giữ nguyên ở
planner suy luận **17,6 s** (on-time success **2,9% → 9,7%**); không
thấy cải thiện có ý nghĩa thống kê với planner cục bộ **1,4 s**.
Abstract không nêu số episode, deadline, thời gian thực thi subgoal
hay độ chính xác lookahead — mọi thứ ngoài headline là hình thức hoá
tự dựng và ghi rõ như vậy.

## Phát hiện chính (kiểm chứng bằng test + benchmark)

- **Gấp 3,34 lần nhưng mới đóng 7,00% headroom.** 2,9% → 9,7% là
  +6,8 điểm, tỉ lệ 97/29 ≈ 3,345, odds ratio 94187/26187 ≈ 3,597 —
  nhưng phần headroom đóng được chỉ 68/971 ≈ 7,00%, vẫn còn 90,3%
  episode trễ hạn, và cần 250/17 ≈ 14,7 episode cho mỗi episode
  on-time tăng thêm. Headline tương đối lớn, tuyệt đối còn thấp —
  đúng như abstract tự nhận.
- **Đảo ngược làm tròn:** hai tỉ lệ 2,9%/9,7% (1 chữ số thập phân)
  chỉ tương thích với mẫu số episode nhỏ nhất n = 103 (3 → 10
  episode); trong n ≤ 500 chỉ 41/500 giá trị n cho được cả hai tỉ lệ
  đã làm tròn. Abstract không nêu n nên không suy ngược được độ
  chắc chắn từ hai con số này một mình.
- **Prefetch chỉ giấu được độ trễ khi thực thi đủ dài.** Đồ chơi
  pipeline 5 subgoal (planner tuần tự, plan i sẵn sàng tại (i+1)L):
  với L = 17,6 s và thời gian thực thi e = 1 s, makespan chỉ giảm
  93 → 89 s (×1,045) vì planner là nút thắt; e = 20 s thì
  188 → 117,6 s (×1,599). Ngược lại L = 1,4 s, e = 1 s đã cho
  ×1,500 nhưng tổng thời gian vốn đã ngắn.
- **Census lật deadline giải thích kết quả null ở 1,4 s.** Lưới
  e = 0,5–20 s × deadline 10–200 s (1560 ô, 5 subgoal): prefetch lật
  trễ → đúng hạn ở 330/1560 ô (21,2%) với L = 17,6 s nhưng chỉ
  39/1560 ô (2,5%) với L = 1,4 s — ít hơn 8,5 lần. Ít ô lật được
  thì ít cơ hội thấy cải thiện có ý nghĩa, khớp với "không có ý
  nghĩa thống kê" ở planner nhanh mà không cần giả định thêm.
- **Lookahead cần vs lookahead còn đúng.** Giấu 17,6 s cần nhìn
  trước k subgoal với k·e ≥ 17,6: e = 1 s cần k = 18, e = 2 s cần
  9, e = 5 s cần 4. Nhưng đồ chơi độ đúng suy giảm a^k: a = 9/10
  chỉ giữ a^k ≥ 1/2 tới k = 6, a = 4/5 tới k = 3, a = 19/20 tới
  k = 13. Vùng khả thi là giao của hai ràng buộc — đây là lý do
  chọn độ nhìn trước theo độ chính xác lookahead (và re-ground khi
  áp dụng) là phần cốt lõi, không phải chi tiết phụ.
- **Rule đóng băng tụt 15/18 là tín hiệu thật, không phải nhiễu.**
  Tỉ lệ 5/6 ≈ 83,3%, Wilson95 [60,8%; 94,2%], sign test chính xác
  P(X ≥ 15 | Bin(18, 1/2)) = 247/65536 ≈ 0,377%. Phạt đổi độ trễ
  (38 điểm) gấp 19/6 ≈ 3,17 lần phạt đổi deadline (12 điểm), và gấp
  19/3 ≈ 6,33 lần lợi thế tối đa 6 điểm của selector với planner
  tổng hợp — lợi thế chọn rule theo điều kiện bị xoá sạch chỉ cần
  điều kiện trôi một lần.
- **McNemar từ marginal:** chỉ với hai tỉ lệ 2,9%/9,7%, χ² McNemar
  bị chặn trong [3,67; 6,80] tại n = 100 (chưa chắc qua ngưỡng
  3,841), [3,78; 7,00] tại n = 103, nhưng [18,35; 34,00] tại
  n = 500. Ý nghĩa thống kê của headline phụ thuộc n và cách ghép
  cặp mà abstract không công bố.

## Chạy

```bash
python3 -m unittest discover -s tests -v   # 26 test
python3 benchmarks/bench.py                # 7 bảng số liệu
```

Thư viện chuẩn thuần, số học chính xác bằng `fractions.Fraction`
(Wilson interval là helper float duy nhất).

## Giới hạn

Chỉ đọc abstract; không tái lập planner/VLA/benchmark/mô phỏng gốc,
không biết số episode, deadline, phân phối thời gian thực thi hay độ
chính xác lookahead thật. Mô hình pipeline/lookahead/census là đồ
chơi tự dựng để soi các con số headline, không phải bằng chứng về hệ
thống gốc. Bản v0.2 (nếu làm): đọc toàn văn lấy n episode, deadline,
thời gian subgoal và đường cong độ chính xác lookahead gốc để đối
chiếu.
