"""Curated surgical topics with default learning resources."""

from dataclasses import dataclass, field


@dataclass
class SurgicalTopic:
    name: str
    description: str
    tags: list[str] = field(default_factory=list)
    default_sources: list[str] = field(default_factory=list)


SURGICAL_TOPICS: dict[str, SurgicalTopic] = {
    "appendectomy": SurgicalTopic(
        name="Appendectomy",
        description="Surgical removal of the appendix, one of the most common emergency operations",
        tags=["general surgery", "emergency", "laparoscopic"],
        default_sources=[
            "https://www.ncbi.nlm.nih.gov/books/NBK287954/",
            "https://www.youtube.com/watch?v=3mRjEKugnlE",
        ],
    ),
    "cholecystectomy": SurgicalTopic(
        name="Cholecystectomy",
        description="Surgical removal of the gallbladder, commonly performed laparoscopically",
        tags=["general surgery", "laparoscopic", "biliary"],
        default_sources=[
            "https://www.ncbi.nlm.nih.gov/books/NBK448145/",
        ],
    ),
    "hernia-repair": SurgicalTopic(
        name="Hernia Repair",
        description="Surgical correction of inguinal, femoral, umbilical, and incisional hernias",
        tags=["general surgery", "laparoscopic", "open"],
        default_sources=[
            "https://www.ncbi.nlm.nih.gov/books/NBK513332/",
        ],
    ),
    "coronary-artery-bypass": SurgicalTopic(
        name="Coronary Artery Bypass Grafting",
        description="Open heart surgery to restore blood flow around blocked coronary arteries",
        tags=["cardiac surgery", "cardiothoracic"],
        default_sources=[
            "https://www.ncbi.nlm.nih.gov/books/NBK499926/",
        ],
    ),
    "thyroidectomy": SurgicalTopic(
        name="Thyroidectomy",
        description="Partial or complete removal of the thyroid gland",
        tags=["endocrine surgery", "head and neck"],
        default_sources=[
            "https://www.ncbi.nlm.nih.gov/books/NBK481w/ 540/",
        ],
    ),
    "total-hip-replacement": SurgicalTopic(
        name="Total Hip Replacement",
        description="Replacement of the hip joint with a prosthetic implant",
        tags=["orthopedic surgery", "arthroplasty"],
        default_sources=[
            "https://www.ncbi.nlm.nih.gov/books/NBK507864/",
        ],
    ),
    "colectomy": SurgicalTopic(
        name="Colectomy",
        description="Partial or complete removal of the colon",
        tags=["colorectal surgery", "general surgery"],
        default_sources=[
            "https://www.ncbi.nlm.nih.gov/books/NBK562179/",
        ],
    ),
    "nephrectomy": SurgicalTopic(
        name="Nephrectomy",
        description="Surgical removal of a kidney",
        tags=["urology", "laparoscopic"],
        default_sources=[
            "https://www.ncbi.nlm.nih.gov/books/NBK534208/",
        ],
    ),
    "craniotomy": SurgicalTopic(
        name="Craniotomy",
        description="Surgical opening of the skull to access the brain",
        tags=["neurosurgery"],
        default_sources=[
            "https://www.ncbi.nlm.nih.gov/books/NBK560819/",
        ],
    ),
    "mastectomy": SurgicalTopic(
        name="Mastectomy",
        description="Surgical removal of one or both breasts",
        tags=["breast surgery", "oncology"],
        default_sources=[
            "https://www.ncbi.nlm.nih.gov/books/NBK470230/",
        ],
    ),
}


def list_topics() -> list[SurgicalTopic]:
    return list(SURGICAL_TOPICS.values())


def get_topic(slug: str) -> SurgicalTopic | None:
    return SURGICAL_TOPICS.get(slug.lower())
