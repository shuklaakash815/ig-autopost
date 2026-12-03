# @not_a_libral Auto-Post (free)

posts.csv  ->  Template.jpeg par image  ->  Instagram par auto-publish.
Sab kuch GitHub Actions (free) + Instagram Graph API (free) par chalta hai.
**Jab tak `approved = yes` nahi, kuch live nahi hota.**

---------------------------------------------------------------
## SETUP (ek baar, ~30-40 min)

### A. Meta side (Instagram token)
Meta ka UI badalta rehta hai, naam thoda alag dikh sakta hai.

1. https://developers.facebook.com par jao (wahi Facebook account jo Page ka admin hai) -> **My Apps -> Create App**.
   App type "Business" ya "Other", koi bhi naam (jaise `notalibral-poster`).
2. **Tools -> Graph API Explorer** kholo. Upar apna app select karo.
3. **Permissions** mein ye add karo:
   `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`, `business_management`
4. **Generate Access Token** dabao, popup mein apna Page aur Instagram account select karke allow karo.
   Ye *short-lived user token* hai (kuch ghante chalta hai).
5. Isko long-lived banao. Browser mein ye URL kholo (4 jagah apni values daalo):
   `https://graph.facebook.com/v21.0/oauth/access_token?grant_type=fb_exchange_token&client_id=APP_ID&client_secret=APP_SECRET&fb_exchange_token=SHORT_TOKEN`
   (APP_ID aur APP_SECRET: App Settings -> Basic). Jo `access_token` mile wo LONG_USER_TOKEN hai.
6. Page token nikalo: `https://graph.facebook.com/v21.0/me/accounts?access_token=LONG_USER_TOKEN`
   Apne Page ke saamne `id` (PAGE_ID) aur `access_token` (PAGE_TOKEN) copy karo.
   Long-lived user token se nikala hua Page token aam taur par expire nahi hota.
7. Instagram ID nikalo: `https://graph.facebook.com/v21.0/PAGE_ID?fields=instagram_business_account&access_token=PAGE_TOKEN`
   `instagram_business_account.id` hi **IG_USER_ID** hai.

App "Development" mode mein rakhna theek hai. Apne hi account par post karne ke liye App Review nahi chahiye.

### B. GitHub side
1. github.com par free account -> **New repository** -> naam `ig-autopost` -> **Public** (zaroori: Instagram ko image ka public URL chahiye).
2. Is zip ki saari files repo mein upload karo (**Add file -> Upload files**). `.github` folder bhi.
3. **Settings -> Secrets and variables -> Actions -> New repository secret**, do secrets banao:
   - `IG_ACCESS_TOKEN` = PAGE_TOKEN
   - `IG_USER_ID`      = Instagram ID (step A7)
4. **Actions** tab -> agar poochhe to workflows enable karo.

Token/secret kabhi repo ki file mein mat likhna, sirf Secrets mein.

---------------------------------------------------------------
## ROZ KA USE

1. `posts.csv` kholo (GitHub par pencil icon se edit, ya Excel mein "CSV UTF-8" save karke upload).
2. Ek nayi row jodo:
   | column | kya likhna hai |
   |---|---|
   | id | unique, jaise 002 |
   | scheduled_at_ist | `2026-12-05 19:00` (IST, 24 ghante) |
   | approved | `no` se `yes` tabhi karo jab post dekh li ho |
   | tag | upar wali lal pill (khaali chhod sakte ho) |
   | headline | lines `|` se alag, aakhri line lal, jaise `यूपी की वो बात|कहता कोई नहीं` |
   | body | chhota text (khaali chhod sakte ho) |
   | cta | neeche ka box (khaali chhod sakte ho) |
   | caption | poora caption + hashtags |
3. Pehle `approved=no` rakh ke preview dekhna ho to apne computer par `python make_post.py --all` chalao, `images/` mein dekho.
4. Sab theek ho to `approved=yes`. Baaki bot karega: image banayega, time aane par post karega, aur `posted.json` mein likh dega.

Bot har 30 min chalta hai, isliye post 0-30 min (kabhi zyada) late ho sakti hai.
Agar scheduled time se 6 ghante se zyada nikal gaya to wo post `missed` mark hoti hai aur late nahi jaati (purani news ki post na jaye).

---------------------------------------------------------------
## PEHLI BAAR TEST
- **Actions -> autopost -> Run workflow** se manual chala sakte ho.
- Instagram mein "test mode" nahi hota. Pehle ek harmless post `approved=yes` aur 15 min aage ka time daal ke chalao.

## COMPUTER PAR LOCAL TEST (optional)
```
pip install pillow requests
python make_post.py --all       # sab rows ki images (approved ho ya na ho)
python publish.py --dry-run     # batata hai kya post hoti, kuch post nahi karta
```

## DHYAN DENE WALI BAATEIN
- Repo public hai, isliye `approved=yes` ke baad jaise hi image ban kar commit hoti hai, koi use raw link se dekh sakta hai (live hone se pehle). Isliye `approved=yes` tabhi karo jab time paas ho.
- Instagram API se ek din mein ~100 posts tak ki limit hai, tumhare liye bahut hai.
- Sirf JPEG feed posts. Template 1080x1350 (4:5) mein resize hota hai, kyunki Instagram 4:5 se patla nahi leta.
- GitHub 60 din tak repo mein koi activity na ho to scheduled workflow band kar deta hai. posts.csv edit karte rahoge to chalta rahega.
- Agar password badla ya app hataya to token invalid ho jata hai, step A4-A7 dobara karke secret update karo.
- Fail hone par Actions tab mein run ka log dekho. `FAILED:` ke saath Meta ka error likha hota hai. Post agle run mein dobara try hoti hai.

## FILES
- `posts.csv`        tumhara content + schedule + approval
- `make_post.py`     image banata hai (Template.jpeg par)
- `publish.py`       Instagram par post karta hai
- `posted.json`      bot ka record (kya post ho chuka, kya missed)
- `assets/`          Template.jpeg + Hindi font
- `.github/workflows/autopost.yml`  har 30 min ka schedule
