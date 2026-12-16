import os
import time
from google import genai
from google.genai import types
from playwright.sync_api import sync_playwright

client = genai.Client()

def gorev_calistir(gorev_metni):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_context(viewport={"width": 1280, "height": 800}).new_page()
        page.goto("https://www.google.com")
        time.sleep(2)

        config = types.GenerateContentConfig(
            tools=[types.Tool(computer_use=types.ComputerUse(environment=types.Environment.ENVIRONMENT_BROWSER))]
        )

        ekran_goruntusu = page.screenshot(type="png")
        contents = [
            types.Content(role="user", parts=[
                types.Part(text=gorev_metni),
                types.Part.from_bytes(data=ekran_goruntusu, mime_type="image/png"),
            ])
        ]

        for adim in range(10):
            response = client.models.generate_content(
                model="gemini-2.5-computer-use-preview-10-2025",
                contents=contents,
                config=config,
            )
            candidate = response.candidates[0]
            contents.append(candidate.content)

            function_calls = [part.function_call for part in candidate.content.parts if part.function_call]
            if not function_calls:
                print("Sonuç:", response.text)
                break

            for call in function_calls:
                if call.name == "click_at":
                    args = call.args or {}
                    page.mouse.click(int(args.get("x", 0) / 1000 * 1280), int(args.get("y", 0) / 1000 * 800))
                elif call.name == "type_text_at":
                    args = call.args or {}
                    page.mouse.click(int(args.get("x", 0) / 1000 * 1280), int(args.get("y", 0) / 1000 * 800))
                    page.keyboard.type(args.get("text", ""))
                elif call.name == "navigate":
                    args = call.args or {}
                    page.goto(args.get("url", "https://www.google.com"))

                time.sleep(2)

            contents.append(types.Content(role="user", parts=[types.Part(text="İşlem tamamlandı, yeni ekranı kontrol et.")]))

        browser.close()
