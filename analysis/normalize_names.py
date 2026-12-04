import re
import pandas as pd

df = pd.read_csv("exported_tables/products.csv")


def normalize(text):
    text = str(text).strip()
    text = text.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
    text = re.sub("[أإآ]", "ا", text)
    text = text.replace("ى", "ي").replace("ة", "ه")
    text = re.sub(r"[\u064B-\u0652]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text


df["name_norm"] = df["name"].apply(normalize)

print("قبل:", df["name"].nunique())
print("بعد:", df["name_norm"].nunique())