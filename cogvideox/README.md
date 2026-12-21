---
title: Niko AI Video Generator CogVideoX
emoji: 🎬
colorFrom: indigo
colorTo: pink
sdk: gradio
sdk_version: 6.34.0
app_file: app.py
python_version: "3.12"
short_description: Phone se AI video banao - CogVideoX, free ZeroGPU
startup_duration_timeout: 1h
preload_from_hub:
  - zai-org/CogVideoX1.5-5B
models:
  - zai-org/CogVideoX1.5-5B
tags:
  - text-to-video
  - cogvideox
  - zerogpu
---

# 🎬 Niko AI Video Generator — CogVideoX version

Phone se AI video banane wala app. Prompt likho, video banao, MP4 download kar lo.
Ye version **sirf text-to-video** hai — photo se video (image-to-video) isme nahi
hai, kyunki CogVideoX me T2V aur I2V alag-alag model checkpoints hain aur dono
load karne se download/memory lagbhag double ho jata. Photo-to-video chahiye
toh Wan 2.2 wala version use karo.

- **Model:** `zai-org/CogVideoX1.5-5B` (CogVideoX LICENSE — Apache-2.0 nahi hai, neeche dekho)
- **Hosting:** Hugging Face Spaces + free ZeroGPU (koi paid GPU nahi)
- **ECO default:** 1024x576, 33 frames (~2 second), 25 steps — free quota me **zyada clips** ke liye optimize kiya gaya hai

---

## ⚠️ Pehle sach jaan lo: ye UNLIMITED nahi hai

- Free Hugging Face account ko ZeroGPU ka roz sirf **~5 minute (300 second)
  GPU time** milta hai. Quota pehli baar GPU use karne ke **24 ghante baad**
  reset hota hai (midnight par nahi).
- CogVideoX, Wan 2.2 se **slow** hai. Official model card ke hisaab se
  5-second (81 frames) video 50 steps par ek H100 GPU par bhi ~550 second
  leta hai jab saare memory-saving optimizations on hon. Isliye is app me
  model poora GPU par rakha hai (CPU offload off — wo slow kar deta hai) aur
  defaults chhote rakhe hain.
- Ek clip ek hi GPU call me banta hai aur uski limit **120 second** hai.
  Max settings (1360x768, 81 frames, 50 steps) free ZeroGPU par timeout
  ho sakti hain aur quota bhi waste hoga.
- ZeroGPU shared hota hai — **queue aur cold-start** me time lag sakta hai.
  Pehla build model download karega, usme kaafi time lagega, ghabrana mat.
- Quota usi account ka katega jo **login karke Generate** dabayega. Hamesha
  apne account se login karke use karo.
- **Ek important shart:** free account par apna ZeroGPU Space host karne ke
  liye account ka **email verified** hona chahiye aur account **30 din se
  purana** hona chahiye (ek free account max 2 ZeroGPU Spaces host kar sakta
  hai). Agar tumhara account naya hai, toh Space ban jayega lekin ZeroGPU
  hardware select nahi hoga — tab 30 din wait karna padega. Tab tak Muse se
  yahin chat me video banwa sakte ho.

### Roz kitne clips banenge? (andaaz)

App har clip ke liye sirf utna hi GPU time maangta hai jitna settings ko
chahiye (tight duration request), taaki quota waste na ho. 300 second/day
quota ke hisaab se andaaz:

| Settings | Size | Frames | Steps | GPU time/clip (andaaz) | Clips/day (andaaz) |
|---|---|---|---|---|---|
| **ECO (default)** | 1024x576 | 33 (~2s) | 25 | ~35s | **~6–8** |
| Balanced | 1360x768 | 49 (~3s) | 30 | ~71s | ~4 |
| Max (not recommended) | 1360x768 | 81 (~5s) | 50 | 120s cap, timeout risk | ~2 koshish, phir quota khatm |

Ye andaaz hai — asli time queue, cold-start aur GPU load par depend karta
hai, aur pehle real run ke baad hi pakka pata chalega. Failed/timeout clip
par bhi quota kat sakta hai, isliye ECO default se shuru karo.

---

## ⚖️ Wan 2.2 vs CogVideoX — kaunsa chunein?

| | Wan 2.2 TI2V-5B | CogVideoX1.5-5B (ye version) |
|---|---|---|
| Quality | Achhi, 480p default par smooth | Native 1360x768 par sharp, lekin ECO size par quality thodi kam |
| Speed (free quota) | Fast — roz zyada clips | Slow — roz kam clips |
| VRAM | 24GB class GPU (offload ke saath) | Poora model GPU par ~33GB peak; tiling ke saath kam |
| License | **Apache-2.0** (commercial use free) | **CogVideoX LICENSE** (commercial use ke liye registration zaroori) |
| Text + Image to Video | **Dono, ek hi model se** | Sirf text-to-video (I2V alag checkpoint hai) |
| Portrait (Reels/Shorts) | Haan, 480x832 native jaisa | Experimental — model landscape ke liye trained hai |
| FPS | 24 fps | 16 fps |

**Meri salah:** roz ke use aur zyada clips ke liye **Wan 2.2 version** better
hai. CogVideoX tab try karo jab landscape me zyada sharp/detail wala clip
chahiye aur kam clips chalenge.

### License ki baat (zaroori)

CogVideoX1.5-5B **Apache-2.0 nahi hai** — ye alag **CogVideoX LICENSE** ke
under hai:
- Academic research ke liye free use allowed hai.
- **Commercial use** (paisa kamane ke liye) se pehle basic commercial
  license ke liye register karna padta hai, aur uske baad bhi service par
  **10 lakh (1 million) visits/month** se zyada hue toh alag license lagega.
- Military ya illegal use allowed nahi hai.

Apne personal videos ke liye koi dikkat nahi hai. Kabhi isse paisa kamane
ka plan bane toh pehle license register kar lena — Muse se pooch lena,
guide kar dega.

---

## 📱 Phone se setup — Hugging Face Space (sirf ek baar)

Ye sab phone ke browser (Chrome) se hoga. PC ki zaroorat nahi hai.
Paid GPU bilkul nahi lena hai — sirf free ZeroGPU.

### Step 1: Hugging Face account banao
1. Phone browser me `huggingface.co` kholo → **Sign Up**.
2. Email + password se account banao, username chun lo.
3. Email par aaya **verification link** kholkar email verify karo. (Zaroori hai.)
4. Password kisi ko mat bhejo — Muse ko bhi nahi.

### Step 2: Naya Space banao
1. Login karke `huggingface.co/new-space` kholo.
2. **Space name:** `ai-video-generator-cogvideox` (ya jo pasand ho)
3. **License:** `other` / CogVideoX license select karo agar option mile.
4. **SDK:** `Gradio` select karo.
5. **Hardware:** `ZeroGPU` select karo. ⚠️ Koi paid GPU (T4/A10G/A100)
   **mat** select karna, warna paisa lagega. Sirf ZeroGPU free hai.
   - Agar ZeroGPU option dikhai hi nahi de raha, toh sabse common wajah hai
     account ka 30 din se naya hona. Tab account bana kar chhod do, 30 din
     baad yehi steps follow karna.
6. **Visibility:** `Public` rakho.
7. **Create Space** dabao.

### Step 3: Files upload karo
1. Space banne ke baad upar **Files** tab kholo.
2. **Add file → Upload files** dabao.
3. Ye 4 files upload karo:
   - `app.py`
   - `story_tools.py` (Story + Style feature ka code — ye bhi zaroor upload karna, warna app start nahi hoga)
   - `requirements.txt`
   - `README.md` (purani default README ko replace karegi — yehi file
     Space ki setting rakhti hai, isliye ye sabse zaroori hai)
4. Neeche **Commit changes** dabao.

### Step 4: Build ka wait karo, phir test karo
1. **App** tab par jao. Pehli baar build me packages install honge aur model
   download hoga — **10–30 minute ya zyada** lag sakta hai.
2. App khul jaye toh prompt English me detail me likho, settings **ECO
   default** (1024x576, 33 frames, 25 steps) hi rakho, **Generate** dabao.
3. Video banne par download button se **MP4 phone me save** kar lo.
4. Error aaye toh Space ke **Logs** tab ka screenshot Muse ko bhej do —
   Muse code fix karke nayi file de dega.

### Roz ka use
- Space ka link bookmark kar lo, login rakho, prompt likho, generate karo.
- Quota khatm ho jaye toh pehle use ke 24 ghante baad phir try karo.
- Achha prompt = achha video. CogVideoX ko lamba, detail wala English prompt
  pasand hai. Example: *"A white cat wearing sunglasses sits on a surfboard
  riding ocean waves, sunny beach, cinematic camera movement, detailed,
  realistic"*

---

## 📖 Story + Style — kahani se poori video

App me ab ek **"Story + Style"** section hai. Apni story do, style chuno,
aur app story ko scenes me todkar har scene ka ready prompt bana dega.
Phir ek-ek scene generate karke clips ko jod lo — poori kahani ki video
taiyaar. Story scenes banana, YouTube style check aur clips jodna —
ye teeno kaam **CPU par hote hain, GPU quota bilkul nahi lagta**. Quota
sirf clip generate karne par lagta hai.

### Kaise use karein

1. **Story likho.** English me likhoge toh result sabse achha aayega
   (model English sabse achhe se samajhta hai). Hinglish bhi chalegi —
   app use waise ka waisa prompt me daal dega, jhootha translation nahi
   karega. Har scene ke liye 1-2 line rakho. Example:
   > *A small rabbit lived in a jungle. One day he found a big mango.
   > He carried it home. His mother was very happy. Everyone ate the
   > mango together and laughed.*
2. **Main character likho** (English me), jaise
   `a cute baby rabbit wearing a red scarf` — ye har scene ke prompt me
   jayega, isliye character har clip me lagbhag same dikhega.
3. **Style chuno** — Cinematic Film, Cartoon/Kids Story, Anime,
   Realistic, Horror/Dark, Funny/Comedy, Nature Documentary ya
   3D Animation.
4. **(Optional) YouTube link do.** Kisi video ka link paste karke
   **"Style check karo"** dabao — app video ka title, channel aur
   thumbnail dikha kar style ka andaaz laga dega aur dropdown me wo
   style select kar dega. Pasand na aaye toh khud badal lo.
5. **"Story se scenes banao"** dabao. Numbered scene prompts milenge,
   aur Scene 1 ka prompt upar wale prompt box me apne aap bhar jayega.
6. **Ek-ek scene generate karo.** Scene selector se scene chuno (prompt
   upar bhar jayega), **Generate** dabao, clip download kar lo. File
   naam `1.mp4`, `2.mp4`, `3.mp4`... rakhna, order pakka rahega.
7. **Clips jodo.** Saare clips bann jayein toh neeche **"Clips jodo"**
   me 2-6 MP4 upload karke ek poori story video bana lo aur download
   kar lo. Ye bhi free hai, quota nahi lagta.

### YouTube link wali baat — sach jaan lo

- App YouTube video **download nahi karta**. Sirf public jaankari —
  video ka **title, channel naam aur thumbnail** — lekar title ke
  shabdon se style ka **andaaz** lagata hai. Isliye andaaz kabhi-kabhi
  galat bhi ho sakta hai; tab style khud chun lo.
- Tumhari video us video ki **exact copy nahi** banegi — same character,
  same scene, same music copy nahi hoga. Tumhari apni original story
  hogi, bas style/mood us jaisa lagega. Kisi ki video copy karke apni
  kehna sahi bhi nahi hai.
- Style ka aur pakka andaaz chahiye (colors, camera movement, pacing)
  toh YouTube link **Muse ko chat me bhejo** — Muse video dekh-samajh
  kar har scene ke liye aur achhe prompts bana dega, jo tum app me
  paste kar sakte ho.
- Private ya age-restricted video ki jaankari YouTube nahi deta — tab
  style check fail hoga, lekin story aur manual style phir bhi chalega.

### Scenes = quota ka hisaab

Har scene ek alag clip hai, aur har clip par ek baar GPU quota lagta hai.
ECO settings (1024x576, 33 frames, 25 steps) par ek clip lagbhag 35 second GPU time maangta hai, matlab **4 scenes ≈ 140 second** aur **6 scenes ≈ 210 second** (roz ka quota 300 second hai). Balanced/native settings par har scene ~71 second lega — tab 4 scenes me hi quota lagbhag khatm ho jayega, isliye story ke liye ECO default hi rakho.
Isliye pehli story **4 scenes** ki rakho. Zyada lambi kahani ho toh
aaj kuch scenes, kal baaki — quota roz reset hota hai.

---

## 🐙 GitHub par code rakhna (optional, backup ke liye)

GitHub sirf code rakhta hai, video wahan nahi banta — video Hugging Face ke
GPU par banta hai.

**Phone se khud banana ho toh:**
1. `github.com` par login karo → **New repository** → naam
   `ai-video-generator-cogvideox` → **Create repository**.
2. **Add file → Upload files** se upload karo:
   `app.py`, `story_tools.py`, `requirements.txt`, `README.md`, `.gitignore`
   (upload button na dikhe toh browser me "Desktop site" on kar lo).
3. **Commit changes** dabao.

**Ya Muse se karwana ho toh:** GitHub connect kar do, Muse khud repo bana
kar files push kar dega. Password/token chat me kabhi mat bhejna.

⚠️ Model ki files (GBs me) GitHub/HF Space repo me kabhi upload mat karna.
App model ko khud Hugging Face se download karta hai.

---

## 🛠️ Kuch gadbad ho toh

| Problem | Wajah / ilaaj |
|---|---|
| ZeroGPU hardware option nahi dikh raha | Account 30 din se naya hai ya email verify nahi hai. |
| Build bahut der se chal raha hai | Pehli baar model download hota hai. Wait karo. |
| Generate par quota error | Roz ka ~5 minute free quota khatm. ECO settings rakho, 24 ghante baad try karo. |
| Video timeout ho gaya | Settings zyada heavy thi. ECO default (1024x576, 33 frames, 25 steps) par wapas aao. |
| Portrait video ajeeb lag raha hai | Model landscape ke liye trained hai; portrait experimental hai. Landscape use karo. |
| YouTube style check fail ho gaya | Video private/age-restricted ho sakta hai, ya network slow hai. Style dropdown se khud chun lo — story phir bhi chalegi. |
| Clips nahi jud rahe | Sirf MP4 clips do, 2-6 files, naam `1.mp4`, `2.mp4`... rakho. Koi file kharab ho toh use dobara download karke try karo. |
| Queue me bahut wait | ZeroGPU shared hai, peak time par aisa hota hai. |
| Kuch aur error | Logs tab ka screenshot Muse ko bhej do. |

---

## Files ki jaankari

| File | Kaam |
|---|---|
| `app.py` | Poora app — model loading, text-to-video, Gradio UI |
| `story_tools.py` | Story + Style ka logic — style presets, scene banana, YouTube style check, clips jodna (sab CPU par, quota free) |
| `requirements.txt` | Python packages (Gradio/torch HF khud deta hai) |
| `README.md` | Ye file + upar wali YAML setting jo Space ko configure karti hai |
| `.gitignore` | GitHub ke liye — model files/secrets galti se upload na hon |

Jo video banao, unke use ki zimmedari tumhari hai — kisi asli insaan ko
bina uski ijazat ke video me mat dikhao.
