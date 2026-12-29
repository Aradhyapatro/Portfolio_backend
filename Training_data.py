import json
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel, Field
from pypdf import PdfReader


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "Data"
OUTPUT_DIR = BASE_DIR / "trained_data_bank"
OUTPUT_FILE = OUTPUT_DIR / "resume_data.json"

load_dotenv(BASE_DIR.parent.parent.parent / ".env")


class ContactDetails(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    linkedin: str | None = None
    github: str | None = None
    portfolio: str | None = None


class Experience(BaseModel):
    title: str
    company: str
    location: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    description: list[str] = Field(default_factory=list)
    technologies: list[str] = Field(default_factory=list)


class Project(BaseModel):
    name: str
    description: str | None = None
    technologies: list[str] = Field(default_factory=list)
    links: list[str] = Field(default_factory=list)


class Education(BaseModel):
    institution: str
    degree: str | None = None
    field_of_study: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    details: list[str] = Field(default_factory=list)


class ResumeData(BaseModel):
    about_me: str = ""
    contact: ContactDetails = Field(default_factory=ContactDetails)
    skills: list[str] = Field(default_factory=list)
    experience: list[Experience] = Field(default_factory=list)
    projects: list[Project] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    achievements: list[str] = Field(default_factory=list)
    languages: list[str] = Field(default_factory=list)
    source_files: list[str] = Field(default_factory=list)


def extract_pdf_text(pdf_path: Path) -> str:
    reader = PdfReader(pdf_path)
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages).strip()


def build_prompt(documents: list[tuple[str, str]]) -> str:
    document_sections = "\n\n".join(
        f"--- START FILE: {name} ---\n{text}\n--- END FILE: {name} ---"
        for name, text in documents
    )
    return f"""
Extract the person's resume/profile data from the PDF text below.

Return only facts present in the documents. Do not invent or infer unsupported
details. Merge duplicate information across the files, normalize capitalization,
and remove duplicate skills, experience entries, projects, and achievements.
Use categories matching the requested JSON schema.

Documents:
{document_sections}
"""


def parse_json_response(content: str) -> dict[str, Any]:
    content = content.strip()
    if content.startswith("```"):
        content = content.removeprefix("```json").removeprefix("```").strip()
        if content.endswith("```"):
            content = content[:-3].strip()
    return json.loads(content)


def main() -> None:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY environment variable is not set.")

    pdf_files = sorted(DATA_DIR.glob("*.pdf"))
    if not pdf_files:
        raise FileNotFoundError(f"No PDF files found in {DATA_DIR}")

    documents = [(pdf.name, extract_pdf_text(pdf)) for pdf in pdf_files]
    client = Groq(api_key=api_key)

    response = client.chat.completions.create(
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a precise resume information extractor. "
                    "Respond with valid JSON only."
                ),
            },
            {"role": "user", "content": build_prompt(documents)},
        ],
        temperature=0,
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "resume_data",
                "schema": ResumeData.model_json_schema(),
            },
        },
    )

    raw_content = response.choices[0].message.content
    if not raw_content:
        raise RuntimeError("Groq returned an empty response.")

    extracted = parse_json_response(raw_content)
    extracted["source_files"] = [name for name, _ in documents]
    resume_data = ResumeData.model_validate(extracted)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(
        json.dumps(resume_data.model_dump(mode="json"), indent=2, ensure_ascii=False)
        + "\n",
        encoding="utf-8",
    )
    print(f"Saved structured resume data to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
