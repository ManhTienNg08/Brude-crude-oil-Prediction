# Báo cáo: đánh giá lại mô hình dự báo giá Brent (phần VPI trong SOP)

## 1. Đã làm gì

SOP viết rằng tôi đã đánh giá lại mô hình LSTM dự báo giá Brent ở VPI bằng dữ liệu công khai:
so với dự báo naive, dùng MASE, chuyển sang log returns với benchmark return bằng 0, và
đánh giá theo rolling forecast origin. Repo chưa có code cho phần này, nên nhánh
`vpi-forecasting` dựng lại toàn bộ:

- **Dữ liệu:** giá Brent giao ngay theo ngày của EIA (`data/brent-daily.csv`), từ 2010.
- **Mô hình:** LSTM cơ bản, dựng lại theo trí nhớ, không phải model hay dữ liệu gốc của VPI.
  Cửa sổ 30 ngày, 1 lớp 50 unit, Adam, early stopping trên 10% cuối tập train, 5 seed.
  Mọi tham số được cố định trước lần chạy đầu (`configs/vpi.yaml`), không chỉnh theo tập test.
- **Dự báo 1 bước:** mỗi ngày dự báo chỉ dùng giá thật của các ngày trước đó.

| Thí nghiệm | Thiết lập | Benchmark |
|---|---|---|
| E1 – mức giá | Train 01/2010–05/2023, test 01/06–31/08/2023 (65 ngày giao dịch) | Naive: giá hôm qua |
| E2 – log returns | Rolling origin 01/2019–08/2023 (1.184 ngày), huấn luyện lại mỗi 20 ngày trên toàn bộ dữ liệu từ 2010 (60 lần) | Return bằng 0 (tương đương naive trên giá) |

## 2. Kết quả

Trung bình 5 seed (độ lệch chuẩn giữa các seed trong ngoặc).

| | LSTM | Benchmark |
|---|---|---|
| E1 MAPE | 1,34% (0,02) | naive 1,35% |
| E1 MASE | 0,95 (0,02) | naive 0,96 |
| E1 kiểm định Diebold–Mariano (sai số tuyệt đối) | p = 0,34 trung bình; từng seed từ 0,14 đến 0,50 | |
| E2 MSE so với return 0 | thấp hơn 0,19% (0,11) | |
| E2 MAE so với return 0 | cao hơn 0,08% (0,06) | |
| E2 tỷ lệ đoán đúng chiều tăng/giảm | 48,8% | |
| E2 kiểm định Diebold–Mariano (sai số bình phương) | p = 0,57 trung bình | |

Nguồn: `results/summaries/vpi/table_vpi_levels.csv`, `table_vpi_returns.csv`.

**Chạy kiểm tra với 2 seed khác (6 và 7)** (`results/summaries/vpi_check_seeds67/`): MAPE của LSTM
là 1,31% và 1,40% (naive vẫn 1,35%); ở seed 7, LSTM còn kém naive có ý nghĩa thống kê
(DM p = 0,02). Trên log returns, MSE giảm 0,62% và 0,59%, MAE gần như bằng return 0, DM p ≈ 0,28.
Gộp cả 7 seed: MAPE của LSTM nằm trong khoảng 1,31–1,40%, mức giảm MSE trong khoảng 0,06–0,62%.
Kết luận không đổi: LSTM không tách biệt được khỏi benchmark đơn giản, và kết quả dao động theo
seed nhiều hơn chênh lệch giữa LSTM với benchmark.

![Dự báo trong giai đoạn test](../results/figures/vpi/fig5_vpi_test_window.png)

Hình 5. Giá thật, dự báo naive và dự báo LSTM (trung bình 5 seed) từ tháng 6 đến tháng 8/2023.
Đường LSTM gần như trùng đường naive: mô hình về cơ bản học cách lặp lại giá hôm qua.

![Sai số log returns cộng dồn](../results/figures/vpi/fig6_vpi_returns_cumulative.png)

Hình 6. Tổng cộng dồn của (sai số bình phương của return 0 − sai số bình phương của LSTM),
mỗi đường một seed. Đường đi lên khi LSTM tốt hơn. Gần như toàn bộ phần LSTM thắng nằm ở
tháng 3–5/2020 (giá sụp vì COVID). **Nếu bỏ ba tháng đó, MSE của LSTM cao hơn return 0 khoảng
0,51%**, tức LSTM kém hơn dự báo "không đổi".

## 3. So với SOP

| SOP viết | Kết quả thật | Kết luận |
|---|---|---|
| Naive đạt MAPE 3,21%, gần LSTM | Naive 1,35%, LSTM 1,34% | Kết luận "gần nhau" **đúng**, nhưng con số **3,21% không tái lập được** |
| LSTM chỉ cải thiện 1,26% so với return 0 | Cải thiện 0,19% theo MSE, kém hơn 0,08% theo MAE, không có ý nghĩa thống kê | Kết luận "cải thiện rất ít" **đúng, thậm chí mạnh hơn**; con số **1,26% không tái lập được** |

Từ nay nên dùng con số thật. Gợi ý câu thay thế trong SOP:

> *On public Brent data, a naive forecast that repeated the previous day's price achieved a
> MAPE of 1.35% from June to August 2023, against 1.34% for my LSTM, and a Diebold–Mariano test
> found no significant difference. On daily log-returns with a rolling forecast origin, the
> LSTM reduced mean squared error by less than 1% relative to a zero-return forecast, and that
> small gain came entirely from the March–May 2020 crash.*

(Câu "came entirely from the March–May 2020 crash" đúng ở cả 7 seed: bỏ ba tháng đó, MSE của
LSTM cao hơn return 0 từ 0,27% đến 0,80%.)

## 4. Giải thích khi phỏng vấn

- **Vì sao naive mạnh trên mức giá?** Giá Brent gần như random walk: giá hôm nay ≈ giá hôm qua
  cộng một cú sốc khó đoán. Mọi mô hình bám theo giá hôm qua đều có MAPE thấp, nên MAPE thấp
  không nói lên khả năng dự báo.
- **Vì sao chuyển sang log returns?** Đó là phần thay đổi thật sự cần dự báo. Dự báo naive
  trên giá chính là dự báo return bằng 0, nên đây là phép so sánh công bằng.
- **MASE < 1 có nghĩa LSTM tốt không?** Không hẳn. MASE chia cho sai số của naive *trên tập
  train*; ở đây naive cũng có MASE 0,96 vì giai đoạn test ít biến động hơn tập train. Điều
  đáng xem là LSTM và naive gần như bằng nhau.
- **Kiểm định Diebold–Mariano kiểm tra gì?** Hai mô hình có sai số kỳ vọng bằng nhau hay không,
  dựa trên chuỗi chênh lệch sai số theo ngày. p lớn nghĩa là **chưa đủ bằng chứng** về khác
  biệt, không có nghĩa hai mô hình chắc chắn như nhau.
- **Vì sao phần thắng tập trung vào 2020?** Khi giá biến động cực mạnh, sai số bình phương bị
  vài ngày cực đoan chi phối. MSE vì vậy rất nhạy với một giai đoạn ngắn, trong khi MAE (ít
  nhạy hơn) cho thấy LSTM không tốt hơn.

## 5. Giới hạn

- Không phải model, dữ liệu hay giai đoạn huấn luyện gốc ở VPI. Con số so sánh được, không
  trùng khớp với dự án năm 2023.
- Ở E1, early stopping không dừng trước 100 epoch ở cả 5 seed. Cấu hình không được chỉnh lại
  để tránh chọn theo tập test.
- Chỉ có Brent; không có chuỗi giá LPG và khí tự nhiên theo ngày công khai trong repo.
- Một giai đoạn test duy nhất cho E1 (65 ngày), nên kiểm định có ít dữ liệu.

## 6. Chạy lại

```bash
pip install -r requirements-vpi.txt
python scripts/run_vpi.py --config configs/vpi.yaml
python scripts/run_vpi.py --config configs/vpi.yaml --seeds 6 7 --name vpi_check_seeds67
```
