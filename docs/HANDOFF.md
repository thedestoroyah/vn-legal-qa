# Bàn giao phiên làm việc (cập nhật 03/12/2026)

> Nhật ký của Đạt, track trong git từ 10/11. Bối cảnh ít đổi (đề tài, kiến trúc, quy tắc tập kiểm thử, lệnh): `AGENTS.md`. Claude Code tự nạp cả hai qua `IT_Project/CLAUDE.md` (thư mục cha, ngoài git), dù mở phiên ở `IT_Project/` hay `vn-legal-qa/`.
>
> Nếu ngày cập nhật ở trên cũ hơn `git log`, xem `git log -p -- docs/HANDOFF.md` trước khi tin file. Nhật ký các phiên cũ (05/11–19/11) đã dùng cho báo cáo tuần 12–14 và bỏ khỏi file này; bản 05/11–11/11 còn trong git (commit `be94b61`), bản 16/11 ở commit `c2771a2`, bản 19/11 ở `fd61831`.
>
> **Quy tắc cập nhật (Đạt, 11/11):** khi Đạt yêu cầu cập nhật hoặc kiểm HANDOFF cho phiên mới: (1) rà lại **mọi mục cũ** (trạng thái, việc tiếp theo, prompt, kế hoạch) và sửa chỗ đã sai, không chỉ thêm mục mới ở cuối; (2) ghi **nhật ký của phiên** (commit, việc đã làm, số liệu, khó khăn và tình trạng, tiến độ PLAN) vào mục 6 để làm báo cáo tuần sau, trừ khi phiên đó đã được đưa vào báo cáo tuần; (3) đọc lại như một phiên mới chưa biết gì và kiểm đủ để làm tiếp.

## 1. Trạng thái

**Tóm tắt:** dự án đã hoàn thành và **gói nộp ELIT đã đóng xong (03/12)**. Việc còn lại là nhóm trưởng nộp lên ELIT trước **23:59 04/12/2026** (Đạt chưa báo đã nộp; hỏi lại nếu chưa rõ) rồi chuẩn bị bảo vệ trước hội đồng. Không còn việc kỹ thuật nào mở.

**Gói nộp** (ngoài git, ở `IT_Project/submission/`):
- `LeAnhCuong_52300098_52300106.zip` (194 MB, dưới giới hạn 2 GB; đã kiểm `testzip` và giải nén khớp thư mục nguồn). Tên theo cú pháp ELIT `GVHD_MSSV1_MSSV2.zip`.
- Nội dung zip (lấy từ thư mục `52300098_52300106/` cùng cấp): `baocao.docx` và `baocao.pdf` (80 trang, ghi ngày 04/12/2026, đã ký) ← `docs/report/LeAnhCuong_52300098_52300106.docx/.pdf`; `baocao - turnitin.pdf` (Turnitin 3%, ngưỡng 20%, bản chạy 22:15 02/12) ← `docs/report/LeAnhCuong_52300098_52300106.docx.pdf`; `kehoach.pdf` (scan kế hoạch có chữ ký GVHD) ← `docs/managements/KẾHOACH -scan.pdf`; `poster/` (`.pptx` bản cuối và `.png` 7714×10927) ← `docs/poster/`; `data/` (20 MB, cùng cấp với `source_code/` theo yêu cầu ELIT, bản sao của `source_code/data/`); `source_code/` (`git archive` tại commit `5414d59` cộng `chroma_db.zip` 73 MB, `readme.txt`, `.env.example`; đã bỏ docx/pdf báo cáo cũ ở `source_code/docs/report/`, thay poster bằng bản cuối).
- Zip **không cần dựng lại** sau các commit docs ngày 03/12 (chỉ khác ở file docs, không đổi code hay số liệu); `source_code/docs/HANDOFF.md` trong zip là bản cũ, chấp nhận được.
- Còn lại trong `submission/` (không nộp): `LeAnhCuong_52300098_52300106/` (thư mục giải nén cũ, **poster lỗi thời, đừng dùng**), `chroma_db.zip` (bản gốc dùng để chép vào gói), `backup/` (các bản docx cũ), `humanizer_test/`. Dọn được nếu muốn.
- Yêu cầu ELIT (Đạt dán 02/12, ưu tiên hơn ảnh cấu trúc thư mục): báo cáo (doc/pdf), source code, file data cùng cấp với source code, file kiểm đạo văn, poster theo mẫu (.pptx), kế hoạch hoàn chỉnh (ô "LINK" chỉ là liên kết tới mẫu kế hoạch; nộp bản scan PDF có chữ ký GVHD), nộp bằng email sinh viên TDTU, **một lần nộp cho cả nhóm do nhóm trưởng thực hiện**. Video demo và slide bảo vệ **không** yêu cầu nộp (H25 đã hủy).
- Turnitin: tối đa 3 lần nộp, nộp lại phải nhờ GVHD xóa bản cũ. Biên nhận `docs/report/biên nhận_LeAnhCuong_52300098_52300106.docx.pdf` (không nằm trong zip).

**Git:** mọi thay đổi tới 03/12 đã commit trên `main`; Đạt tự push. Từ 19/11 Hùng commit báo cáo docx (24–27/11), báo cáo tuần 15, 16 và poster (01/12), kế hoạch (02/12). Tag chỉ ở máy Đạt, chưa push: `ui-before-h22`, `h22-attempt`. Test: **393 pass** (`.venv/bin/python -m pytest -q`, chạy lại 03/12; 51 test ở `tests/test_build_report.py`). Từ 19/11 không có thay đổi nào ở `src/`, `eval/`, `data/`: số liệu thực nghiệm giữ nguyên. Repo có ref lạ `refs/remotes/origin`, vô hại; xóa được bằng `git update-ref -d refs/remotes/origin`.

**Tiến độ `docs/PLAN.md`:** 77/78 hạng mục xong (98,7%), không tính 6 hạng mục đã gạch (hủy, kể cả H25). Cách đếm: `[x]` chia cho `[x]` + `[ ]` không gạch ngang. Hạng mục còn mở duy nhất: dòng "gói nộp, nộp ELIT". PLAN và Phụ lục B đề cương đang khớp (sửa một bên thì sửa cả bên kia).

**Báo cáo cuối kỳ (quan trọng):** từ 24/11 Hùng **sửa tay thẳng trên docx** (Đạt ghi ngày, ký ở bản cuối), đổi tên thành `docs/report/LeAnhCuong_52300098_52300106.docx` (trước là `final_52300098_52300106.docx`). Docx là nguồn sự thật; 6 chương `chuong*_draft.md`, `phan_dau.md`, `tai_lieu_tham_khao.md` **đã cũ hơn docx**. **Không chạy `docs/report/build_report.py`** (script giữ lại để tham khảo, đầu file đã ghi cảnh báo). Sửa báo cáo = sửa docx rồi xuất PDF bằng `topdf.sh` (chi tiết mục 5).

**Poster:** `docs/poster/Poster_DA127_52300098_52300106.pptx/.png` là bản cuối do Đạt tự sửa và xuất (A1, 1 slide, font SVN-Gilroy nhúng, QR tới https://github.com/TheDestoroyah/vn-legal-qa, repo công khai). `build_poster.py` **không còn tái tạo đúng bản này** (chữ khác một số câu); coi pptx là nguồn. Chưa mở bằng PowerPoint với font thật (bản render OnlyOffice dùng font thay thế): kiểm nếu có máy.

**Tài liệu báo cáo miệng (Đạt dùng 02/12 khi báo cáo GVHD):** `docs/tom_tat_bao_cao.md` (lời nói, tóm tắt từng chương, hỏi đáp), `docs/defense/Slide báo cáo GVHD - ĐA127.pptx` (9 slide, lời thuyết trình trong ghi chú, ~9 phút) do `docs/defense/build_gvhd_slides.js` sinh.

**Hùng:** quay lại làm việc từ 24/11 (báo cáo, báo cáo tuần 15 và 16, poster, kế hoạch). Nếu Hùng đẩy thêm, dùng prompt "Pull việc của Hùng". Lưu ý báo cáo tuần 16 của Hùng còn ghi video demo "đang hoàn tất": không còn đúng, video đã hủy.

**Báo cáo tuần:** tuần 12 (`docs/managements/Week 02.11-08.11/`), 13 (`Week 09.11-15.11/`), 14 (`Week 16.11-22.11/`), 15 (`Week 23.11-29.11/`) và 16 (`Week 30.11-06.12/`) đã xong, **không sửa nữa**. Tuần 13, 14 Đạt sửa tay sau khi build; tuần 15, 16 do Hùng làm: `content.json` có thể không khớp hẳn file đã nộp, cần nội dung chính xác thì đọc từ docx, pptx, xlsx, đừng build lại. Bảng kế hoạch tổng: `docs/managements/KẾ HOẠCH.xlsx/.pdf` (bản cuối, đã ký, đừng sửa).

**Bảng số liệu dùng cho báo cáo** (`eval/results/`): `retrieval_rq1.md`, `retrieval_rq2.md`, `agent_rq3_ablation209.md` (5 cấu hình, 209 câu), `agent_rq3_heldout30.md`, `agent_rq4.md` (32 câu temporal), `agent_rq4_heldout20.md`, `agent_rq3_latency.md` (19 câu; `no_verify` n=18), `errors_rq3.md`, `verify_attack.md`, `v1_vs_v2.md`. Hình: `docs/report/figures/`. Tác tử, prompt, tập kiểm thử không đổi từ 03/11.

**Kết quả chính:**
- RQ1 (77 câu Zalo): hybrid+rerank Hit@5 0,844, Recall@10 0,872. RQ2: article 0,883/0,890 > clause_plain 0,857/0,872 ≈ clause_header 0,844/0,872 ≫ fixed 0,597/0,617.
- RQ3, 209 câu, so với full (* = khoảng tin cậy không chứa 0): no_router đúng phiên bản −0,250* (n=32), recall −0,034, correctness −0,042 (chưa ý nghĩa); baseline precision −0,060*, phiên bản −0,250*; no_verify recall +0,034*, precision −0,016*; no_grading không khác. → H1 được ủng hộ ở chỉ số đúng phiên bản. Verify là lớp phòng vệ: đổi recall lấy precision. Citation Precision của full 0,870.
- Tập giữ riêng 30 câu: full P 0,978 / R 0,767 / phiên bản 0,700 / correctness 0,750; no_router kém cùng chiều (−0,143 / −0,133 / −0,200 / −0,083) nhưng chưa có ý nghĩa. full trả lời ít hơn no_router (0,767 vs 0,833).
- RQ4, 32 câu: đúng phiên bản event 0,750, current 0,438, any 0,562; current kém event −0,312* (recall, phiên bản); any kém −0,188 về phiên bản, sát ngưỡng [−0,375; 0,000]. → H2: event > current được ủng hộ, event > any chưa có ý nghĩa thống kê.
- Phép thử verify: chặn 96/97 trích dẫn sai cố ý chèn (bắt 46/47 mồi cùng ngữ cảnh, 50/50 mồi khác văn bản), 0 báo động nhầm.
- H14 (Đạt chấm 20 câu, `grading_rq3_dat.csv`): khớp faithfulness 0,950, correctness 0,917, nhưng bộ chấm cho 1 ở mọi câu nên kappa = 0. Báo cáo ghi: một người chấm, cũng là người làm hệ thống.

**Lịch sử thay đổi cần nêu trong báo cáo (đã nêu):** verify v1 gỡ nhầm 47/63 mã đúng → v2 thêm tiêu đề Điều vào prompt verify (gỡ 28, 21 đúng); router từ chối nhầm câu dân sự → sửa prompt. Prompt được chỉnh sau khi thấy lỗi trên tập kiểm thử; tập giữ riêng 30 câu soạn sau khi chốt prompt (commit `caa4f2f`). M_017 do Hùng sửa câu hỏi ngày 03/11, đã chạy lại. Sửa `lookup_article` ngày 03/11 **không chạy lại thực nghiệm**: số liệu Chương 5 là của code tới `d8c459e`. Router xếp nhầm 3/204 câu ra ngoài phạm vi: không sửa prompt, đã ghi vào giới hạn.

## 2. Việc tiếp theo

**Ưu tiên phiên tới** (theo thứ tự):

1. **Nộp ELIT (nhóm trưởng, hạn 23:59 04/12/2026):** nộp `IT_Project/submission/LeAnhCuong_52300098_52300106.zip` bằng email sinh viên TDTU, đúng một lần cho cả nhóm. Nếu ELIT có ô riêng cho poster thì tải thêm `docs/poster/Poster_DA127_52300098_52300106.pptx`. Sau khi nộp, tải lại file đã nộp kiểm mở được. Nếu cần thay file: sửa trước hạn, báo cáo đã qua Turnitin 3% nên đừng đổi nội dung báo cáo (nếu đổi thì phải nộp lại Turnitin, tối đa 3 lần và cần GVHD xóa bản cũ).
2. **Chuẩn bị bảo vệ (khi có lịch hội đồng):** 2 GV phản biện độc lập; thuyết trình 15 phút, trao đổi 30 phút; mang quyển báo cáo in. Slide: `docs/defense/Slide bảo vệ - ĐA127.pptx` (17 slide, ~12 phút, có lời thuyết trình); tập nói bấm giờ một lượt. Có thể dùng `docs/tom_tat_bao_cao.md` mục hỏi đáp để ôn câu hỏi phản biện. Poster in theo `.pptx`/`.png`.
3. **Nếu GVHD hoặc hội đồng yêu cầu sửa:** sửa trực tiếp docx (không build lại từ `.md`), xuất PDF bằng `topdf.sh`, cập nhật thư mục `submission/52300098_52300106/` rồi dựng lại zip (prompt "Đóng gói lại zip ELIT" ở mục 4). Nếu sửa số liệu hoặc prompt thì xem quy tắc trong `AGENTS.md` (tập kiểm thử, prompt).
4. Còn treo, nhỏ, tùy chọn: mở poster bằng PowerPoint kiểm font; dọn thư mục `submission/` (mục 1); tắt số liệu ẩn danh của Impeccable (`IT_Project/.claude/skills/impeccable/scripts/impeccable telemetry off`); push tag `ui-before-h22`, `h22-attempt` nếu muốn giữ.

## 3. Rủi ro và lỗi nhỏ còn hoãn

- **Chưa mở báo cáo bằng Word, poster bằng PowerPoint:** trang trắng trước Chương 1, khoảng trống giữa trang, font SVN-Gilroy chỉ kiểm bằng bản render OnlyOffice (máy có Times New Roman và Consolas thật từ 19/11).
- **Docx và `.md` lệch nhau** (mục 1): không sửa báo cáo từ `.md`, không chạy `build_report.py`. Nếu cần số liệu hay câu chữ, đọc docx hoặc PDF.
- **Poster và `build_poster.py` lệch nhau** (mục 1): pptx là nguồn.
- **Quota:** Gemini 500 lượt/ngày/key, hay báo 503 "high demand" (lỗi phía Google). Groq khoảng 100 lượt chấm/ngày/key. Quota Gemini hồi khoảng 14:20 giờ VN. Chỉ cần khi chạy demo trực tiếp hoặc lại thực nghiệm.
- **Bộ chấm dễ dãi**: faithfulness ≈ 1 ở mọi cấu hình, kappa = 0 → chỉ số phụ, dựa chính vào citation P/R và đúng phiên bản.
- **Cỡ mẫu**: router chỉ có ý nghĩa ở đúng phiên bản; cần khoảng 390–1050 câu để recall/correctness có ý nghĩa → báo cáo là xu hướng.
- **Lỗi nhỏ, đã xếp loại 03/11:**
  - *Ghi vào báo cáo, không sửa* (sửa thì số liệu đổi): reranker `max_length=512` cắt 56/1.693 Điều; `version_correct` tính cả văn bản khác lĩnh vực; prompt chấm thiếu ví dụ 0 điểm.
  - *Bỏ qua:* `_safe_date` nhận "any" từ LLM; `agree` crash với ô "x"; `judge_results` hết quota chưa có test; `_SPLIT_RE` tách câu sai sau "Đ."; `drop_citations` mất chữ thường chung ngoặc; `ID_RE` không nhận mã `fixed`; `lost_sentences` lệch chỉ số; `agent_smoke.md` bị ghi đè; BLDS Điều 688–689 gán sai Chương (Chương không dùng khi embedding); `get_article` trả None trên biến thể `fixed`; 4 lỗi review Sprint 5 (`parse_categories` nhãn trùng, `sheet --tag`, `answer_sha` không gồm đáp án mẫu, `plots._mean` nhóm rỗng).
- **Docker:** chạy được trên máy Đạt (16/11). Chưa kiểm: tải mô hình trên máy sạch, chạy trên Windows. Lần chạy đầu tải khoảng 7 GB mô hình (`readme.txt` đã ghi).
- **Chỉ mục nạp sẵn:** `IT_Project/submission/chroma_db.zip` (73 MB, 4 chỉ mục, ngoài repo, đã kiểm giải nén và truy xuất thật). Nếu nạp lại chỉ mục thì tạo lại: `python -c "import shutil; shutil.make_archive('../submission/chroma_db', 'zip', root_dir='.', base_dir='chroma_db')"` khi không có container nào đang chạy.
- **Tài liệu tham khảo:** phần A 5 luật của kho; phần B 15 tài liệu, APA 7. BM25 giữ 3(4) 333–389 (Crossref ghi 4(1-2) 1–174 là sai). Câu về Cormack và cộng sự (2009) cố định k = 60 sau thử nghiệm sơ bộ (Chương 3) viết theo trí nhớ, chưa mở lại bài gốc.

## 4. Gợi ý prompt cho phiên mới

**Tiếp tục chung**
```
Tóm tắt trạng thái hiện tại và 3 việc nên làm tiếp. Chưa làm gì, chưa commit.
```

**Sửa nội dung báo cáo (sau khi nộp, nếu GVHD yêu cầu)**
```
Sửa báo cáo theo góp ý sau: ... Sửa trực tiếp docs/report/LeAnhCuong_52300098_52300106.docx (KHÔNG chạy build_report.py), giữ quy ước viết trong AGENTS.md; xuất PDF bằng docs/managements/tools/topdf.sh, kiểm bằng ảnh render; lưu bản docx trước khi sửa vào IT_Project/submission/backup/. Chưa commit, chưa dựng lại zip.
```

**Đóng gói lại zip ELIT**
```
Dựng lại gói nộp ELIT: cập nhật IT_Project/submission/52300098_52300106/ (baocao.docx/.pdf từ docs/report/LeAnhCuong_52300098_52300106.docx/.pdf, baocao - turnitin.pdf, kehoach.pdf, poster/ từ docs/poster, data/, source_code/ = git archive HEAD + chroma_db.zip + readme.txt, bỏ docx/pdf báo cáo cũ trong source_code/docs/report, chép poster cuối vào source_code/docs/poster), rồi nén thành submission/LeAnhCuong_52300098_52300106.zip bằng python3 -I (shutil.make_archive, root_dir là thư mục 52300098_52300106; máy không có lệnh zip). Kiểm testzip, giải nén so với thư mục nguồn, kích thước dưới 2 GB. Chưa commit.
```

**Sửa slide bảo vệ**
```
Sửa slide bảo vệ theo góp ý sau: ... Sửa trong docs/defense/build_slides.js (lệnh build ở HANDOFF mục 7), build lại, kiểm bằng ảnh render, báo tổng thời lượng lời nói.
```

**Pull việc của Hùng**
```
Repo có cập nhật, pull về (theo CLAUDE.md), kiểm tra Hùng sửa gì, chạy test, báo xung đột với AGENTS.md (nhất là tập kiểm thử, prompt, báo cáo docx) rồi làm tiếp.
```

**Commit việc mới**
```
Commit giúp tôi các thay đổi chưa commit thành vài commit hợp lý (quét key trong diff trước). Tôi sẽ tự push.
```

## 5. Báo cáo cuối kỳ và yêu cầu nộp

**Bản cuối:** `docs/report/LeAnhCuong_52300098_52300106.docx` (docx), `.pdf` (PDF 80 trang xuất từ docx, ghi ngày 04/12/2026, "(Đã ký)"), `.docx.pdf` (bản đã đưa vào Turnitin, 82 trang). Docx do Hùng sửa tay từ 24/11 sau bản sinh tự động `cb0bed8` (19/11); kích thước docx giảm sau khi Đạt ký (chưa so nội dung từng đoạn với bản trước ký). Xuất PDF kiểm bằng ảnh: `bash docs/managements/tools/topdf.sh "$PWD/docs/report/LeAnhCuong_52300098_52300106.docx" <scratchpad>/r.pdf` rồi `pdftoppm` (trong zsh, `rm` với glob không khớp sẽ lỗi và dừng chuỗi `&&`; dùng thư mục mới trống thay vì xóa).

**Nguồn cũ (chỉ để tham khảo):** 6 chương `chuong1_draft.md` … `chuong6_draft.md`, `phan_dau.md`, `tai_lieu_tham_khao.md` và `build_report.py` (mẫu khoa, `FRONT_TEXT`, danh mục hình/bảng tĩnh với trường PAGEREF, `_fit_columns` chia cột bảng) sinh ra bản docx 19/11. Sau 24/11 chúng không còn đồng bộ với docx. 51 test của `tests/test_build_report.py` vẫn pass vì chỉ kiểm script.

**Khung:** mẫu khoa `docs/report/HƯỚNG DẪN BÁO CÁO/3. Template báo cáo/DỰ ÁN CNTT/TemplateCacMonDuAnVaThucTap_KhoaCNTT.dotx` (không sửa). Bìa: tên SV theo MSSV (Đạt trước), chuyên ngành "KHOA HỌC MÁY TÍNH", GVHD "PGS.TS. Lê Anh Cường", năm 2026; lề 3,5 / 2 / 3 / 3,5 cm; cam đoan xưng "chúng tôi". Chú thích hình/bảng là chữ ghi sẵn (OnlyOffice tính sai STYLEREF và SEQ), danh mục hình/bảng là danh mục tĩnh có trường PAGEREF (OnlyOffice không dựng được `TOC \t`); mục lục là trường TOC (F9).

**Quy ước viết:** xem "Quy ước viết báo cáo" trong `AGENTS.md` (không in đậm thân bài và ô bảng, không `---`, không mũi tên, bảng cỡ 13). Sửa văn xuôi thì dùng skill viết tiếng Việt tự nhiên (`viet-nhu-nguoi` hoặc `humanizer`).

**Đối chiếu quy định (16/11)** với hướng dẫn trình bày kèm QĐ 2284 (`Huong dan trinh bay khoa luan TN, do an TN.docx`; bản PDF QĐ là ảnh scan), slide "Hướng dẫn trình bày văn bản" và file Excel của môn:
- *Đúng:* lề 3,5/2/3/3,5 cm; Times New Roman 13; giãn 1,5 dòng; thụt đầu dòng 1 tab, căn đều; số trang giữa phía trên; tiểu mục tối đa 3 cấp, nhóm nào cũng ≥ 2 tiểu mục; số hình/bảng gắn số chương, chú thích bảng trên, hình dưới, mọi Hình/Bảng được nhắc theo số; danh mục viết tắt xếp ABC; tài liệu chia A. Văn bản quy phạm pháp luật (5 luật) và B. Tài liệu tham khảo (APA); lời cảm ơn ghi "PGS.TS."; có nội dung sheet yêu cầu: quản lý dự án (cuối 1.4), ý nghĩa khoa học và thực tiễn (1.6), khả năng ứng dụng thực tế (5.7).

**Yêu cầu của môn** (sheet "Thông tin môn học_DỰ ÁN" và "Rubric" trong `docs/report/HƯỚNG DẪN BÁO CÁO/Copy of QL. DỰ ÁN CNTT_ĐATN _KLTN.xlsx`): môn Dự án CNTT (504091), 3 tín chỉ; điểm = 40% GK + 60% CK, CK = (HD + PB1 + PB2)/3; nộp ELIT trước 1 tuần so với ngày công bố hội đồng phản biện (hạn chót của nhóm 23:59 04/12), nộp trễ thì không được sửa hình thức, đạo văn; khoa kiểm đạo văn và thể thức; 2 GV phản biện độc lập, báo cáo trực tiếp, mang quyển báo cáo; thuyết trình 15 phút, trao đổi 30 phút. *Lưu ý nội dung:* xác định vấn đề, giải pháp có phương pháp luận, thực hiện, đánh giá (có sẵn sàng ứng dụng thực tế), công cụ quản lý dự án. *Rubric:* trừ điểm (sai tên GV/SV/khoa −1; lỗi diễn đạt, định dạng −1…+1; bố cục −1…+1; template sai −1; thiếu trích dẫn −1…+1; đạo văn > 20% từ −2) và 10 điểm chính: hiểu đề tài 5 (lý do, ý nghĩa 1; lý thuyết, khảo sát 2; code, xử lý dữ liệu 2), kết quả 5 (hàm lượng khoa học 2; chứng minh độ tin cậy 2; tính mới 1).

**Slide bảo vệ (H24, xong 16/11):** `docs/defense/build_slides.js` → `docs/defense/Slide bảo vệ - ĐA127.pptx`, 17 slide, cùng thiết kế slide báo cáo tuần, mỗi slide có lời thuyết trình (script in tổng số từ, khoảng 12 phút ở 130 từ/phút). Mọi số lấy từ Chương 5, 6; slide RQ4 dùng câu trả lời thật của M_016 (`eval/results/agent_rq4.jsonl`). Slide 10 từng dùng video làm phương án dự phòng khi demo lỗi: video đã hủy, nếu demo trực tiếp lỗi thì nói bằng ảnh chụp trong slide.

## 6. Nhật ký các phiên từ 03/12 (cho báo cáo tuần sau, nếu còn)

Chưa có nhật ký: các việc 02–03/12 (đóng gói nộp, poster, kế hoạch ký, Turnitin) đã nằm trong báo cáo tuần 16 do Hùng làm, phiên sau bắt đầu ghi từ đây. Mỗi phiên ghi: commit, việc đã làm, số liệu, khó khăn + tình trạng (Đã xử lý / Giảm thiểu / Chấp nhận, ghi vào giới hạn / Đang theo dõi), tiến độ PLAN (hiện 77/78, 98,7%).

**Khó khăn còn mở:**
- Không có Word, PowerPoint; OnlyOffice là công cụ duy nhất để xem: **Giảm thiểu** (bản render đã kiểm; trang trắng, khoảng trống giữa trang, font poster chỉ kiểm thật được trên Word, PowerPoint).
- Docker chưa kiểm trên máy sạch, Windows: **Đang theo dõi** (chạy tốt trên máy Đạt).
- Docx báo cáo, poster đã sửa tay nên lệch với `.md` và `build_poster.py`: **Chấp nhận** (docx, pptx là nguồn).
- Giới hạn thực nghiệm (prompt chỉnh trên tập kiểm thử, bộ chấm, cỡ mẫu): **Chấp nhận, đã ghi vào giới hạn** (poster và báo cáo đều nêu).
- Hủy làm lại giao diện (tuần 13) và hủy video demo (03/12): **Chấp nhận**.
- Đã xử lý: `topdf.sh` hỏng do bộ đệm font OnlyOffice (19/11) chạy lại bình thường từ 02/12; Turnitin 3%; kế hoạch có chữ ký GVHD.

## 7. Công cụ và ghi chú

- **Báo cáo tuần:** `docs/managements/tools/README.md`. Mỗi tuần một thư mục `Week <dd.mm-dd.mm>/` có `content.json`, `build_pptx.js`, `build_xlsx.py` riêng (tuần 15, 16 của Hùng chỉ có file đã nộp và `content.json`); `build_docx.py` dùng chung. Mẫu docx KLTN ở repo `vn-legal-verify` (`~/0. Ton_Duc_Thang_University/HK7/Graduation_Thesis/vn-legal-verify/docs/managements/Mid_Term/`). Môi trường tạm: venv có `python-docx`, `openpyxl`, `python-pptx`; `bun install pptxgenjs@3.12.0` (hoặc npm) trong một thư mục tạm rồi `NODE_PATH=<dir>/node_modules`. Máy không có `zip`, `openpyxl`, `npm` sẵn.
- **Slide bảo vệ:** `NODE_PATH=<dir>/node_modules node docs/defense/build_slides.js "docs/defense/Slide bảo vệ - ĐA127.pptx"` (chạy từ gốc repo; ảnh lấy từ `assets/`, `docs/report/figures/`, logo `docs/managements/tools/logo.png`); xem trước: `topdf.sh` file pptx rồi `pdftoppm`. Slide GVHD: cùng cách với `docs/defense/build_gvhd_slides.js` (dùng lại hàm và thiết kế của `build_slides.js`; mảng `SCRIPT` là lời thuyết trình).
- **Poster:** `docs/poster/Poster_DA127_52300098_52300106.pptx` (nguồn), mẫu khoa ở `docs/report/HƯỚNG DẪN BÁO CÁO/3. Template báo cáo/DỰ ÁN CNTT/Mẫu_poster dự án CNTT.pptx`; kiểm mã QR bằng `zbarimg`.
- **Sơ đồ draw.io:** `assets/diagrams/*.drawio` (architecture, agent_graph, usecase, sequence, activity, 4 hình Chương 3). Xuất PNG từ terminal VSCode phải bỏ biến `ELECTRON_RUN_AS_NODE`: `env -u ELECTRON_RUN_AS_NODE drawio -x -f png -s 2 -b 10 -o X.png X.drawio`. Ảnh cũ do AI vẽ (`architecture_old.png`, `agent_graph_old.png`) sai so với code, không dùng.
- **Hình Chương 3:** `python3 IT_Project/tools/ch3_figures.py <thư mục ra>` (ngoài git) sinh 4 file `.drawio`, xuất PNG bằng lệnh drawio ở trên, chép vào `assets/diagrams/`. `activity.drawio` sửa trực tiếp trong draw.io.
- `IT_Project/tools/ui_shot.js` (ngoài git) chụp giao diện hoặc trang HTML bằng Electron: `env -u ELECTRON_RUN_AS_NODE electron44 ../tools/ui_shot.js <url> OUT.png 1440 900 "ask:<câu hỏi>" "click:<chữ đầu của phần tử>" "wait:<ms>"`.
- Chạy giao diện không tốn quota (phát lại kết quả đã chạy): `LLM_API_KEY= UI_LOCAL_FALLBACK=1 API_URL=http://127.0.0.1:8999 .venv/bin/python -m src.ui.web.main`; tắt: `pkill -f '[s]rc\.ui\.web\.main'`.
- Thư mục hướng dẫn và mẫu của khoa ở `docs/report/HƯỚNG DẪN BÁO CÁO/`. `graphify-out/` (đồ thị tri thức của repo, sinh 18/11) nằm ở `IT_Project/graphify-out/`, ngoài git.
- Skill trong project (`IT_Project/.claude/skills/`): chỉ còn Impeccable (có hook trong `IT_Project/.claude/settings.local.json`, chạy sau mỗi lần sửa file khi mở phiên ở `IT_Project/`). Không dùng `live-server`/`live-inject` của nó (sửa file của dự án).
