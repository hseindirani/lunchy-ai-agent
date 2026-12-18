def chunk_document(text: str) -> list[str]:
    title = ""
    section = ""
    paragraphs = []
    chunks = []

    def save_chunk():
        content = "\n".join(paragraphs).strip()

        if content:
            chunk = "\n\n".join(
                part for part in [title, section, content]
                if part
            )

            chunks.append(chunk)

    for line in text.splitlines():
        if line.startswith("# "):
            save_chunk()
            paragraphs.clear()

            title = line[2:].strip()
            section = ""

        elif line.startswith("## "):
            save_chunk()
            paragraphs.clear()

            section = line[3:].strip()

        else:
            paragraphs.append(line)

    save_chunk()

    return chunks