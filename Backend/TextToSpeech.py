from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import os

# Save HTML template
HtmlCode = '''<!DOCTYPE html>
<html lang="en">
<head>
    <title>Text to Speech</title>
</head>
<body>
    <p id="text"></p>
    <script>
        function speak(text) {
            let msg = new SpeechSynthesisUtterance(text);
            msg.lang = "en-US";
            window.speechSynthesis.speak(msg);
        }
    </script>
</body>
</html>'''

os.makedirs("Data", exist_ok=True)
Link = os.path.abspath("Data/VoiceTTS.html")
with open(Link, "w", encoding="utf-8") as f:
    f.write(HtmlCode)

def TextToSpeech(text):
    # Reinitialize browser each time
    chrome_options = Options()
    chrome_options.add_experimental_option("detach", True)  # keep browser open (optional)
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)

    try:
        driver.get("file:///" + Link.replace("\\", "/"))
        driver.execute_script(f"speak({repr(text)})")
    finally:
        driver.quit()   # close after speaking

# Main loop
if __name__ == "__main__":
    while True:
        user_text = input("Enter text to speak (or 'exit' to quit): ")
        if user_text.lower() == "exit":
            break
        TextToSpeech(user_text)
