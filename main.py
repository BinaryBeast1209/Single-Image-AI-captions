import base64, requests
from config import HF_API_KEY

API_URL = "https://router.huggingface.co/v1/chat/completions"
HEADERS = {"Authorization": f"Bearer {HF_API_KEY}", "Content-Type": "application/json"}
MODELS = ["zai-org/GLM-4.5V", "Qwen/Qwen2.5-VL-72B-Instruct", "Qwen/Qwen2.5-VL-32B-Instruct", "google/gemma-3-27b-it"]

def extract_err(r: requests.Response) -> str:
    try:
        j = r.json()
        return j.get("error", {}).get("message") or str(j)
    except Exception:
        return (r.text or "").strip() or r.reason or "Request failed."

def box(title: str, lines: list[str], icon: str):
    w = max(30, len(title) + 4, *(len(x) for x in lines))
    print("\n" + "┏" + "━" * (w + 2) + "┓")
    print(f"┃ {icon} {title.ljust(w - 2)} ┃")
    print("┣" + "━" * (w + 2) + "┫")
    for x in lines:
        print(f"┃ {x.ljust(w)} ┃")
    print("┗" + "━" * (w + 2) + "┛\n")

def caption_single_image():
    image_source = input("🖼️ Enter image filename (default: test.jpg): ").strip() or "test.jpg"
    try:
        with open(image_source, "rb") as f:
            b64_str = base64.b64encode(f.read()).decode("utf-8")
    except Exception as e:
        box("File Error", [f"Could not load: {image_source}", f"Reason: {e}"], "❌")
        return

    base = {
        "messages": [{
            "role": "user",
            "content": [
                {"type": "text", "text": "Give a short caption for this image."},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_str}"}},
            ],
        }],
        "max_tokens": 60,
        "temperature": 0.2,
    }

    last = None
    for model in MODELS:
        try:
            r = requests.post(API_URL, headers=HEADERS, json=dict(base, model=model), timeout=120)
            if r.status_code != 200:
                last = extract_err(r)
                continue
            cap = (r.json().get("choices", [{}])[0].get("message", {}).get("content") or "").strip()
            if cap:
                box("Image Caption Generated", [f"🖼️ Image  : {image_source}", "📝 Caption:", f"   {cap}"], "🎉")
                return
            last = "No caption found."
        except Exception as e:
            last = str(e)

    box("Caption Failed", [f"🖼️ Image  : {image_source}", f"❌ Error : {last or 'Unknown error'}"], "⚠️")

if __name__ == "__main__":
    caption_single_image()
