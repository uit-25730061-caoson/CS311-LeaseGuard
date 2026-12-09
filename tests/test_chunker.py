from src.rag.chunker import chunk_legal_document

SAMPLE_LAW = """
Điều 328. Đặt cọc
1. Đặt cọc là việc một bên giao cho bên kia một khoản tiền trong một thời hạn để bảo đảm giao kết hoặc thực hiện hợp đồng.
2. Trường hợp hợp đồng được giao kết, thực hiện thì tài sản đặt cọc được trả lại cho bên đặt cọc hoặc được trừ để thực hiện nghĩa vụ trả tiền.

Điều 472. Hợp đồng thuê tài sản
Hợp đồng thuê tài sản là sự thỏa thuận giữa các bên, theo đó bên cho thuê giao tài sản cho bên thuê để sử dụng trong một thời hạn, bên thuê phải trả tiền thuê.
"""


def test_chunk_legal_document_preserves_articles_and_clauses():
    chunks = chunk_legal_document(SAMPLE_LAW, law_name="BLDS 2015", law_code="BLDS2015")

    assert len(chunks) == 3
    assert chunks[0].chunk_id == "BLDS2015_D328_K1"
    assert chunks[0].citation == "Khoản 1 Điều 328 BLDS 2015"
    assert chunks[1].chunk_id == "BLDS2015_D328_K2"
    assert chunks[2].chunk_id == "BLDS2015_D472"
    assert chunks[2].citation == "Điều 472 BLDS 2015"
