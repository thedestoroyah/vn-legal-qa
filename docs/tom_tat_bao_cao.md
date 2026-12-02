# Tóm tắt báo cáo ĐA127 để báo cáo với GVHD

Mọi số lấy từ Chương 5 và 6 của báo cáo. Có hai phần: bản nói ngắn (khoảng 3 phút) để mở lời, và bản chi tiết để trả lời khi GVHD hỏi thêm.

## A. Bản nói ngắn

**1. Đề tài làm gì.** Hệ thống hỏi đáp pháp luật tiếng Việt theo hướng Agentic-RAG, trên 5 văn bản: Bộ luật Dân sự 2015, Bộ luật Lao động 2012 và 2019, Luật Doanh nghiệp 2020, Luật Thương mại 2005. Hai điểm chính:
- **Truy xuất theo hiệu lực tại thời điểm sự việc.** Ví dụ hỏi "Năm 2019 tôi nghỉ việc chỉ báo trước 30 ngày có được không?" thì phải trả lời theo Bộ luật Lao động 2012 (đã hết hiệu lực), không phải bản 2019.
- **Kiểm chứng trích dẫn hai lớp** trước khi trả lời, để giảm trích sai căn cứ.

**2. Đã làm được gì.**
- Kho văn bản được tách thành Chương/Mục/Điều/Khoản kèm khoảng hiệu lực.
- Bộ truy xuất lai: BM25 và BGE-M3 gộp bằng RRF, xếp hạng lại bằng cross-encoder, lọc theo ngày sự việc.
- Tác tử LangGraph gồm các bước route, retrieve, grade, generate, verify.
- API FastAPI, giao diện web NiceGUI (trích dẫn bấm được, hiện các bước của tác tử), đóng gói Docker.
- Bộ kiểm thử 209 câu (Zalo 77, tổng hợp 65, tự soạn 67), trong đó có tập giữ riêng 30 câu soạn sau khi đã cố định prompt.

**3. Kết quả chính.** Cả ba chỉ tiêu của đề cương đều đạt.

| Chỉ tiêu | Mục tiêu | Kết quả |
|---|---|---|
| Hit@5, Hybrid + rerank, 77 câu Zalo | ≥ 0,80 | 0,844 |
| Recall@10, Hybrid + rerank, 77 câu Zalo | ≥ 0,75 | 0,872 |
| Citation Precision, cấu hình đầy đủ, 209 câu | ≥ 0,85 | 0,870 |

- So với RAG một lượt, tỷ lệ trích đúng phiên bản luật cao hơn **0,250** và Citation Precision cao hơn 0,060. Cả hai đều có ý nghĩa thống kê (bootstrap 95%).
- Lọc theo ngày sự việc cao hơn chỉ dùng văn bản còn hiệu lực **0,312** về đúng phiên bản, trên 32 câu có mốc thời gian.
- Phép thử tiêm 97 trích dẫn sai: bắt được 96, không gỡ nhầm mã đúng nào.

**4. Hạn chế, nên tự nói trước.**
- Prompt được chỉnh trên tập kiểm thử. Tập giữ riêng 30 câu giảm được nhưng không loại bỏ hẳn hạn chế này.
- Bộ chấm tự động dễ dãi và chỉ có một người chấm tay, nên Faithfulness và Correctness chỉ là chỉ số phụ.
- Cỡ mẫu nhỏ, nhiều chênh lệch mới là xu hướng.
- Kho chỉ có 5 văn bản gốc, chưa hợp nhất sửa đổi, chưa có Nghị định hay Thông tư.

**5. Tình trạng nộp bài** (cập nhật 02/12/2026).
- Báo cáo 6 chương đã xong. Turnitin **3%**, dưới ngưỡng 20%.
- Poster A1 đã xong. Bảng kế hoạch xin thầy ký chiều nay.
- Mã nguồn đã đóng gói: 393 test pass, kèm chỉ mục `chroma_db.zip` và `readme.txt`.
- Slide bảo vệ 17 slide, lời thuyết trình khoảng 12 phút.
- Còn lại: video demo, ghi ngày và ký báo cáo, nộp ELIT một lần trước 23:59 ngày 04/12/2026.

## B. Chi tiết theo chương

### Chương 1. Mở đầu
- **Vấn đề.** Người dân khó tra cứu luật. LLM hay bịa hoặc trích sai (Gao và cộng sự, 2023). Pháp luật có hiệu lực theo thời gian. Các hệ thống hỏi đáp pháp luật tiếng Việt gần nhất đều không chọn phiên bản văn bản theo thời điểm sự việc, và Zalo AI 2021, ALQAC 2025 cũng không ghi thời điểm này.
- **Bốn câu hỏi nghiên cứu.**
  - RQ1: cách truy xuất.
  - RQ2: cách phân đoạn.
  - RQ3: đóng góp của từng thành phần tác tử.
  - RQ4: chính sách lọc theo hiệu lực.
- **Phương pháp.** Agile/Scrum rút gọn, 6 sprint từ 09/10 đến 27/11. Đạt phụ trách lõi kỹ thuật, Hùng phụ trách dữ liệu, giao diện và báo cáo.
- **Đóng góp.**
  1. Kho văn bản có khoảng hiệu lực.
  2. Truy xuất theo ngày sự việc.
  3. Kiểm chứng trích dẫn hai lớp.
  4. Nghiên cứu lược bỏ 5 cấu hình.
  5. Bộ kiểm thử ba nguồn và ứng dụng web.

### Chương 2. Tổng quan tài liệu
- Truy xuất văn bản luật: Reuter và cộng sự (2025) nêu hiện tượng truy xuất nhầm văn bản (DRM).
- Hệ thống trong nước: Nguyen Ba và cộng sự (2024), Pham và cộng sự (2025). Công trình của Pham là Agentic-RAG pháp luật gần nhất, nhưng chưa xét hiệu lực theo thời gian và chưa tách riêng từng tác tử.
- RAG tự đánh giá: Corrective RAG, Self-RAG. Trích dẫn: Gao và cộng sự (2023).
- Vấn đề tồn tại: chưa ai xét hiệu lực theo thời điểm sự việc, chưa ai kiểm chứng trích dẫn có hỗ trợ nội dung hay không, chưa ai tách riêng đóng góp của từng thành phần.

### Chương 3. Cơ sở lý thuyết
BM25 (3.1), truy xuất dày đặc với BGE-M3 (3.2), RRF (3.3), cross-encoder bge-reranker-v2-m3 (3.4), RAG (3.5), Agentic-RAG (3.6), đồ thị trạng thái LangGraph (3.7), đặc thù văn bản quy phạm pháp luật Việt Nam (3.8). Các chỉ số đánh giá và kiểm định bootstrap nằm ở mục 5.1, không phải Chương 3.

### Chương 4. Thiết kế và cài đặt
- **Bốn tầng:** dữ liệu, truy xuất, tác tử, giao tiếp.
- **Dữ liệu:** 5 văn bản, mã chunk dạng `BLLD2019_Dieu20_Khoan1`, bốn biến thể phân đoạn. Mặc định là Khoản kèm tiêu đề.
- **LLM của tác tử:** Gemini `gemini-3.1-flash-lite`, gói miễn phí. Có cache trên đĩa. Embedding và reranker chạy cục bộ, không cần GPU.
- **Tác tử:** route, rồi lookup_article hoặc retrieve và grade (lặp tối đa 2 lần), rồi generate và verify.
- **Verify hai lớp:** lớp (a) dùng regex gỡ mã nằm ngoài ngữ cảnh, lớp (b) dùng một lượt LLM kiểm từng cặp câu–đoạn.
- **Năm cấu hình:** baseline, full, no_router, no_grading, no_verify.

### Chương 5. Thực nghiệm

**RQ1, 77 câu Zalo.**
- Dense Hit@5 0,844, BM25 0,766.
- RRF không tăng Hit@5 so với Dense (0,805).
- Phần lợi nằm ở rerank: MRR@10 tăng từ 0,748 lên 0,807, đổi lại mất khoảng 6,8 giây mỗi câu trên CPU.

**RQ2, cách phân đoạn.**
- Phân đoạn theo cấu trúc luật hơn cắt cố định 200 từ (Hit@5 cao hơn 0,25–0,29).
- Cấp Điều là 0,883. Cấp Khoản kèm tiêu đề trên 157 câu có căn cứ chuẩn là 0,924. Cắt cố định chỉ đạt 0,597.
- Giữ Khoản kèm tiêu đề làm mặc định vì trích dẫn tới Khoản cụ thể hơn.

**RQ3, 209 câu, so với cấu hình full.**

| Cấu hình | Kết quả |
|---|---|
| baseline | Precision thấp hơn 0,060 và đúng phiên bản thấp hơn 0,250 (có ý nghĩa); chậm 6,9 s so với 15,9 s |
| no_router | đúng phiên bản thấp hơn 0,250 (có ý nghĩa); recall và correctness cùng chiều nhưng chưa có ý nghĩa |
| no_verify | recall tăng 0,034, precision giảm 0,016 (cả hai có ý nghĩa) |
| no_grading | không khác |

- Giả thuyết H1 được ủng hộ ở chỉ số đúng phiên bản.
- Router có tác dụng rõ nhất. Verify là lớp phòng vệ, đổi recall lấy precision. Bước grade chưa cho thấy lợi ích đo được.
- Tập giữ riêng 30 câu: full có Precision 0,978 nhưng chỉ trả lời 23/30 câu, ít hơn no_router (25/30), vì thiếu căn cứ đúng phiên bản thì từ chối thay vì trả lời sai.
- Chi phí: khoảng 4 lượt LLM mỗi câu thay vì 1. Trung vị độ trễ của full là 15,9 s.

**RQ4, 32 câu có mốc thời gian.**
- event hơn current: +0,312, có ý nghĩa. Trên 20 câu giữ riêng: +0,250.
- event hơn any: +0,188 nhưng khoảng tin cậy chạm 0, chưa kết luận.
- Giả thuyết H2 mới được ủng hộ một nửa.
- Ví dụ minh họa: câu M_016, event trích Bộ luật Lao động 2012 Điều 22, current trích Bộ luật Lao động 2019 Điều 20.

**Kiểm định bộ chấm.** Đạt chấm tay 20 câu. Mức khớp Faithfulness 0,950, Correctness 0,917, nhưng bộ chấm cho điểm tối đa ở mọi câu nên kappa bằng 0. Vì vậy dựa chính vào Citation Precision/Recall và đúng phiên bản.

**Phân tích lỗi.**
- Router xếp nhầm 3/204 câu ra ngoài phạm vi.
- Verify (b) để lọt trích dẫn liên quan một phần (5/20 câu trong mẫu phân tích).

**Khả năng ứng dụng thực tế.**
- Hệ thống trả lời 0,871 số câu.
- Khoảng 13% mã trích dẫn không thuộc căn cứ chuẩn.
- Một khóa API miễn phí phục vụ khoảng 125 câu mỗi ngày.
- Hợp làm công cụ tra cứu tham khảo (người dùng bấm vào trích dẫn để đọc nguyên văn), chưa đủ để thay tư vấn pháp lý.

### Chương 6. Kết luận
- Đạt cả ba chỉ tiêu định lượng. Trả lời đủ bốn câu hỏi nghiên cứu.
- Đóng góp rõ nhất: cơ chế truy xuất theo hiệu lực tại thời điểm sự việc. Trích đúng phiên bản 0,750, so với 0,500 của RAG một lượt và 0,438 của chính sách chỉ dùng văn bản còn hiệu lực.
- **Bảy hạn chế:**
  1. Prompt chỉnh trên tập kiểm thử.
  2. Bộ chấm yếu.
  3. Cỡ mẫu nhỏ.
  4. Tác tử còn lỗi (router, verify).
  5. Citation Precision là cận dưới.
  6. Kho văn bản hẹp.
  7. Tài nguyên có hạn (mô hình nhỏ, API miễn phí, reranker đọc 512 token).
- **Bảy hướng phát triển**, mỗi hướng nhắm vào một hạn chế:
  1. Tách tập phát triển và tập kiểm thử.
  2. Nhiều người chấm, có người học luật.
  3. Mở rộng tập câu có mốc thời gian lên vài trăm câu.
  4. Cải thiện router và đổi mô hình verify.
  5. Chỉ số trích dẫn nhiều mức.
  6. Mở rộng kho văn bản (hợp nhất sửa đổi, thêm Nghị định, Thông tư).
  7. Thử mô hình lớn hơn.

## C. Câu GVHD có thể hỏi và cách trả lời ngắn

- **Vì sao hybrid không hơn dense?** Câu hỏi Zalo đời thường, ít từ khóa pháp lý nên BM25 yếu. Lợi ích của hybrid nằm ở rerank (MRR 0,748 lên 0,807).
- **Vì sao bước grade không có tác dụng?** Trên tập này truy xuất lần đầu đã đủ tốt, nên không ghi nhận lợi ích đo được, trong khi tốn thêm khoảng 1 lượt LLM. Báo cáo ghi trung thực là chưa thấy lợi ích.
- **Số liệu có đáng tin không?** Dùng bootstrap ghép cặp 95%, có tập giữ riêng soạn sau khi chốt prompt. Chỗ nào chưa có ý nghĩa thì ghi là xu hướng.
- **Vì sao event không hơn any?** Mô hình nhiều lúc tự chọn đúng phiên bản theo ngày nêu trong câu hỏi. Cỡ mẫu 32 câu chưa đủ để khẳng định. Đề xuất mở rộng tập câu có mốc thời gian.
- **Hệ thống dùng được thật không?** Dùng như công cụ tra cứu tham khảo thì được. Chưa thay được tư vấn pháp lý, vì còn khoảng 13% trích dẫn ngoài căn cứ chuẩn.
