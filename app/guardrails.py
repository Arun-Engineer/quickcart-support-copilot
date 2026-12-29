def redact_phone(text):
    words = text.split()
    safe_words = []
    for word in words:
        clean_word = word.strip("?.!")
        if clean_word.isdigit() and len(clean_word) == 10:
            safe_words.append("[PHONE]")
        else:
            safe_words.append(word)
    return " ".join(safe_words)


def redact_email(text):
    words = text.split()
    safe_words = []
    for word in words:
        clean_word = word.strip("?!")
        if "@" in clean_word:
            safe_words.append("[EMAIL]")
        else:
            safe_words.append(word)
    return " ".join(safe_words)


def redact_pii(text):
    text = redact_phone(text)
    text = redact_email(text)
    return text
