
import io
import re
import pymupdf

from docx import Document


class ResumeParser:

    @staticmethod
    def extract_pdf(file_content: bytes) -> str:
        pages = []

        with pymupdf.open(
            stream=file_content,
            filetype="pdf"
        ) as document:

            for page in document:
                pages.append(page.get_text(sort=True))

        return "\n".join(pages)

    @staticmethod
    def extract_docx(file_content: bytes) -> str:

        document = Document(io.BytesIO(file_content))

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
        ]

        for table in document.tables:
            for row in table.rows:
                paragraphs.extend(
                    cell.text for cell in row.cells
                )

        return "\n".join(paragraphs)

    @staticmethod
    def clean_text(text: str) -> str:

        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)

        return text.strip()

    def parse(self, file_content: bytes, filename: str):

        extension = filename.lower().rsplit(".", 1)[-1]

        if extension == "pdf":
            text = self.extract_pdf(file_content)

        elif extension == "docx":
            text = self.extract_docx(file_content)

        else:
            raise ValueError("Unsupported file format")

        text = self.clean_text(text)

        if not text:
            raise ValueError(
                "No readable text found in the resume"
            )

        return {
            "filename": filename,
            "file_type": extension,
            "word_count": len(text.split()),
            "character_count": len(text),
            "extracted_text": text
        }
