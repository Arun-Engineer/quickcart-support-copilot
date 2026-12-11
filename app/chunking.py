from pathlib import Path

POLICY_DIR = Path(__file__).parent.parent /"data"/ "policies"

def make_chunk(source, section, lines):
    body = " ".join(lines).strip()

    return {
        "text": section + ": " + body,
        "section": section,
        "source": source
    }

def chunk_by_heading(text, source):

    chunks = []
    current_section = None
    current_lines = []

    for line in text.splitlines():
        line = line.strip()

        if line.startswith("## "):
            if current_section is not None and current_lines:
                chunks.append(make_chunk(source, current_section, current_lines))
            current_section = line[3:]
            current_lines = []

        elif line.startswith("# ") or line == "":
            continue

        elif current_section is not None:
            current_lines.append(line)

    if current_section is not None and current_lines:
        chunks.append(make_chunk(source, current_section, current_lines))

    return chunks

def load_all_chunks():

    chunks = []

    for file in sorted(POLICY_DIR.glob("*.md")):
        read = file.read_text(encoding="utf-8")

        created_chunk = chunk_by_heading(read, file.name)
        chunks.extend(created_chunk)

    return chunks

