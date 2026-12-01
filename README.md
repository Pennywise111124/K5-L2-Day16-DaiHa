# Day 16 · Đề C · Chọn mẫu đa dạng trong ngân sách gán nhãn

So sánh hai cách chọn cùng số ảnh. Đo mức đa dạng và xem mỗi cách còn giữ được bao nhiêu mẫu khó. Đây là bài làm theo nhóm.

**Nhóm 2A202604070** · **Dữ liệu: VR-TSD (biển báo giao thông Việt Nam), tập valid 1259 ảnh.** Kết quả chính (K = 15, đối chứng 200 seed ngẫu nhiên): chọn theo độ đa dạng phủ **nhiều nhóm cảnh hơn rõ** (14 so với 10,90 ± 1,58), **chưa khác biệt rõ** về lớp biển phủ được (17 so với 14,34 ± 2,40) và **không giữ được nhiều mẫu khó hơn** (6/15 so với 7,82 ± 1,90). Chi tiết ở phần [Khung báo cáo nộp bài](#khung-báo-cáo-nộp-bài).

## Cấu trúc repo

| Tệp | Nội dung |
| --- | --- |
| `run_c.py` | Toàn bộ quy trình: đọc kho VR-TSD, embedding, hai cách chọn, đo chỉ số, 200 seed đối chứng |
| `check_submission.py` | Kiểm tra định dạng và tính nhất quán của bài nộp, liệt kê những mục còn trống |
| `requirements.txt` | Phiên bản thư viện đã dùng |
| `submission.json` | Cấu hình thử nghiệm (mã nhóm, giao thức) |
| `data_manifest.csv` | Nguồn, quyền sử dụng và checksum của 29 ảnh được chọn |
| `evidence/selected.csv` | 15 ảnh mỗi cách, kèm `verified` và `scene_id` |
| `evidence/pairs.csv` | 10 cặp mỗi cách đã kiểm gần trùng |
| `evidence/metrics.json`, `evidence/multiseed.json` | Chỉ số lần chạy chính và 200 seed đối chứng |
| `demo/app.py`, `demo/index.html` | Giao diện demo: bấm nút chạy và xem chỉ số, ảnh, cặp trên trang |

**Chạy lại:** `pip install -r requirements.txt` rồi `python run_c.py --data "<thư mục VR-TSD>"` (hoặc đặt biến môi trường `VRTSD_DIR`). Thư mục VR-TSD phải có `data.yaml`, `valid/images` và `valid/labels`.

**Kiểm tra bài nộp:** `python check_submission.py` (kiểm tra tiêu đề cột, hạng 1..K, cặp nằm trong danh sách đã chọn, và cảnh báo các mục còn trống).

**Giao diện demo:** `python demo\app.py` rồi mở `http://localhost:8765`, bấm **Chạy demo**. Giao diện chạy `run_c.py --out demo_out...`, nên kết quả demo nằm trong `demo_out*/` và không ghi đè các tệp nộp bài. Trên giao diện có thể đổi **K** và chọn **kho chọn lọc**.

**Benchmark thêm (chỉ để demo, không phải số liệu bài nộp):** `python run_c.py --pool curated --k 25 --out demo_out_curated`. Kho chọn lọc chỉ giữ các ảnh có ít nhất một ảnh gần trùng (pHash ≤ 10) trong kho (528 trong 1259 ảnh), theo quy tắc xác định không dùng embedding. Kho này khớp kịch bản của đề C (kho có nhiều ảnh giống nhau) nhưng không đại diện cho toàn bộ tập valid. Ở K = 25, chọn ngẫu nhiên trúng trung bình 2,71 cặp gần trùng (94,5% số seed trúng ít nhất một cặp), farthest-first luôn 0, nhưng farthest-first lấy ít mẫu khó hơn rõ (9 so với 15,4).

**Dữ liệu:** VR-TSD v2, Roboflow Universe ([vietnam-traffic-sign-recognition-benchmark/vr-tsd](https://universe.roboflow.com/vietnam-traffic-sign-recognition-benchmark/vr-tsd/dataset/2)), giấy phép CC BY 4.0. Bộ dữ liệu gồm hơn 8000 ảnh nên không đưa vào repo; đã tải từ nguồn trên.


## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề C. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Chốt `K` trong khoảng **15–25 ảnh** và dùng cùng kho cho cả hai cách. Đối chứng có thể chọn ngẫu nhiên hoặc chỉ chọn theo điểm tin cậy thấp.
- Điền `evidence/selected.csv`. Ghi `method=baseline` hoặc `method=proposed`, đánh `rank` từ 1 đến `K` cho mỗi cách. `verified=true` khi đã xác minh ảnh là mẫu khó, `false` khi đã kiểm và ảnh không khó. Dùng `scene_id=unknown` nếu chưa xác định được cảnh.
- Trong `evidence/pairs.csv`, cả `left_id` và `right_id` phải có trong `selected.csv` với cùng `method`. Ghi mỗi cặp một lần. Cùng cách lấy và kiểm cặp cho hai phương pháp. Nếu chỉ kiểm một phần, ghi số cặp đã kiểm của mỗi cách.
- Báo số nhóm cảnh, số cặp gần trùng trên số cặp đã kiểm và tỷ lệ mẫu khó. Hiển thị các ảnh đã chọn bằng tư liệu được phép chia sẻ. Dùng nhãn hoặc nhận xét độc lập để kiểm chứng độ đa dạng.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Mẫu trong danh sách đã chọn phải thuộc `pool`. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "C",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "image",
    "baseline": {
      "name": "Chọn ngẫu nhiên",
      "seed": 16
    },
    "proposed": {
      "name": "Chọn từ nhiều cụm ảnh",
      "seed": 16
    },
    "split_rule": "Cả hai cách chọn từ cùng kho ứng viên.",
    "verification_rule": "Dùng nhãn xem lại bằng mắt để xác nhận cảnh và các mẫu khó.",
    "k": 15,
    "pair_review_rule": "Lấy cùng số cặp theo một quy tắc cho mỗi cách rồi kiểm bằng mắt.",
    "hard_sample_rule": "Mẫu khó có đối tượng mục tiêu bị che khuất một phần."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
img-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

Bảng `selected.csv` trích hai dòng đầu của mỗi cách. Với `K=15`, tiếp tục điền hạng 3 đến 15 cho mỗi cách, rồi thêm các cặp thực sự đã kiểm.

`evidence/selected.csv`

```csv
method,rank,sample_id,verified,reference,scene_id
baseline,1,img-01,true,README.md,scene-01
baseline,2,img-02,false,README.md,scene-01
proposed,1,img-16,true,README.md,scene-08
proposed,2,img-17,false,README.md,scene-09
```

`evidence/pairs.csv`

```csv
method,left_id,right_id,near_duplicate,reference
baseline,img-01,img-02,true,README.md
proposed,img-16,img-17,false,README.md
```

Trong các dòng minh họa, cặp đối chứng gần trùng còn cặp đề xuất không gần trùng. Tính tỷ lệ mẫu khó và số nhóm cảnh sau khi điền đủ danh sách của hai cách.

## Khung báo cáo nộp bài

### Vấn đề và nghiên cứu

**Nhóm:** 2A202604070 · **Đề:** C · **Phạm vi:** từ kho 1259 ảnh biển báo giao thông Việt Nam (coi như chưa gán nhãn), chọn K = 15 ảnh để gán nhãn.

**Giả thuyết:** chọn ảnh theo độ đa dạng (farthest-first trên embedding) phủ nhiều nhóm cảnh và lớp biển hơn chọn ngẫu nhiên, và giữ được mẫu khó không kém.

**Tài liệu kỹ thuật đã đọc:** Wang & Zhao, *Uncertainty Meets Diversity: A Comprehensive Active Learning Framework for Indoor 3D Object Detection*, CVPR 2025 ([arXiv:2503.16125](https://arxiv.org/abs/2503.16125); mục R03 trong slide Day 16). Bài nghiên cứu active learning cho phát hiện vật thể 3D trong nhà, chọn mẫu cần gán nhãn bằng hai tiêu chí: *độ không chắc chắn* (phát hiện sai hoặc bỏ sót vật thể) và *độ đa dạng* (đa dạng phân bố lớp và loại cảnh, dùng một ngân hàng nguyên mẫu theo lớp). Theo tóm tắt của tác giả, chỉ với 10% ngân sách gán nhãn, phương pháp đạt trên 85% hiệu năng khi gán nhãn đầy đủ trên SUN RGB-D và ScanNetV2. **Điều nhóm lấy từ bài:** ý tưởng chọn mẫu theo độ đa dạng. **Điều nhóm làm khác:** bài toán của nhóm là ảnh 2D biển báo giao thông và không có detector, nên bỏ tiêu chí không chắc chắn; độ đa dạng được đo trực tiếp trên embedding (farthest-first) và không dùng nhãn lớp khi chọn mẫu.

**Lý do chọn phương pháp:** farthest-first đơn giản, tất định, chạy trên CPU và dễ chạy lại.

### Mô tả solution

Mục tiêu: từ kho N ảnh, chọn K ảnh **khác nhau về nội dung** để gán nhãn. Solution gồm ba bước: biến ảnh thành vector, chọn ảnh bằng farthest-first, rồi đo kết quả bằng các chỉ số độc lập. Mã nằm trong `run_c.py` (hàm `farthest_first`).

**Bước 1, embedding.** Mỗi ảnh đi qua ResNet18 (trọng số ImageNet của torchvision, bỏ lớp phân loại cuối) để lấy một vector 512 chiều, sau phép tiền xử lý chuẩn của torchvision. Vector được chuẩn hóa L2, tức độ dài bằng 1. Embedding chỉ tính một lần cho cả kho rồi lưu cache (`.cache/feats.npz`). Hai ảnh giống nhau về nội dung có hai vector gần cùng hướng.

**Bước 2, khoảng cách `d = 1 − cosine`.** Cosine đo góc giữa hai vector: 1 là cùng hướng, gần 0 là khác nhau. Vì vector đã dài bằng 1, cosine chính là tích vô hướng nên tính cho cả kho chỉ cần một phép nhân ma trận. `d = 0` là giống hệt, `d` càng lớn càng khác. Dùng cosine vì nó chỉ so hướng và bỏ qua độ dài vector (phụ thuộc độ tương phản, độ sáng chứ không phải nội dung).

**Bước 3, farthest-first (k-center tham lam).**

```
chọn ảnh đầu tiên = ảnh gần "ảnh trung bình" của cả kho nhất      # tất định, không cần seed
d[j] = 1 − cosine(ảnh j, ảnh đầu tiên)    # d[j] = khoảng cách từ ảnh j đến ảnh đã chọn gần nó nhất
lặp cho đến khi đủ K ảnh:
    chọn ảnh có d lớn nhất                                         # ảnh "chưa được phủ" nhất
    d[j] = min(d[j], 1 − cosine(ảnh j, ảnh vừa chọn))              # cập nhật d
```

Mỗi ảnh mới là ảnh khác biệt nhất so với tất cả những gì đã chọn, nên K ảnh trải rộng trong không gian đặc trưng. Độ phức tạp là N × K phép tính, rất nhẹ.

**Loại ảnh gần ảnh đã chọn: loại ngầm, không có phân cụm.** Solution không phân cụm, không có ngưỡng loại và không gạch ảnh nào khỏi kho. Việc loại xảy ra ngầm qua mảng `d`: ảnh nằm sát một ảnh đã chọn có `d` rất nhỏ nên không bao giờ là ảnh có `d` lớn nhất, và vì thế không được chọn. Hệ quả có thể kiểm chứng: farthest-first cho **0 cặp gần trùng** ở mọi K và mọi kho đã thử, trong khi chọn ngẫu nhiên trúng cặp gần trùng khi kho có nhiều ảnh giống nhau.

Ví dụ: kho gồm hai ảnh tàu giống nhau, một ảnh chim, một ảnh pizza. Sau khi chọn tàu 1, `d` của tàu 2 là 0,05 (rất nhỏ), của chim là 0,60, của pizza là 0,55. Vòng sau chọn chim, rồi pizza; tàu 2 không bao giờ được chọn vì đã bị tàu 1 "phủ".

**Solution không làm những gì:**
- Không dùng nhãn để chọn: nhãn chỉ dùng để đo sau khi đã chọn xong.
- Không biết ảnh nào là mẫu khó: không có điểm không chắc chắn của detector. Vì vậy mẫu khó không tăng.
- Dễ chọn ảnh ngoại lệ, vì ảnh càng khác mọi ảnh còn lại thì `d` càng lớn (ví dụ `img-0680`, xem phần phân tích lỗi).

**Đối chứng:** chọn ngẫu nhiên K ảnh (seed 16) từ cùng kho, cùng K; chạy thêm 200 seed ngẫu nhiên để so công bằng thay vì dựa vào một lần chạy.

**Đo kết quả, độc lập với embedding dùng để chọn mẫu:**
- *Nhóm cảnh*: số lớp biển chiếm nhiều nhất trong ảnh, đếm số lớp khác nhau trong K ảnh.
- *Lớp biển phủ được*: số lớp biển khác nhau trong K ảnh, tính mọi biển chứ không chỉ lớp chính.
- *Mẫu khó*: số ảnh có ít nhất một biển nhỏ hơn 32×32 pixel.
- *Cặp gần trùng*: lấy 10 cặp có pHash gần nhất trong K ảnh; gần trùng nếu khoảng cách pHash ≤ 10. Cặp được chọn bằng pHash chứ không bằng embedding, vì nếu chọn bằng embedding thì cặp của đề xuất ít trùng ngay từ cách chọn cặp.
- Không báo cosine trung bình giữa các ảnh được chọn, vì đó chính là đại lượng farthest-first tối ưu, nên "thắng" chỉ số này là hiển nhiên.

**Biến thể benchmark thêm (chỉ để demo, không phải số liệu bài nộp):** `--k` đổi số ảnh chọn; `--pool curated` thu hẹp kho còn các ảnh có ít nhất một ảnh gần trùng (pHash ≤ 10) để chọn ngẫu nhiên dễ trúng ảnh lặp. Quy tắc này áp dụng cho cả hai cách và không dùng embedding.

### Dữ liệu và quyền sử dụng

- **Nguồn:** tập valid của VR-TSD v2 (Roboflow Universe), 1259 ảnh 640×640, 58 lớp biển, nhãn định dạng YOLO.
- **Ghi nguồn (theo CC BY 4.0):** *VR-TSD* (v2, 2025-07-21), do một người dùng Roboflow cung cấp, workspace `vietnam-traffic-sign-recognition-benchmark`, https://universe.roboflow.com/vietnam-traffic-sign-recognition-benchmark/vr-tsd/dataset/2 ; giấy phép CC BY 4.0, https://creativecommons.org/licenses/by/4.0/ . Có thay đổi: ảnh đã được Roboflow đổi cỡ 640×640 và xoay theo EXIF trước khi nhóm nhận; nhóm không chỉnh sửa ảnh hay nhãn, chỉ đọc và đo. Nguồn và giấy phép cũng được ghi ở các cột `source_name`, `source_url`, `license_ref` của `data_manifest.csv`.
- **Lý do chọn:** ảnh thật, kho đủ lớn (K/N ≈ 1,2%), biển nhỏ phổ biến (khoảng 49% ảnh có ít nhất một biển nhỏ hơn 32×32 pixel) và có ảnh gần trùng thật (khoảng 42% ảnh có ảnh gần trùng theo pHash ≤ 10, vì ảnh trích từ video).
- **Chia tập:** chỉ dùng tập valid làm kho ứng viên (`role=pool`). Không dùng train/test, không huấn luyện. Nhãn chỉ dùng để đo (nhóm cảnh, lớp biển, mẫu khó), không dùng để chọn mẫu.
- **Số mẫu:** 29 ảnh khác nhau trong `data_manifest.csv` (hai cách chọn có một ảnh trùng nhau).
- **Quyền:** bộ dữ liệu công khai trên Roboflow Universe theo CC BY 4.0 (`README.dataset.txt`), cho phép sử dụng và chia sẻ lại khi ghi nguồn và nêu thay đổi (đã làm ở mục Ghi nguồn); ngoài ra nhóm đã xin phép riêng chủ bộ dữ liệu. Vì vậy `rights_status=allowed` và `share_allowed=yes`. Cột `rights_checked_by` chia đều 29 ảnh cho bốn thành viên theo khối liền nhau (8, 7, 7, 7 ảnh), ngày kiểm là 2026-11-30. Repo không chứa ảnh gốc vì bộ dữ liệu lớn, chỉ ghi tên tệp và checksum. Mô hình ResNet18 dùng trọng số ImageNet của torchvision.
- **Giới hạn:** `scene_id` chỉ là xấp xỉ (lớp biển chiếm ưu thế trong nhãn); ngưỡng 32×32 gắn cờ gần một nửa số ảnh nên "mẫu khó" không hiếm; ảnh cùng đoạn đường xuất hiện nhiều lần; ResNet18 không được huấn luyện cho biển báo.

### Cài đặt và chạy lại

Python 3.11.9 · torch 2.15.0 · torchvision 0.29.2 · numpy 2.4.6 · pillow 13.0.0 · imagehash 4.3.2.

```
pip install -r requirements.txt
python run_c.py --data "<thư mục VR-TSD>"
```

Cấu hình trong `run_c.py`: `SEED=16`, `K=15`, `N_PAIRS=10`, `PHASH_THR=10`, `N_SEEDS=200`. Lần đầu phải tính embedding cho cả 1259 ảnh (vài phút trên CPU); embedding được lưu ở `evidence/_feats.npz` nên các lần sau chạy nhanh. Kết quả sinh ra: `data_manifest.csv`, `evidence/selected.csv`, `evidence/pairs.csv`, `evidence/metrics.json`, `evidence/multiseed.json`. Bước demo chạy lại: giao diện `python demo\app.py`.

### Đối chứng và kết quả

**Đối chứng:** chọn ngẫu nhiên 15 ảnh (seed 16) từ cùng kho. Để tránh phụ thuộc vào một seed, chạy thêm 200 seed ngẫu nhiên (`evidence/multiseed.json`). Đơn vị đếm là ảnh.

| Chỉ số (K = 15) | Ngẫu nhiên, seed 16 | Ngẫu nhiên, 200 seed (trung bình ± độ lệch, khoảng) | Đề xuất | Tỷ lệ seed ngẫu nhiên đạt bằng hoặc tốt hơn đề xuất |
| --- | --- | --- | --- | --- |
| Nhóm cảnh (lớp biển chính) | 10 | 10,90 ± 1,58 (7–15) | 14 | 4,0% |
| Lớp biển phủ được (mọi biển) | 12 | 14,34 ± 2,40 (8–21) | 17 | 17,0% |
| Mẫu khó (biển < 32×32) | 6/15 | 7,82 ± 1,90 (4–12) | 6/15 | 86,5% |
| Cặp gần trùng (pHash) | 0/10 | 0,17 ± 0,37 (0–1) | 0/10 | 83,5% |

Bằng chứng: `evidence/selected.csv`, `evidence/pairs.csv`, `evidence/metrics.json`, `evidence/multiseed.json`.

**Kết luận:**
- **Nhóm cảnh:** đề xuất **tốt hơn rõ** (chỉ 4% seed ngẫu nhiên đạt từ 14 nhóm).
- **Lớp biển phủ được:** đề xuất cao hơn (17 so với 14,3) nhưng **chưa rõ**, vì 17% seed ngẫu nhiên cũng đạt từ 17 lớp.
- **Mẫu khó:** đề xuất **không giữ được nhiều hơn**: 86,5% seed ngẫu nhiên có từ 6 mẫu khó trở lên và trung bình là 7,82. Farthest-first tìm ảnh khác nhau chứ không tìm ca khó.
- **Cặp gần trùng:** chỉ số **chưa phân biệt được** hai cách. Kho có nhiều ảnh gần trùng, nhưng với K = 15 trên 1259 ảnh, chọn ngẫu nhiên chỉ trúng một cặp gần trùng ở khoảng 17% số seed.
- Đây là một **đánh đổi**: đề xuất đa dạng hơn nhưng không nhắm vào ca khó. Không báo cosine trung bình vì đó là mục tiêu mà farthest-first tối ưu.

**Kiểm bằng mắt (2026-11-30):** đã xem 30 ảnh đã chọn và 20 cặp bằng ảnh ghép có vẽ khung bbox (khung đỏ cho biển nhỏ). Cả 20 cặp đều không gần trùng; cặp giống nhất là `img-0531` và `img-0488` (cùng một đoạn đường nhưng khác khung hình). Các mẫu khó đều đúng là biển nhỏ nhìn thấy được: đối chứng `img-0584`, `img-0465`, `img-0531`, `img-0488`, `img-0608`, `img-0619`; đề xuất `img-0714`, `img-0202`, `img-1100`, `img-0757`, `img-0137`, `img-0096`. Ca biên: `img-0714` có biển bị cắt ở mép trái ảnh (khung 16×21 pixel), vẫn tính là mẫu khó.

### Phân tích lỗi và bước tiếp theo

- **Ca sai, đa dạng không đồng nghĩa với có ích:** `img-0680` là hình minh họa hai biển báo vẽ sẵn trên nền trắng, không phải ảnh đường phố. Farthest-first chọn nó (hạng 3 của đề xuất) vì nó khác mọi ảnh khác trong kho, nhưng nó ít giúp huấn luyện nhận dạng biển ngoài đường.
- **Giới hạn 1, chỉ số gần trùng:** K nhỏ so với kho nên ngẫu nhiên hiếm khi trúng ảnh lặp. Cách kiểm chứng tiếp: tăng K (25 đến 100) hoặc loại ảnh gần ảnh đã chọn bằng ngưỡng.
- **Giới hạn 2, mẫu khó:** farthest-first không biết ảnh nào có biển nhỏ. Cách xử lý: thêm điểm không chắc chắn của một detector (như bài R03), hoặc thử ngưỡng mẫu khó chặt hơn (ví dụ 16×16).
- **Giới hạn 3, nhãn đo xấp xỉ:** `scene_id` lấy từ lớp biển chiếm ưu thế nên hai ảnh cùng lớp vẫn có thể là hai cảnh khác nhau.
- **Bước tiếp theo:** thêm bước loại ảnh gần ảnh đã chọn (theo ngưỡng embedding hoặc phân cụm rồi lấy đại diện) và so với farthest-first thuần.

### Demo và đóng góp

- **Thành viên và việc đã làm:**

| Mã học viên | Họ tên | Phần việc |
| --- | --- | --- |
| 2A202604070 | Nguyễn Văn Đại | Làm chung |
| 2A202604048 | Đỗ Thị Huyền | Làm chung |
| 2A202604053 | Ngô Trí Anh | Làm chung |
| 2A202604052 | Nguyễn Quốc Vương | Làm chung |

- **Bước demo:** `python demo\app.py`, mở `http://localhost:8765`, bấm **Chạy demo**; xem chỉ số, biểu đồ 200 seed, 15 ảnh mỗi cách và các cặp đã kiểm.
- **Ca sai để giải thích:** `img-0680` (hình minh họa biển trên nền trắng được chọn vì quá khác biệt).
- **Thử thách bổ sung:** đối chứng 200 seed ngẫu nhiên (`evidence/multiseed.json`) và giao diện demo.
