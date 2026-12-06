import json, subprocess
c = json.load(open(r"C:\Users\user\Isler\youtube-kanal\config\telegram.json"))
cap = "CI/CD necə işləyir — Bopa Bank, addım-addım izah (Azərbaycanca səs + altyazı)"
r = subprocess.run(["curl", "-s", "-F", f"chat_id={c['chat_id']}", "-F", "video=@cicd-izah.mp4", "-F", f"caption={cap}",
                    "-F", "supports_streaming=true", f"https://api.telegram.org/bot{c['token']}/sendVideo"], capture_output=True, text=True)
print(r.stdout[:200])
