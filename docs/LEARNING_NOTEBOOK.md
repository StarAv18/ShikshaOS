# Day 1 | Parabola
Formula y = a(x-h)^2 + k. Jab x = h hota hai, square zero ho jaata hai. Isliye vertex (h,k) hai. Example a=1, h=2, k=-1 pe x=3 daalo. Answer 0 hai.
Why skip a=0? Graph horizontal line ban jaayega. Slider sign cross kare toh +1 se -1 directly jaata hai.
Graph SVG quadratic Bezier se draw hota hai. Formula aur answer ka source math.js hai. test.cjs expanded formula se 2646 cases compare karta hai.
Interview question — accuracy aur mastery same hain? Nahi. Accuracy sahi attempts ka fraction hai. Mastery ke liye unseen questions aur time ke saath performance ka evidence chahiye.

## 1 • Baseline
Storage block ho toh quiz band nahi hona chahiye. Score RAM mein rakho, persistence ko optional banao. Browser regression test teen widths pe keyboard se solve karta hai. Test likhna aur run karna alag evidence hai.

## 2 • Retrieval
“Jhula” mein “pendulum” word nahi hai. Phrase matching se relevant card milta hai. Prerequisite edge pendulum se free fall tak le jaata hai. Top-1 score = correct first cards / total queries. Tiny curated examples se unseen questions ka performance predict nahi kar sakte.
## 3 • Voice
Stop dabate hi turn number badhta hai. Purana callback late aaye toh ignore karo. Speech support missing ho toh typed input safe hai. Audio ko silently cloud pe nahi bhejte.
## 4 • Physics
Flight ka vertical displacement y = gt(T−t)/2 hai. t = T/2 par peak gT²/8 milta hai. Pendulum mein length four times se period double hota hai. Small angle assumption ke liye 12 degrees limit rakhi hai.
## 5 • Practice and teacher demo
Accuracy = correct / attempts. Bayesian tracker ka prior 0.5 hai. Slip 0.1, guess 0.2 aur learning 0.1 illustrative hain. Pehla correct answer posterior ko 0.818 aur next estimate ko 0.836 karta hai. Teacher demo sirf generated records se banta hai. Class switch authentication nahi hai.

## 6 • Provider boundary
Browser mein key store nahi karni. Native Python window se local Ollama ko fixed loopback address pe question jaata hai. Personal cloud gate abhi off hai. Canary ka matlab synthetic value. Test mein provider wahi value return kare toh UI ko generic error milna chahiye. Real Windows vault test abhi pending hai.

## 7 • Release and interviews

**Question — Search kaise kaam karta hai?** Har note mein terms count karo. Jo words bahut notes mein hain unko kam weight do. IDF = log(11 / (1 + document frequency)) + 1. Vector ko unit length par normalise karo. Query aur note ka dot product cosine similarity deta hai. Keyword count aur phrase bonus add hote hain. Ye sparse retrieval hai. Isme neural embedding training nahi hui.

**Dry run — query “jhula”.** Direct keyword absent hai. Dictionary se pendulum ko 3 points milte hain. Source card 10 dikhta hai. Uski prerequisite card 8 hai. Question ka exact answer notes mein na ho toh guess karne ki jagah source check karo.

**Question — quiz mein 100% aur estimate 84% kyun?** Ek correct attempt ka score 1/1 hai. Model ko guessing ka chance 0.2 lagta hai. Correct posterior = 0.45 / (0.45 + 0.10). Learning transition add karne par 83.64% aata hai. Ye illustrative probability hai. Calibration ke liye naye students ke held-out answers chahiye.

**Bug diary.** Early question generator mein consecutive vertex questions ka same answer aa raha tha. Ab second parameter attempt ke saath change hota hai. Local cache update ke liye version badla. Hosted private page ko cache nahi karte.

**Demo.** Pehle jhula search karo. Moon gravity select karo, period compare karo. Practice mein ek answer do, progress dikhao. Last mein Teacher demo ka synthetic label aur check-in rule explain karo. Live speech tabhi dikhao jab device support verify ho.

**Scale discussion.** Ten notes ka linear scan simple hai. Large corpus ke liye inverted index aur held-out retrieval evaluation use karenge. Hosted student sync se pehle tenant isolation, consent aur actual free limits verify karne honge.

## Local model experiment • 16 December
Qwen 0.5B CPU par run hua. Pehle 180 tokens mein answer cut gaya. Short prompt ke baad bhi 2 second pendulum ka period length quadruple karne par model ne 1 s bola. Sahi answer 2 × √4 = 4 s hai. Isliye narrow numeric patterns ko solver pe route kiya. Unsupported prompts pe draft label hai. Model ko raw score dene ka right nahi hai.
Speech test mein 6 known synthetic English words aur fixed grammar the. Real microphone, accents aur noisy rooms ka result isse prove nahi hota.

## Checked maths and revision
User ke input ko eval nahi karna. Strict pattern se numbers nikalo. Monic quadratic mein D = b² − 4c hai. Example x² + 5x + 6 mein D = 1, isliye roots −2 aur −3 hain. Assessment pehle overdue, phir unattempted, phir upcoming topics choose karta hai. Score har submission par sirf ek baar save hota hai.
## Eight labs
Simulation tests mein extremes zaroor check karo. Refraction mein n₁ sin θ₁ / n₂ > 1 ho toh arcsin ka real value nahi hai. Is state par total internal reflection dikhao. Probability mein seed ko reset karne se same trials milte hain.

## Teacher analytics • reproducible synthetic study
Question — kisi learner ne 7 days mein wapas practice ki? Model ka target no return hai. Train 1,200 synthetic records, test 300 alag learners. Future wait time input banaoge toh leakage hoga. Sirf past gap aur score use kiya.
Logistic formula p = 1 / (1 + exp(−z)). z = 0.659 + 0.172 × gap − 0.256 × score. Gap alone AUROC 0.640, plus score 0.703. Brier score 0.235 se 0.220 hua. Ye artificial generator ki behaviour hai. Real school impact ka claim nahi karna.

## Local AI in the browser
Static hosted app ko user ke localhost se kabhi connect nahi karte. Python launcher 127.0.0.1 par studio aur model route saath serve karta hai. Form mein local session marker tabhi milta hai. Origin, Host, same-session aur input size checks pass hone par Ollama call hota hai. Is token ka kisi provider account se relation nahi hai. Model error par fallback automatic nahi hai.

## Offline mode
Offline check ke liye network ko test harness mein reject kiya aur disk se actual HTML files load ki. Algebra ka back link pehle folder kholta tha. Ab index.html explicit hai. Private hosting se signed pages cache nahi karte. Notes browser memory mein hain aur search match ke saath original line number dikhate hain.

## Windows vault test
Real user key test credentials mein kabhi use mat karo. Isolated random entry, second process se compare, phir deletion verify karte hain. Memory mock se OS behaviour prove nahi hota. Windows run unavailable ho toh gate off hi rehna chahiye.
Final guard — agar model length limit par stop kare toh incomplete answer ko final answer ki tarah display nahi karte. Backend unavailable status deta hai aur static notes accessible rehte hain.

### Portable studio aur offline examples

**Idea** — Agar learner speed ka question poochta hai toh model download karwana zaroori nahi. Pehle exact pattern aur units check karo. Solve offline ka alag endpoint hai. Match nahi hua toh example ko edit karne ka prompt milta hai. Model ko request nahi jaati.

**Math** — Average acceleration a = (v − u) / t. Agar u = 14 m/s, v = 2 m/s aur t = 3 s, toh (2 − 14) / 3 = −4 m/s². Minus sign velocity ki direction mein change dikhata hai. Zero time pe division rok dete hain.

**Implementation** — Fixed patterns input ko numbers mein convert karte hain. Arbitrary expression execute nahi hota. LLM zyada phrasings samajh sakta hai, lekin exact arithmetic ke liye formulas repeatable hain. UI mein question edit karte hi sequence number badhta hai taaki purana answer nayi query par na dikhe.

**Debugging** — jsdom aur Node fetch ke AbortSignal alag the. HTTP test mein same AbortController use karne se request server tak pahunchi. Packaged app ko empty folder se chala ke check kiya ki assets actual bundle se load ho rahe hain.

**Interview** — Model busy hai toh practice kaise chalegi? Sirf /ask inference slot leta hai. /solve bounded calculation directly karta hai. Dono paths same session checks lagate hain. Linux pass se Windows Credential Manager ka proof nahi milta.

### Budget race aur cancellation

Socho limit 1000 units hai. Do requests 500 each ki hain. Agar dono pehle balance padhein aur baad mein debit karein, dono pass ho sakti hain. Isliye lock ke andar used + pending + maximum ko check karte hain aur wahi reservation likhte hain. 75% par warning, 90% par stop. Aath workers wale test mein sirf ek reservation mili.

Test rates par 50 input × 2 + 7 output × 3 = 121 micro-USD. Ye example rates hain. Real provider ki rates aur account usage verify nahi hui. Timeout pe zero charge assume karna galat hai. Usage unknown ho toh next request block hoti hai.

**Interview** — Cancel aur refund alag kyun hain? Socket close karne se app wait karna chhodti hai. Server tak kaam pahunch gaya ho toh execution ho sakta hai. Isliye cancel ke baad bhi missing usage ko unknown rakhte hain. Process lock doosre device ya restart ko cover nahi karta.

### Exact retry aur progress recovery

Maan lo y = (x − 3)² + 2 hai aur x = 3. Galat answer diya toh normal next question mein numbers badal jaate hain. Retry mein same seed rakhne se wahi question milta hai. Bracket zero hai, toh y = 2. Har submission ka alag attempt number hai, lekin question ki pehchaan topic aur seed se hoti hai.

Map mein har missed item ek baar aata hai. Correct retry par entry hat jaati hai. Dono attempts score mein rehte hain. Ek sahi, ek galat aur ek correct retry se 2/3 ≈ 67% accuracy hai. Mastery estimate alag hai. Retry ke turant baad sahi answer long-term learning prove nahi karta.

**Interview** — Purana backup kaise chalega? Pehle har topic ka question seed uske previous attempts ka count tha. Usi rule se old rows migrate ki. Import mein saari rows validate hoti hain. Confirm ke baad storage write successful ho tabhi memory replace hoti hai. Blind merge se repeated imports ka score double ho sakta tha. Browser test mein pehle galat answer diya, phir same question solve karke reload par 2/3 verify kiya.

### Voice se example tak

Learner ne “speed” bola. Microphone se chaar seconds tak mono audio aata hai. 16,000 samples/s × 2 bytes × 4 s = 128,000 bytes. WAV ke liye format aur duration pehle check karte hain. Decoder ke paas sirf chhe English choices hain. Speed milne par question box mein “speed 60 m in 5 s” dikhta hai. Learner numbers edit karke Ask dabata hai tabhi answer nikalta hai.

**Real bug** — Pehle audio check sahi words count karta tha lekin galat result par bhi successful exit de sakta tha. Ab ek bhi wrong word ya unsolvable example check fail karta hai. Silent clip decoder tak nahi jaati.

**Interview** — Kya 6/6 ka matlab 100% speech accuracy hai? Nahi. Ye generated clips ka regression test hai. Accent, background noise aur unknown words ke liye alag evaluation chahiye. Isi liye transcript review zaroori hai.

### Search ranking aur source verification

“Turning point” aur “परवलय का शीर्ष” same concept ke do queries hain. Keyword list mein aliases use hote hain. Doosri list TF-IDF word vectors ka cosine use karti hai. Raw scores ke scales alag hain. Isliye reciprocal rank fusion use kiya. Har list mein rank r ka contribution 1/(60+r) hai. Rank 1 aur 2 wala result 1/61 + 1/62 ≈ 0.0325 paata hai. Sirf ek list mein first aane waale ko ≈ 0.0164 milta hai.

Top result ke direct prerequisites ko ek baar add karke maximum four cards rakhte hain. Vertex ke liye Squares aur Substitution dono zaroori hain. Cycle check ke liye DFS mein active nodes ka set rakha. Active node dobara mila toh graph reject hota hai.

**Bug** — “speed of light” ko speed lesson mil raha tha jabki usme light ki speed nahi di gayi. Ab is query par app coverage ki kami batata hai. Aise explicit exclusions har unsupported question ko catch nahi kar sakte. Isi liye retrieved text ko closest lesson bolte hain.

**Interview** — Hash kya prove karta hai? SHA-256 badla toh stored passage ya metadata badla. Galat fact ka hash bhi stable ho sakta hai. Fact-check alag chahiye. 20 curated queries mein Recall@4 = 20/20 versus 14/20 for keywords. Known aliases included hain. Unseen classroom accuracy abhi unknown hai.

### Jab browser tab band ho jaaye

Pehle learner Cancel dabata tha toh browser par reply gayab hota tha, par local backend ka single inference slot busy reh sakta tha. Ab request body poori padhne ke baad server client connection monitor karta hai. Connection close hone par model socket ko shutdown karta hai. Slot finally block mein release hota hai. Formula problems alag route par solve hoti hain, isliye wait nahi karna padta.

**Test** — Ek local test server ne response rok liya. Second model request ko 429 mila, lekin 4² ka answer 16 mila. Browser connection band kiya. Model connection close hua aur next question 5² ka answer 25 aaya. Actual model kitni jaldi computation rokta hai, is test se pata nahi chalta.

### Build machine aur learner machine

Voice test mein recorded WAV decode ho gayi, par microphone adapter load nahi hua. Linux bundle mein libportaudio.so.2 tha. Library lookup ko libportaudio.so naam bhi chahiye tha. Dono ko same library se link kiya. Phir clean directory mein bina development path ke binary chalayi.

**Interview** — Voice recognition, audio adapter import aur real recording teen alag checks kyun? File test mein input pehle se ready hota hai. Adapter import se dependency milne ka proof hai. Actual recording ke liye hardware, OS permission aur compatible sample rate chahiye. Chhe generated examples real-world accuracy nahi batate.

### HTTPS test aur key privacy

Interview mein bol sakte hain ki asli key ke bina boundary test ki. Random dummy value banayi aur temporary local HTTPS server chalaya. Server ne check kiya ki value Authorization header mein thi aur JSON question mein nahi. Untrusted certificate wale test mein HTTP handler tak koi request nahi aayi. Redirect follow nahi hua. Ye provider ke saath live integration ka proof nahi hai.

**Debugging** — Pehle Python ke shared HTTPSConnection class ko replace kiya. Real constructor ke super() ko class ki jagah mock mila aur TLS handshake se pehle test fail hua. Ab sirf provider module ki imported reference replace ki. Isse actual TLS socket aur certificate verification test ho sake.

**Budget aur privacy** — Quote stale ho toh vault padhne se pehle request rok dete hain. Charge reserve karte waqt lock ke andar dobara check karte hain. Receipt mein valid input aur output token counts hi jaate hain. Agar provider usage nahi batata toh UI blank rehti hai. Missing usage ko zero maan lena galat hoga.

**Storage failure** — Kabhi adapter likhne ke baad error de sakta hai. Read-back se saved value verify karte hain. Failure par cleanup try hota hai. Agar deletion verify na ho toh us vault se next read block hoti hai. Provider par revoke karna alag step hai.

## Guided practice and teacher evidence

**Problem.** Agar learner abhi hint dekh kar question solve kare, kal concept yaad rahega kya? Immediate retry accuracy mein count hoti hai. Delayed recall ko alag track karte hain. Har galat attempt se direct prerequisite ka review time t + 86,400,000 ms banta hai. Monday 4 pm ki galti ke baad Tuesday 3 pm ka correct answer review close nahi karega. Tuesday 4 pm ya uske baad karega. Repeated miss deadline aage nahi karta.

**Implementation.** Attempt log ko order mein replay karo. Map ki key prerequisite hai aur Set mein usse linked topics hain. Do topics ki same weakness ho to ek hi review milta hai. Separate reminders table se restore mein inconsistent state aa sakti thi. Replay ka cost O(attempts × maximum direct prerequisites) hai. Device clock badalne se due time affect ho sakta hai. 24 hours ek design choice hai. Learning gain measure karne ke liye independent delayed test chahiye.

**Graph.** y = a(x − h)² + k mein x = h pe square zero hota hai, isliye vertex (h,k) hai. y = (x − 3)² − 1 mein y(4) = 1 − 1 = 0. Input mein sirf supported numbers parse hote hain. Link se lab same values load karta hai. Arbitrary JS execute karne ki zaroorat nahi hai.

**Real bug.** Speed = distance / time. Demo mein distance ko wrong answer maana tha. Time 1 second ho toh numeric answer same aata hai! Ab example values alag choose ki hain aur quiz engine se saare 240 answers dobara check hote hain.

**Interview.** Teacher ko suggestion ka reason kaise dikhaoge? Original question, synthetic response aur worked answer dikhao. Wrong count ke saath total attempts bhi dikhao. Is demo se real student ke baare mein prediction claim nahi kar sakte.

## 17 December 2026 • Offline recovery and local speech

**Browser interview.** Settings mein progress restore kiya. Internet band tha. Reload pe page fail kyun hua? Cache mein document ka path tha, lekin request mein #settings bhi tha. Hash client ka screen choose karta hai. Worker ab sirf hash hatata hai. Query string ko preserve karte hain taaki doosra request galti se same file na ban jaaye. Test mein offline restore, reload, JSON download aur review queue verify ki. 360 px pe file picker screen se bahar tha. Width limit lagane se layout fit hua.

**Voice interview.** “Vertex” ki synthetic clip ko decoder ne “square” samjha. “Parabola” se vertex example khulta hai. “Quadratic” se factorisation. Har word ke liye generated audio → decoded topic → editable example → expected lesson number check hota hai. 10/10 ka matlab sirf in clips ka result hai. Real accent aur noise ke liye separate recordings chahiye. WAV-only build mein mic adapter include hi nahi hota.

**Privacy interview.** OS vault use karna enough kyun nahi hai? Adapter ki default persistence enterprise thi. Device-only storage ke liye local-machine option set karke verify karte hain. Adapter setting ignore kare toh persistent mode unavailable rahega. Real Windows proof ke liye disposable entry ki metadata, second-process read aur deletion check karna hai. Cloud abhi off hai.

## 17 December • Making the desktop tutor usable without Ollama

**Problem.** Pehle Ask dabane par agar formula nahi milta tha, desktop automatically local Ollama ko call karta tha. Model install na ho toh learner ko error milta tha. Ab Ask ka rule simple hai. Formula match ho toh answer, warna editable example choose karne ka suggestion. Ask Ollama ek alag choice hai.

**Example.** “त्वरण १४ m/s से २ m/s ३ सेकंड में” ko numeric form mein badalte hain. a = (v − u) / t = (2 − 14) / 3 = −4 m/s². Velocity kam hui, isliye acceleration negative hai. Language ko digits convert karne se pehle detect karte hain. Pehle ४ − (−३) jaise input mein digits convert hote hi Hindi ka signal kho jaata tha.

**Bug and test.** Agar learner Ask ke baad text edit kar de, purana answer naye question ke saath dikh sakta hai. Processing ke waqt input aur picker lock hote hain. Cancel ke baad late response ignore hota hai. Real Tk window mein example choose kiya, Ask invoke kiya aur expected lesson check kiya. Model function ko guard kiya taaki unexpected call se test fail ho.

**Interview.** WAV test se kya prove hua? Synthetic “speed” audio se suggestion aaya. Submit automatically nahi hua. Hindi answer ko WAV mein save kiya aur signal check kiya. Room noise, microphone quality aur human pronunciation par accuracy abhi unknown hai.

**Layout regression.** 640 × 550 window mein answer box ki requested height itni badi thi ki footer hide ho raha tha. Text box ko pehle chhota rakha aur available space mein expand kiya. Ab test footer ki visibility aur height dono check karta hai.

## 17 December • Browser aur desktop mein same examples

**Problem.** Desktop ke kuch examples browser Search mein sirf related notes dikhate the. Ab browser mein 10 topics ke 20 editable examples hain. Test Python ke actual templates ko browser menu se compare karta hai. Har result ka number aur linked lesson bhi check hota hai.

**Maths.** Agar landing aur launch ki height same ho aur air drag ignore karein, R = v² sin(2θ) / g. Speed 10 m/s, angle 45° aur g = 10 m/s² se R = 100 × 1 / 10 = 10 m. Speed double karo toh range 40 m hoti hai. JavaScript mein sin radians leta hai, isliye 2θ degrees ko θπ/90 mein convert karte hain. 90° pe horizontal distance zero hai.

**Bug.** Browser aur local Python studio mein do menus dikh rahe the. Ek shared picker rakha. Question edit karne ke baad purana model answer aa sakta tha. Ab input change pe request cancel hoti hai aur revision number badhta hai. Late response ka number match na kare toh usse discard karte hain.

**Interview.** Vertex (3, 5) valid hai, phir graph button kyun nahi dikhta? Lab mein k ki limit −3 se 3 hai. Value ko silently change karne se wrong graph dikhta. Calculation aur graph range alag check karte hain.

## 17 December 2026 · Offline learner journey

**Interview question** — Kaise pata chala ki offline mode mein student ek lesson complete kar sakta hai?

Chromium mein service worker ready hone ke baad network band kiya aur page reload kiya. “jhula” search karke Card 10 ka source dekha, Hindi lesson khola aur pendulum lab chalaya. Sirf home page load hone se quiz aur progress ka proof nahi milta. Isliye answer submit karke progress bhi reload kiya.

Small angles par T = 2π√(L/g). Ek metre ke pendulum ka period Earth par 2.01 s aur Moon par 4.94 s hai. Moon par g kam hai, isliye ek swing zyada time leta hai. Quiz mein g same rakhkar length chaar guna ki, toh √4 = 2 ki wajah se 2 s ka period 4 s hua.

**Storage block ho toh kya hoga?** Session mein 1/1 dikha. Reload ke baad blocked storage par Start aaya aur allowed storage par 1/1 raha. Dono expected hain. Offline app files aur learner history ke storage alag hain.

**Real bug** — Windows workflow purani branches dekh raha tha. Ab main par desktop, web assets ya workflow badalne par check trigger ho sakta hai. Run ka result aaye bina Windows pass nahi bolenge. Isi tarah 19 files match hone se signed-in hosting prove nahi hoti.
