---
title: Niko AI Video Generator
emoji: 🎬
colorFrom: purple
colorTo: blue
sdk: gradio
sdk_version: 6.34.0
app_file: app.py
python_version: "3.12"
short_description: Phone se AI video banao - Wan2.2, free ZeroGPU
startup_duration_timeout: 1h
preload_from_hub:
  - Wan-AI/Wan2.2-TI2V-5B-Diffusers
models:
  - Wan-AI/Wan2.2-TI2V-5B-Diffusers
tags:
  - text-to-video
  - image-to-video
  - wan2.2
  - zerogpu
---

# 🎬 Niko AI Video Generator

Phone se AI video banane wala app. Prompt likho, video banao, MP4 download kar lo.
Photo doge toh photo se video banega (image-to-video), bina photo ke sirf text se banega (text-to-video).

- **Model:** `Wan-AI/Wan2.2-TI2V-5B-Diffusers` (open-source, Apache-2.0)
- **Hosting:** Hugging Face Spaces + free ZeroGPU
- **Default:** 480p, 49 frames (~2 second), 20 steps — free quota bachane ke liye

---

## ⚠️ Pehle sach jaan lo: ye UNLIMITED nahi hai

- Free Hugging Face account ko ZeroGPU ka roz sirf **~5 minute GPU time** milta hai.
  Quota pehli baar GPU use karne ke **24 ghante baad** reset hota hai (midnight par nahi).
- Default settings par roz **kuch short clips** (lagbhag 4–8, time ke hisaab se) ban sakte hain.
  Frames/steps badhaoge toh clips aur kam ho jayenge.
- Ek clip ek hi GPU call me banta hai aur uski limit **120 second** hai, isliye
  yahan resolution 480p aur clip chhota rakha gaya hai. 720p/5-second wala
  full-quality mode free quota me reliably nahi chalega.
- ZeroGPU shared hota hai — **queue aur cold-start** (pehli baar model load hona)
  me time lag sakta hai. Pehla build model (~34 GB) download karta hai, usme
  kaafi time lagega, ghabrana mat.
- Quota usi account ka katega jo **login karke Generate** dabayega. Hamesha apne
  account se login karke use karo.
- **Ek important shart:** free account par apna ZeroGPU Space host karne ke liye
  account ka **email verified** hona chahiye aur account **30 din se purana**
  hona chahiye (ek free account max 2 ZeroGPU Spaces host kar sakta hai).
  Agar tumhara account naya hai, toh Space ban jayega lekin ZeroGPU hardware
  select nahi hoga — tab ya toh 30 din wait karna padega, ya dusro ke public
  ZeroGPU Spaces use karne padenge.

### Paid lene se kya badlega?

- **HF PRO** lene par roz ka ZeroGPU quota ~5 minute se badhkar **~40 minute**
  ho jata hai, queue me priority milti hai, aur quota ke baad prepaid credits
  se aur GPU time kharida ja sakta hai. Naye account par bhi ZeroGPU Space
  host ho jata hai.
- **Paid GPU Space / cloud GPU** (ghante ke hisaab se paisa) lene par quota wali
  tension khatm ho jati hai — jab tak GPU chalu hai, video bante rahenge,
  720p aur lambe clips bhi chalenge. Lekin paisa lagta rahega, isliye bina
  soche mat lena.
- Sach ye hai: **kahin bhi sach-much "unlimited free" AI video nahi milta**,
  kyunki har video ke peeche asli GPU time lagta hai. Free me hamesha kuch
  limit hogi; zyada chahiye toh ya apna GPU, ya paid GPU.

---

## 📱 Phone se setup — Hugging Face Space (sirf ek baar)

Ye sab phone ke browser (Chrome) se hoga. PC ki zaroorat nahi hai.

### Step 1: Hugging Face account banao
1. Phone browser me `huggingface.co` kholo → **Sign Up**.
2. Email + password se account banao, username chun lo (yehi tumhare Space ke link me aayega).
3. Email par aaya **verification link** kholkar email verify karo. (Ye zaroori hai.)
4. Password kisi ko mat bhejo — Muse ko bhi nahi. Muse ko password/token kabhi mat do.

### Step 2: Naya Space banao
1. Login karke `huggingface.co/new-space` kholo.
2. **Space name:** `ai-video-generator` (ya jo pasand ho)
3. **License:** `Apache-2.0`
4. **SDK:** `Gradio` select karo.
5. **Hardware:** `ZeroGPU` select karo. ⚠️ Koi paid GPU (T4/A10G/A100 waghera)
   **mat** select karna, warna paisa lagega. Sirf ZeroGPU free hai.
   - Agar ZeroGPU option dikhai hi nahi de raha, toh sabse common wajah hai
     account ka 30 din se naya hona (upar wali shart). Tab account bana kar
     chhod do, 30 din baad yehi steps follow karna. Tab tak Muse se yahin
     chat me video banwa sakte ho.
6. **Visibility:** `Public` rakho (simple rahega).
7. **Create Space** dabao.

### Step 3: Files upload karo
1. Space banne ke baad upar **Files** tab kholo.
2. **Add file → Upload files** dabao.
3. Ye 4 files select karke upload karo (Muse ne jo files di hain):
   - `app.py`
   - `story_tools.py` (Story + Style feature ka code — ye bhi zaroor upload karna, warna app start nahi hoga)
   - `requirements.txt`
   - `README.md` (ye purani default README ko replace karegi — yehi file
     Space ki setting rakhti hai, isliye ye upload karna sabse zaroori hai)
4. Neeche **Commit changes** dabao.

### Step 4: Build ka wait karo, phir test karo
1. **App** tab par jao. Pehli baar build me packages install honge aur model
   download hoga — isme **10–30 minute ya zyada** lag sakta hai. Page band
   karke baad me bhi aa sakte ho, build chalta rahega.
2. Jab app khul jaye, prompt likho (English me best result aata hai), size
   **Portrait 480x832** rakho, frames **49**, steps **20** — aur **Generate** dabao.
3. Queue me time lage toh wait karo. Video banne par video ke neeche wale
   download button se **MP4 phone me save** kar lo.
4. Agar error aaye, toh Space ke **Logs** tab ka screenshot Muse ko bhej do —
   Muse code fix karke nayi file de dega, tumhe bas dobara upload karna hoga.

### Roz ka use
- Apne Space ka link bookmark kar lo, login rakho, prompt likho, generate karo.
- Quota khatm ho jaye toh agle din (pehle use ke 24 ghante baad) phir try karo.
- Achha prompt = achha video. Example: *"A white cat wearing sunglasses sits
  on a surfboard, ocean waves, sunny beach, cinematic camera movement"*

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
Default settings (480p, 49 frames, 20 steps) par ek clip lagbhag 50 second GPU time maangta hai, matlab **4 scenes ≈ 200 second** (roz ke 300 second quota ka bada hissa) aur **6 scenes ≈ poora din ka quota**. Portrait/Landscape/Square — teeno par hisaab lagbhag yahi rehta hai.
Isliye pehli story **4 scenes** ki rakho. Zyada lambi kahani ho toh
aaj kuch scenes, kal baaki — quota roz reset hota hai.

---

## 🐙 GitHub par code rakhna (optional, backup ke liye)

GitHub sirf code rakhta hai, video wahan nahi banta — video Hugging Face ke
GPU par banta hai. Phir bhi code ka backup aur version history ke liye GitHub
repo banana achha idea hai.

**Phone se khud banana ho toh:**
1. `github.com` par account banao / login karo.
2. **New repository** → naam `ai-video-generator` → **Create repository**.
3. Repo me **Add file → Upload files** se ye files upload karo:
   `app.py`, `story_tools.py`, `requirements.txt`, `README.md`, `.gitignore`
   (phone par upload button na dikhe toh browser me "Desktop site" on kar lo).
4. **Commit changes** dabao. Ho gaya.

**Ya Muse se karwana ho toh:** GitHub account bana kar Muse se bolo
"mera GitHub connect kar do" — connect hone ke baad Muse khud repo bana kar
saari files push kar dega, aur aage ke code changes bhi wahi karega.
Password/token Muse ko chat me kabhi mat bhejna; connection hamesha official
login page se hota hai.

⚠️ Model ki files (GBs me hoti hain) GitHub/HF Space repo me kabhi upload mat
karna. App model ko khud Hugging Face se download karta hai.

---

## 🛠️ Kuch gadbad ho toh

| Problem | Wajah / ilaaj |
|---|---|
| ZeroGPU hardware option nahi dikh raha | Account 30 din se naya hai ya email verify nahi hai. Email verify karo; naya account hai toh wait karna padega. |
| Build bahut der se chal raha hai | Pehli baar ~34 GB model download hota hai. 1 ghante tak ka time rakha gaya hai, wait karo. |
| Generate par quota error | Roz ka ~5 minute free quota khatm. Frames/steps kam rakho, ya 24 ghante baad try karo. |
| Video beech me ruk gaya / timeout | Settings zyada heavy thi. 480p, 49 frames, 20 steps par wapas aao. |
| Queue me bahut wait | ZeroGPU shared hai, peak time par aisa hota hai. Thodi der baad try karo. |
| YouTube style check fail ho gaya | Video private/age-restricted ho sakta hai, ya network slow hai. Style dropdown se khud chun lo — story phir bhi chalegi. |
| Clips nahi jud rahe | Sirf MP4 clips do, 2-6 files, naam `1.mp4`, `2.mp4`... rakho. Koi file kharab ho toh use dobara download karke try karo. |
| Kuch aur error | Logs tab ka screenshot Muse ko bhej do. |

---

## Files ki jaankari

| File | Kaam |
|---|---|
| `app.py` | Poora app — model loading, text/image-to-video, Gradio UI |
| `story_tools.py` | Story + Style ka logic — style presets, scene banana, YouTube style check, clips jodna (sab CPU par, quota free) |
| `requirements.txt` | Python packages (Gradio/torch HF khud deta hai, isliye yahan nahi hain) |
| `README.md` | Ye file + upar wali YAML setting jo Space ko configure karti hai |
| `.gitignore` | GitHub ke liye — model files/secrets galti se upload na hon |

Model ka license Apache-2.0 hai. Jo video banao, unke use ki zimmedari tumhari
hai — kisi asli insaan ki photo bina uski ijazat ke mat use karo.
