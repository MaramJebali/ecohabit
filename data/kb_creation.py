import os
import json
from docling.document_converter import DocumentConverter, InputFormat, PdfFormatOption
from docling.datamodel.pipeline_options import PdfPipelineOptions
import fitz  # PyMuPDF fallback

# ---------- Configuration ----------
pdf_files = [
    "data/2007.07610v5.pdf",
    "data/2011.02839v1.pdf"
]
output_dir = "kb_vector_ready"
os.makedirs(output_dir, exist_ok=True)
output_json_path = os.path.join(output_dir, "combined_kb.json")  # single JSON for all PDFs

MAX_CHUNK_LENGTH = 500  # characters


def extract_text_fallback(pdf_path):
    """
    Fallback extraction using PyMuPDF for PDFs Docling cannot parse
    """
    doc = fitz.open(pdf_path)
    chunks = []
    for page_num, page in enumerate(doc, start=1):
        text = page.get_text("text").strip()
        if text:
            # Split into chunks
            start = 0
            while start < len(text):
                chunk_text = text[start:start+MAX_CHUNK_LENGTH].strip()
                chunk_id = f"{os.path.basename(pdf_path).replace('.pdf','')}_p{page_num}_s{len(chunks)}"
                chunks.append({
                    "id": chunk_id,
                    "text": chunk_text,
                    "source": os.path.basename(pdf_path),
                    "page": page_num,
                    "heading": ""
                })
                start += MAX_CHUNK_LENGTH
    return chunks


def create_vector_ready_kb(pdf_paths, output_json_path, ocr=True):
    """
    Parses multiple PDFs with Docling and produces a single JSON suitable for vector DB ingestion.
    Uses fallback extraction for PDFs Docling cannot read.
    """

    # --- PDF pipeline options ---
    pipeline_opts = PdfPipelineOptions()
    pipeline_opts.do_ocr = ocr                  # Enable OCR for scanned PDFs
    pipeline_opts.do_table_structure = True     # Keep table structure if present

    # --- Create converter ---
    converter = DocumentConverter(
        allowed_formats=[InputFormat.PDF],
        format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_opts)}
    )

    all_chunks = []

    for pdf_path in pdf_paths:
        print(f"Processing PDF: {pdf_path}")
        try:
            result = converter.convert(pdf_path)
            doc = result.document
        except Exception as e:
            print(f"Docling failed to parse {pdf_path}, using fallback. Error: {e}")
            doc = []

        pdf_chunks = []

        if doc:  # Docling succeeded
            for page_num, page in enumerate(doc, start=1):
                blocks = getattr(page, "blocks", [])
                current_heading = ""
                buffer_text = ""

                if not blocks and not getattr(page, "text", "").strip():
                    # Empty page, fallback
                    pdf_chunks.extend(extract_text_fallback(pdf_path))
                    break

                if not blocks:
                    # Only page.text available
                    page_text = getattr(page, "text", "").strip()
                    if page_text:
                        pdf_chunks.extend(extract_text_fallback(pdf_path))
                    continue

                # Process blocks
                for block in blocks:
                    text = getattr(block, "text", "").strip()
                    if not text:
                        continue

                    if getattr(block, "type", "").lower() in ["heading", "title"]:
                        if buffer_text:
                            chunk_id = f"{os.path.basename(pdf_path).replace('.pdf','')}_p{page_num}_s{len(pdf_chunks)}"
                            pdf_chunks.append({
                                "id": chunk_id,
                                "text": buffer_text.strip(),
                                "source": os.path.basename(pdf_path),
                                "page": page_num,
                                "heading": current_heading
                            })
                            buffer_text = ""
                        current_heading = text
                        continue

                    buffer_text += " " + text

                    # Split buffer into chunks
                    while len(buffer_text) > MAX_CHUNK_LENGTH:
                        chunk_text = buffer_text[:MAX_CHUNK_LENGTH].strip()
                        chunk_id = f"{os.path.basename(pdf_path).replace('.pdf','')}_p{page_num}_s{len(pdf_chunks)}"
                        pdf_chunks.append({
                            "id": chunk_id,
                            "text": chunk_text,
                            "source": os.path.basename(pdf_path),
                            "page": page_num,
                            "heading": current_heading
                        })
                        buffer_text = buffer_text[MAX_CHUNK_LENGTH:].strip()

                # Save remaining buffer
                if buffer_text:
                    chunk_id = f"{os.path.basename(pdf_path).replace('.pdf','')}_p{page_num}_s{len(pdf_chunks)}"
                    pdf_chunks.append({
                        "id": chunk_id,
                        "text": buffer_text.strip(),
                        "source": os.path.basename(pdf_path),
                        "page": page_num,
                        "heading": current_heading
                    })

        else:  # Docling failed completely, fallback
            pdf_chunks.extend(extract_text_fallback(pdf_path))

        all_chunks.extend(pdf_chunks)

    # --- Save all chunks to a single JSON ---
    with open(output_json_path, "w", encoding="utf-8") as f:
        json.dump(all_chunks, f, ensure_ascii=False, indent=2)

    print(f"Saved combined vector-ready KB JSON: {output_json_path}")


# --- Main execution ---
if __name__ == "__main__":
    create_vector_ready_kb(pdf_files, output_json_path)
