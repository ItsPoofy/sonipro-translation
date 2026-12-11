# SoniPro English style guide

Rules for the dialogue scripts (`romfs/script/**`) and the UI tables (`scripts/ui_tl_*.py`).
Dialogue is fiction and follows the narrative rules below. System and UI text also follows
`NOTES FOR ALL AIs/WRITING_RULES.md`.

## Sources

- Loxily, "Japanese honorifics and register in game localization": per-character language
  profiles, honorific direction, a single register for system text, checking every あなた.
- Sanahtlig, "Common errors in fan translation": most errors come from losing track of who is
  speaking or what is being referred to. Shortening lines to fit a box changes their meaning.
- Red Snake translation postmortem: always compare the English with the Japanese, track
  recurring terms, enforce line limits, avoid widows, and give each character a distinct voice.
- Fuwanovel editing blogs: cut ellipses that English doesn't need, write character voice cheat
  sheets early, and remove redundant "she said happily" tags when the sprite already shows it.
  https://forums.fuwanovel.moe/blogs/entry/1682-a-short-and-sweet-style-guide-for-vn-editing
  https://forums.fuwanovel.moe/blogs/entry/781-eep-opp-ork-ah-ah-editing-onomatopoeia-in-vns
- Kaleido-subs translation handbook: https://kaleido-subs.github.io/handbook/roles/translation
- Dictionaries for meaning checks: JMdict (jisho.org), Weblio, eow.alc.co.jp.

## Script format

- A speaker line is `￥name`. `￥○○○○○○` is the Producer, whose name the player enters.
- `（地の文）` after the speaker marks narration: the Producer's inner voice. Lines without it
  are spoken aloud. Never turn a thought into speech, or speech into a thought.
- `￥key＠display` shows display in the name box. The build adds an English display name from
  `SPEAKERS` in `scripts/sonitext.py`, and writes any all-？ display as `＠???`.
- Before translating a line, read the stage directions above it (`__face`, `__motion`, `//`
  notes). They tell you the emotion and who the line is aimed at.

## Box and font limits

- Dialogue box: 308 px wide, 3 lines. `scripts/sonitext.py` wraps the text and fails if it overflows.
- One Japanese block becomes one English block. Never split a line into two boxes or merge two
  boxes, because voice cues and sprite changes are timed to each box.
- The font has no ASCII comma. The build writes "，" for ",".
- `＜３＞word＜３＞` highlights a word. Keep the tag around the matching English word.
- When a line is too long, cut words that add nothing. Keep the meaning, the speaker's tone,
  and anything a later line refers back to.

## Narration

- Narrated events go in the past tense: "A gust of wind tore the ticket from my hand."
- The Producer's reactions and opinions in the moment go in the present tense: "She's really
  cute." Don't switch tense in the middle of a box.
- Write the narration from the Producer's point of view ("I"). Don't describe him from outside.
- Japanese narration often adds trailing ……. Keep an ellipsis only where the thought really
  trails off or pauses.

## Punctuation and verbal tics

- Use "..." for a pause or a trailing-off. Put no space before it, and one space after it when a
  new sentence follows.
- 「――」 at the end of a line means the speaker was cut off. Write "--" with no space before it.
  Mid-line ―― becomes a comma or a period.
- 「！？」 becomes "!?" and 「！！」 becomes "!!!" (standard English emphasis). Use a single "!" when the original has one.
- Stutters copy the first sound of the English word: "Th-Thank you", "I-I'm sorry". Use at most
  one stutter per box unless the character is panicking.
- 「～♪」 on Sonico's lines can stay as "～♪". Use it only where she uses it.
- Elongated vowels (はぁ～～～, えぇ！？) become stretched English words ("Haaah...", "Whaaat!?").
  Use three or four letters at most.
- Sound words (わわわ, ポカポカ, うとうと) become what an English speaker would say or describe.
  Don't romanise them.

## Honorifics and names

- Keep Japanese honorifics exactly as the speaker uses them: -san, -chan, -kun, -sama,
  -senpai. Write them in lowercase romaji after a hyphen ("Sonico-chan", "Kamijo-san").
- A name said with no suffix stays bare. Who drops the suffix, and when, shows how close the
  characters are, so never add a suffix or remove one.
- Keep the name the speaker uses: a surname stays a surname ("Kamijo-san"), a given name stays
  a given name, and a nickname stays a nickname (みゃーこさん is "Myako-san").
- プロデューサーさん is "Producer-san", and プロデューサー on its own is "Producer".
- 社長 is a job title, not a suffix. It's "the boss" in speech and narration, and "Boss" as a
  form of address. Outsiders such as Kitamura say "President". Sonico's 社長さん is "Boss-san".
- An honorific on a thing stays too: タンバリンさん is "Tambourine-san". A company name with
  business さん (ラピュタ・プロダクションさん) drops it.
- Full names use Western order, given name first: Sakura Amagi, Kurumi Kamijo, Hibiki
  Komatsuri, Miyako Miya, Suzu Fujimi, Fuuri Watanuki.
- そに子 is "Sonico". The UI keeps the suffix the Japanese label uses.

## Repetition

Japanese repeats nouns and topics that English replaces with a pronoun or leaves out.
- Within a few boxes, name a person or thing once, then use "she", "it" or "that". Bring the
  noun back only when the referent would be unclear.
- Don't echo the previous box's wording. "I butted heads with the boss again" followed by "The
  boss is right" should read "...She's right."
- Vary intensifiers and filler. "Really", "so", "just" and "totally" can appear at most once
  every few boxes per speaker.
- A speaker's catchphrase or deliberate echo (a callback to an earlier line) stays as it is.

## Character voices

### Sonico (そに子)

- Calls herself わたし and calls him プロデューサーさん ("Producer-san"). She speaks in polite です/ます.
- In English she's polite, warm and a little formal, with contractions. Her apologies and
  thanks are full ("Thank you so much!"). She doesn't use slang.
- The trailing っ！ means bright energy, so use exclamation marks rather than extra words.
- When she's flustered, she stutters and her sentences break off ("U-Um... well, uh...").

### The Producer (○○○○○○)

- Calls himself 僕 and calls her そに子ちゃん ("Sonico-chan"). His speech is casual and gentle.
- In English he's relaxed and kind, with plain contractions. He's mildly self-deprecating in
  narration. He doesn't swear harder than "crap".
- He's a former band member, so music terms in his narration should sound natural to a musician.

### Sakura Amagi (天城 桜, the boss)

- Uses 私, feminine わよ/のよ, and calls him アンタ. She speaks quickly and is bossy.
- In English she's direct and commanding, and teases a little. She uses short sentences and
  imperatives ("Listen.", "Do it now.").

### Kurumi Kamijo (上条 胡桃)

- Uses rough, masculine speech: お前, ねー, だぜ.
- In English she's blunt and slangy, with clipped sentences, and calls people "you" with an
  edge. She's the only main character who swears casually.

### Hibiki Komatsuri (小祭 響)

- Uses 私 and stiff です/ます, and nearly every line ends in ッ！. She's a theatrical, obsessive
  fan.
- In English she's formal, loud and over-the-top, with lots of exclamation marks and grand
  phrasing ("Onward, to the world tour!").

### Miyako Miya (宮 美也子)

- Uses わたくし and stretched ～ endings, and says あらあら. She's slow, soft and teasing.
- In English she's gentle and unhurried, with motherly "my, my" and "there, there". Write her
  stretched endings with a trailing "~" (ASCII), as in the current translation. Keep them; do not strip them.

### The manager (マネージャー)

- Speaks in formal, polite business Japanese.
- In English, courteous and stiff ("I'm counting on you.").

## Glossary

| Japanese | English |
| --- | --- |
| プロデューサー | Producer |
| プロデューサーさん | Producer-san |
| 社長 | the boss / Boss |
| ライブ | live / live show ("a live a day" is the UI form) |
| そに子ポイント | Sonico Points |
| カラフルポイント | Colorful Points (白/黒/桃 = White/Black/Pink) |
| ライブポイント | Live Points |
| グラビアポイント | Gravure Points |
| 信頼 | trust |
| ミューズチケット | Muse Ticket |
| 着せかえ | dress-up |
| バンドマン | musician / in a band |
| ラピュタ・プロダクション | Laputa Production |
| 北村 | Kitamura (Sonico's manager, wears a hannya mask) |
| すーぱーそに子 | Super Sonico |
| 運命のチケット | Ticket of Fate |
| ミューズ | Muse |
| ボケ / ツッコミ | goofball / straight man |
| タンバリンガール | Tambourine Girl |
| 私立蝦夷高校 | Ezo Private High |
| ゼニス | Zenith |
| サマードリームフェスティバル | Summer Dream Festival |
| チューバガール | Tuba Girl |
| 閣下 | "demon rockers" |

Add a term here the first time it appears in a script, and use the same English every time.

## System text

- Write menus, confirmations and help text as short, plain instructions in one register.
- Address the player as "you", or leave out the subject: "Save your progress?", "Choose a song
  for the live".
- Follow WRITING_RULES.md, and fit the measured widths in `work/code_patch_report.txt`.

## Proofreading pass

Do this in a separate pass after the draft, for each box, with the Japanese open beside it:

1. Check the speaker and whether the line is narration. Check who each "you", "she" and "they"
   refers to, and that the referent has already appeared on screen.
2. Compare the meaning with the Japanese. Look up any word you are unsure of. Check that
   nothing was added or dropped to make the line fit the box.
3. Check the voice against the character's section above.
4. Read the English aloud on its own. Fix translationese: literal word order, "it is that...",
   stacked ellipses, explanations the Japanese leaves implied.
5. Check tense, and that the terms match the glossary.
6. Rebuild. The wrap check must pass with no widow under 100 px.
