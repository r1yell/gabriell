"""Makes the Part 1 voices with Gemini TTS, one file per line, in voices/. The key is added by the session's proxy."""
import base64,json,os,subprocess,sys,time,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));os.makedirs(H+"/voices",exist_ok=True)
MODEL=os.environ.get("TTS_MODEL","gemini-3.8-flash-tts")
cues=json.loads(subprocess.check_output(["node","-e","console.log(JSON.stringify(require(process.argv[1]).CUES))",H+"/part-1.js"]))
V={"":("Sulafat","Young Filipina woman, 20, warm and honest, telling a close friend her life story. Natural conversational Tagalog, never theatrical."),
"mama":("Vindemiatrix","Filipina mother, gentle and tender, holding back tears as she says goodbye to her baby. Natural Tagalog, soft."),
"papa":("Algieba","Filipino father, low, warm and caring, a little playful. Natural Tagalog."),
"inay":("Gacrux","Filipina grandmother, late 60s, soft aged voice, loving, calling her grandchild to eat. Natural Tagalog."),
"lila":("Laomedeia","Little Filipina girl, 8, bright, high, playful, giggling. Natural childlike Tagalog.")}
MOOD={"P1-S1-L1":"quiet, thoughtful","P1-S2-L1":"heavy, tender","P1-S3-L1":"warm, calm","P1-S4-L1":"fond, light","P1-S5-L1":"amused, loving","P1-S6-L1":"sad at first, then glad and grateful at the end"}
def one(c):
    id,_,_,who,ch=c;out=f"{H}/voices/{id}.wav"
    if os.path.exists(out) and id not in sys.argv: return id+" kept"
    v,s=V[who];txt=f"{s} Emotion: {MOOD.get(id,'as described')}.\n\nRead only this line, in Tagalog:\n{' '.join(ch)}"
    body=json.dumps({"contents":[{"parts":[{"text":txt}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":v}}}}}).encode()
    for k in range(4):
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",body,{"Content-Type":"application/json"}),timeout=90))
            d=r["candidates"][0]["content"]["parts"][0]["inlineData"];raw=base64.b64decode(d["data"])
            rate=d["mimeType"].split("rate=")[1].split(";")[0] if "rate=" in d["mimeType"] else "24000"
            fmt=[] if raw[:4]==b"RIFF" else ["-f","s16le","-ar",rate,"-ac","1"]
            subprocess.run(["ffmpeg","-loglevel","error","-y",*fmt,"-i","-","-af","silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",out],input=raw,check=True);return id+" ok"
        except urllib.error.HTTPError as e:
            m=e.read().decode()[:300]
            if e.code not in(429,500,503) or k==3: return f"{id} HTTP {e.code} {m}"
            time.sleep(8*(k+1))
        except (KeyError,IndexError) as e:
            if k==3: return f"{id} no audio returned"
with ThreadPoolExecutor(3) as ex: print(*ex.map(one,cues),sep="\n")
