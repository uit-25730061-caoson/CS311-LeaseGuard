from pathlib import Path
from src.rag.indexer import build_legal_chunks, load_legal_chunks
from src.rag.retriever import HybridRetriever


def test_build_and_load_legal_chunks(tmp_path: Path):
    out_file = tmp_path / "legal_chunks.jsonl"
    chunks = build_legal_chunks(output_path=out_file)
    assert len(chunks) >= 40

    loaded = load_legal_chunks(chunks_path=out_file)
    assert len(loaded) == len(chunks)
    law_names = {c["law_name"] for c in loaded}
    assert {"Luật Nhà ở 2023", "BLDS 2015", "BLLĐ 2019"}.issubset(law_names)


def test_hybrid_retriever_finds_relevant_statutes(tmp_path: Path):
    out_file = tmp_path / "legal_chunks.jsonl"
    build_legal_chunks(output_path=out_file)
    retriever = HybridRetriever(chunks=load_legal_chunks(chunks_path=out_file))

    # 1. Keeping original ID card in labor contract -> Điều 17 BLLĐ 2019
    res_id = retriever.search("Công ty yêu cầu giữ bản chính giấy tờ tùy thân CCCD", top_k=3)
    assert any("Điều 17" in r.citation for r in res_id)

    # 2. Probation salary -> Điều 26 BLLĐ 2019
    res_prob = retriever.search("Tiền lương thử việc ít nhất 85% mức lương chính thức", top_k=3)
    assert any("Điều 26" in r.citation for r in res_prob)

    # 3. Security deposit -> Điều 328 BLDS 2015
    res_dep = retriever.search("Trả lại tiền đặt cọc khi chấm dứt hợp đồng thuê trọ", top_k=3)
    assert any("Điều 328" in r.citation for r in res_dep)

    # 4. Unilateral termination notice -> Điều 172 Luật Nhà ở 2023
    res_term = retriever.search("Đơn phương chấm dứt hợp đồng thuê nhà ở báo trước 30 ngày", top_k=3)
    assert any("Điều 172" in r.citation for r in res_term)

    # 5. Out-of-scope query should score noticeably lower than in-scope query
    res_oos = retriever.search("Thuế thu nhập doanh nghiệp và thủ tục hải quan xuất khẩu", top_k=1)
    assert res_oos[0].score < res_dep[0].score
