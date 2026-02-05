from app.core.chunking import chunk_text


def test_chunking_produces_chunks():
    txt = "EXPERIENCE\n- Did X\n- Did Y\n\nSKILLS\nPython, AWS, Kubernetes\n"
    chunks = chunk_text(txt, chunk_size=50, overlap=10)
    assert len(chunks) >= 2
    assert all(c.text for c in chunks)
