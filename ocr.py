"""OCR a book page photo with Sarvam Document AI.

Command line: python ocr.py page.jpg en-IN
"""
import io
import os
import sys
import time
import urllib.request
import zipfile

from dotenv import load_dotenv
from PIL import Image, ImageOps
from sarvamai import SarvamAI

load_dotenv()
DONE = {"completed", "partially_completed", "failed", "rejected"}


def prepare(image_bytes: bytes) -> bytes:
    """Fix phone rotation and shrink very large photos."""
    img = ImageOps.exif_transpose(Image.open(io.BytesIO(image_bytes))).convert("RGB")
    img.thumbnail((2500, 2500))
    out = io.BytesIO()
    img.save(out, "JPEG", quality=90)
    return out.getvalue()


def read_page(image_bytes: bytes, language: str = "en-IN", timeout: int = 180) -> str:
    key = os.getenv("SARVAM_API_KEY")
    if not key:
        raise RuntimeError("SARVAM_API_KEY is missing. Add it to your .env file.")
    client = SarvamAI(api_subscription_key=key)
    job = client.doc_ai.parse(
        file=[("page.jpg", prepare(image_bytes), "image/jpeg")],
        language=language,
        output_format="md",
    )
    deadline = time.time() + timeout
    while True:
        status = client.doc_ai.get_status(job_id=job.job_id).status.lower()
        if status in DONE:
            break
        if time.time() > deadline:
            raise TimeoutError(f"OCR job {job.job_id} did not finish in {timeout}s.")
        time.sleep(3)
    if status not in ("completed", "partially_completed"):
        raise RuntimeError(f"OCR job {job.job_id} ended with status: {status}")

    url = client.doc_ai.get_download_url(job_id=job.job_id).url
    with urllib.request.urlopen(url, timeout=60) as resp:
        archive = zipfile.ZipFile(io.BytesIO(resp.read()))
    names = sorted(n for n in archive.namelist() if n.endswith(".md"))
    if not names:
        raise RuntimeError(f"No text file in output: {archive.namelist()}")
    return "\n\n".join(archive.read(n).decode("utf-8") for n in names)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: python ocr.py page.jpg [language, e.g. hi-IN]")
    with open(sys.argv[1], "rb") as f:
        print(read_page(f.read(), sys.argv[2] if len(sys.argv) > 2 else "en-IN"))
