from pydantic import BaseModel, ConfigDict, Field, field_validator

class AskRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    question: str = Field(min_length=3, max_length=500, examples=["When should we roll back a release?"])
    top_k: int = Field(3, ge=1, le=5)
    @field_validator("question")
    @classmethod
    def meaningful(cls, value):
        if not any(c.isalpha() for c in value):
            raise ValueError("Enter a question containing words.")
        return value

class Source(BaseModel):
    title: str
    section: str
    text: str
    score: float

class AskResponse(BaseModel):
    question: str
    answer: str
    sources: list[Source]
    mode: str
    status: str

class DocumentInfo(BaseModel):
    title: str
    chunks: int

class AddDocumentRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=80, pattern=r"^[A-Za-z0-9_-]+$")
    text: str = Field(min_length=20, max_length=30000)

class AddDocumentResponse(BaseModel):
    title: str
    chunks_added: int
    total_chunks: int
