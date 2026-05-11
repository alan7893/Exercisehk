import asyncio
from io import BytesIO

import fitz
import pytesseract
from PIL import Image, ImageOps

from app.ai_client import OpenAICompatibleClient
from app.config import Settings
from app.models import PageImage


SUPPORTED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp", "image/tiff", "image/bmp"}
SUPPORTED_PDF_TYPES = {"application/pdf"}


class UnsupportedFileTypeError(ValueError):
    pass


class OCRService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.ai_client = OpenAICompatibleClient(settings)

    async def extract_text(self, filename: str, content_type: str, data: bytes) -> str:
        pages = render_upload_to_images(filename, content_type, data)
        if not pages:
            return ""

        engine = self.settings.ocr_engine.lower()
        if engine == "qwen_vl":
            texts = [await self.ai_client.ocr_image(page) for page in pages]
        elif engine == "tesseract":
            texts = [
                await asyncio.to_thread(_tesseract_ocr, page, self.settings.tesseract_language)
                for page in pages
            ]
        else:
            raise ValueError("OCR_ENGINE must be either 'tesseract' or 'qwen_vl'.")

        return "\n\n".join(text.strip() for text in texts if text.strip())


def render_upload_to_images(filename: str, content_type: str, data: bytes) -> list[PageImage]:
    normalized_type = (content_type or "").lower()
    if normalized_type in SUPPORTED_PDF_TYPES or filename.lower().endswith(".pdf"):
        return _render_pdf(filename, data)
    if normalized_type in SUPPORTED_IMAGE_TYPES or _looks_like_image(filename):
        return [_normalize_image(filename, data)]
    raise UnsupportedFileTypeError("Please upload a PDF or image file.")


def _render_pdf(filename: str, data: bytes) -> list[PageImage]:
    pages: list[PageImage] = []
    with fitz.open(stream=data, filetype="pdf") as document:
        for index, page in enumerate(document, start=1):
            pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
            pages.append(
                PageImage(
                    filename=f"{filename}-page-{index}.png",
                    content_type="image/png",
                    data=pixmap.tobytes("png"),
                )
            )
    return pages


def _normalize_image(filename: str, data: bytes) -> PageImage:
    with Image.open(BytesIO(data)) as image:
        normalized = ImageOps.exif_transpose(image).convert("RGB")
        output = BytesIO()
        normalized.save(output, format="PNG")
    return PageImage(filename=f"{filename}.png", content_type="image/png", data=output.getvalue())


def _tesseract_ocr(page: PageImage, language: str) -> str:
    with Image.open(BytesIO(page.data)) as image:
        return pytesseract.image_to_string(image, lang=language)


def _looks_like_image(filename: str) -> bool:
    return filename.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"))
