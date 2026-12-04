import re


def normalize(text):
    text = str(text).strip()
    text = text.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
    text = re.sub("[أإآ]", "ا", text)
    text = text.replace("ى", "ي").replace("ة", "ه")
    text = re.sub(r"[\u064B-\u0652]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text

NUMBER_WORDS = {
    "واحد": "1", "اتنين": "2", "اثنين": "2", "ثلاث": "3", "تلات": "3",
    "ثلاثه": "3", "تلاته": "3", "اربع": "4", "اربعه": "4", "خمس": "5",
    "خمسه": "5", "ست": "6", "سته": "6", "تسع": "9", "عشر": "10", "عشره": "10",
}

ATTRIBUTES = ["روز", "لبني", "ابيض", "فضي", "دهبي", "جولد", "كبير", "كبيره", "صغير", "صغيره", "فرو"]


def signature(text):
    words = set(text.split())
    numbers = set(re.findall(r"\d+", text))
    numbers |= {NUMBER_WORDS[w] for w in words if w in NUMBER_WORDS}
    attrs = {w for w in ATTRIBUTES if w in words}
    return numbers, attrs

def attributes_match(a, b):
    return signature(a) == signature(b)