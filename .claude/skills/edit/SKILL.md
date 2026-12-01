---
name: edit
description: خالده تكتب /edit بعد ما ترفع فيديو على مجلد art في Google Drive. يسوي مونتاج احترافي كامل بهوية TOT (Peach Studio): يلقى آخر فيديو، يصحح الإضاءة والألوان، يعيد إضاءة المكان بإحساس سينمائي بالـ AI إذا طلبت، يقص ويرتب الإيقاع، يضيف كتابة أو ترجمة بالخطوط المعتمدة، ويرجع فيديو جاهز للنشر مع الكابشن والهاشتاقات.
---

# /edit: مونتاج TOT الاحترافي

**القاعدة:** خالده ترسل `/edit` (وممكن معاه ملاحظة قصيرة). أنت تسلّم **فيديو نهائي** في نفس الرد، بدون أسئلة كثيرة. سؤال واحد بس إذا شي مستحيل تخمينه.

## ١. جيب الفيديو
- Google Drive: آخر فيديو في مجلد **art** (`parentId = '1XaKhS_BD-RGfzi9Vsb6uyzP3wi9Nlwhy'`، رتب بـ `modifiedTime desc`).
- نزّله بـ `curl -sL "https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t"`. لو رجع HTML، الملف مقفول: قولها تفتح مجلد art بالرابط.
- `ffprobe`: الأبعاد، الدوران (`rotation`)، الصوت، المدة. فيديو عرضي يتلف لطولي 1080×1920.
- شوف contact sheet قبل أي قرار.

## ٢. حدد النوع
| النوع | العلامة | المعالجة |
|---|---|---|
| **رسم من فوق** | إيد + ورقة | سرعة ٢–٤٠×، زوم إن/أوت متناوب، اللوحة النهائية أول ثانيتين، شيل الشريط آخر شي |
| **كلام للكاميرا** | وجه + صوت | قص السكتات (`cut-silences`)، ترجمة كلمة كلمة (`embedded-captions` أو overlay)، زوم خفيف على الجمل المهمة |
| **منتج / أدوات** | أغراض بدون وجه | لقطات قصيرة ١.٥–٣ث، ماكرو، أسماء الأدوات |

## ٣. الإضاءة والألوان (دايماً)
- اشيل الضوء الأحمر: `colorbalance=rs=-.06:rm=-.04:bs=.03`
- grade دافي خوخي: `eq=saturation=1.08:contrast=1.05:gamma=1.03`, highlights warm, vignette خفيف، grain خفيف.
- **إعادة إضاءة سينمائية للمكان (AI):** Seedance 2.5 `mode: video_edit` على المقطع (≤١٠ث) مع برومبت: "Keep the person, pose, face, clothes and motion identical. Relight the room as a warm cinematic evening scene: soft lamps, golden practical lights, deep shadows, tidy background." التكلفة تقريباً ١٦ كريدت/ثانية بـ1080p. **اسأل قبل** إذا أكثر من ١٦٠ كريدت.

## ٤. الكتابة (هوية Peach Studio)
- إنجليزي: Cormorant Garamond للعناوين، Allura للمسة. عربي: Aref Ruqaa للعناوين، Amiri للنص.
- الألوان: Peach #E9966B · Sand #F6E3D2 · Sage #A7B98A · Lime #D9E8A6 · Cocoa #4A3A2C.
- الكتابة على الفيديو **بالإنجليزي**، والوصف بالعربي. اكتبها HTML وصورها بـ Playwright (PNG شفاف)، مو `drawtext`.
- مكانها فوق في النص (safe zone: لا تحت ٣٠٠px من الأسفل).
- نهاية: *Khalida* بـ Allura.

## ٥. التصدير والتسليم
- 1080×1920، 30fps، H.264 crf 17، AAC، faststart. بدون شاشة سودا في الآخر.
- شوف ٦ فريمات من النهائي قبل التسليم.
- `SendUserFile` الفيديو + في الرد: جدول قصير بالي سويته، كابشن عربي، سؤال، ٥ هاشتاقات، وتكلفة الكريدت إذا انصرف.

## ممنوع
- ردود طويلة أو تعليمات بدل فيديو.
- تغيير اللوحة نفسها بالـ AI.
- خطوط غير المعتمدة.
