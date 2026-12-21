# Niko AI Video Generator 🎬

Phone se chalane wala free AI video generator. App cloud (Hugging Face ZeroGPU) par chalti hai — phone me kuch install nahi hota, sirf link khulta hai.

## Do versions hain

| Folder | Model | Khaas baat |
|---|---|---|
| `wan-2.2/` ⭐ recommended | Wan 2.2 TI2V-5B | Fast, text + photo dono se video, portrait (Reels/Shorts) theek chalta hai |
| `cogvideox/` | CogVideoX 1.5-5B | Landscape me detail achhi, lekin slow, sirf text se video |

## Features (dono me)

- Prompt se short AI video clip, MP4 download
- **Story + Style:** story likho, main character batao, style chuno (cinematic / cartoon / anime / horror / comedy / 3D animation...) ya YouTube link do — app style ka andaaz lagakar story ko scenes me tod deta hai
- **Clips jodo:** scene clips ko jodkar ek poori story video
- Free quota ke liye eco settings default

## Sach wali baat

Ye **unlimited nahi hai**. Free cloud GPU par roz ka limited quota milta hai (lagbhag 5 GPU-minute/day), matlab roz kuch short clips. Har scene ka clip quota leta hai, isliye pehli story 4 scenes ki rakho.

## Setup

Har folder ke andar apni `README.md` hai jisme phone se Hugging Face Space banane ke step-by-step Hinglish instructions hain. Short me: huggingface.co par account → New Space → Gradio + ZeroGPU → us folder ki 4 files (`app.py`, `story_tools.py`, `requirements.txt`, `README.md`) upload → build ka wait → video banao.

Note: apna free ZeroGPU Space host karne ke liye Hugging Face account email-verified aur 30 din purana hona chahiye.
