---
name: mobilya-tasarim
description: mobilya-3d editörü için yapay zekâ ile mobilya tasarlar, çizer ve değiştirir; 3B sahne (JSON), kontrol ve MDF kesim listesi üretir, tarayıcıda önizleyip kendini düzeltir. Kullanıcı bir mobilya tasarlamak, çizmek, modellemek ya da var olanı değiştirmek istediğinde kullan ("TV ünitesi çiz", "2 kapaklı dolap tasarla", "şu fotoğraftaki rafı yap", "bankoyu 120 cm yap", "kesim listesi çıkar"). Also use for English requests to design/draw/model furniture in this project.
---

# Mobilya tasarımı (mobilya-3d)

Kullanıcı bir mobilyayı sözle, ölçüyle, fotoğrafla ya da çizimle anlatır; sen onu **parametrik bir Python betiği** olarak yazarsın. Betik editörün açtığı JSON'u, kontrol sonucunu ve kesim listesini üretir. Sonra tasarımı tarayıcıda açıp kendi gözünle bakar, gerekirse düzeltirsin.

Proje kökü: bu skill'in iki üst klasörü (`mobilya-3d/`). Dosyalar:

- `tasarimlar/mobilya.py`: kütüphane (Tasarim sınıfı, kontrol, kesim listesi). Değiştirme, kullan.
- `tasarimlar/<ad>.py`: her tasarımın kendi betiği (sen yazarsın).
- `tasarimlar/<ad>.json` ve `tasarimlar/<ad>-kesim.md`: betiğin çıktıları.
- `index.html`: editör. Tasarım için ona dokunma.

## Akış

1. **Anla.** Ölçü, kullanım yeri, malzeme, renk, kapak/çekmece/raf sayısı. Eksik bilgi için aşağıdaki standart ölçüleri kullan; yalnızca tasarımı kökten değiştirecek bir şey belirsizse (ör. duvar genişliği) sor. Varsayımlarını sonunda kısaca söyle.
   Fotoğraf ya da çizim verilirse Read ile bak; oranları bilinen bir ölçüden (kapı 200 cm, tezgâh 90 cm, priz 30 cm vb.) çıkar.
2. **Betiği yaz:** `tasarimlar/<ad>.py` (ad küçük harf, tireli, Türkçe: `tv-unitesi`, `cocuk-dolabi`). Ölçüleri en üstte değişken yap ki "genişliği 120 yap" denince tek satır değişsin. Bütün konumları bu değişkenlerden hesapla, elle sayı yazma.
3. **Çalıştır:** `python tasarimlar/<ad>.py` (proje kökünden). Çıktıdaki her `HATA` ve `UYARI`yı düzelt, tekrar çalıştır. Uyarı bilerek bırakılıyorsa (ör. duvara asılı üst dolap) nedenini kullanıcıya söyle.
4. **Gözle kontrol et:** `preview_start` ile `mobilya-3d` sunucusunu başlat, `http://localhost:<port>/?tasarim=tasarimlar/<ad>.json` adresine git (port: `preview_start`'ın bildirdiği port; 5173 doluysa 5174 vb. olur), ekran görüntüsü al. Tuvale tıklayıp `1` (ön), `2` (yan), `3` (üst), `0` (izometrik) tuşlarıyla bakış değiştir. Oranlar, boşluklar, simetri, kapak/çekmece hizaları doğru mu bak; yanlışsa betiği düzeltip 3–4'ü tekrarla. Son görüntüyü (izometrik) kullanıcıya göster.
5. **Anlat:** ne yaptığını, dış ölçüyü, parça sayısını, levha m²'sini, varsayımları ve dosya yollarını kısaca söyle. Kendi tarayıcısında açması için önizleme adresini ver (sunucu çalışıyorsa) ya da editörde **Aç** ile `tasarimlar/<ad>.json` dosyasını seçmesini söyle.

Var olan bir tasarımı değiştirirken betiğini düzenle ve yeniden çalıştır. Kullanıcı editörde elle düzenleyip `mobilya.json` kaydettiyse betik artık güncel değildir: o JSON'u kaynak kabul et; kesim listesi için `python tasarimlar/mobilya.py kesim mobilya.json cikti.md`, kontrol için `python tasarimlar/mobilya.py kontrol mobilya.json`.

## Koordinatlar

- Birim **cm**. `x` sağ(+)/sol(−), `y` yukarı (zemin 0), `z` **ön(+)**/arka(−). Mobilyanın önü (kapakların olduğu, kullanıcıya bakan yüz) +z'dir; banko gibi iki taraflılarda müşteri tarafı +z.
- `w` x yönündeki, `h` y yönündeki, `d` z yönündeki ölçü.
- `x, y, z` parçanın **merkezi**. `alt=` verirsen `y = alt + h/2` hesaplanır; neredeyse her zaman `alt=` kullan.
- Mobilyayı x = 0, z = 0 etrafında ortala.

## Kütüphane

```python
from mobilya import Tasarim, MDF, ARKALIK   # MDF = 1.8, ARKALIK = 0.8 (cm)

t = Tasarim('komodin', renk='beyaz', bant='antrasit', aciklama='Yatak başı, 2 çekmeceli.', baslik='Komodin')
t.panel(ad, w, h, d, x=0, z=0, alt=..., renk=None, bant=None, on='', don=0)
#   renk/bant verilmezse tasarımın varsayılanı; bant='' bantsız; on='antrasit' yalnız ön (+z) yüz farklı renk
#   don: y ekseni etrafında derece (90'ın katları kontrole girer)
t.ayak(ad, cap, h, x, z, alt=0, renk='antrasit')     # silindir ayak
t.kulp(ad, w, h, d, x, y, z, renk='krom')            # metal kulp, y merkezdir
t.kaydet()                                           # json + kesim.md + kontrol + önizleme adresi
```

Renk adları: beyaz, krem, antrasit, siyah, gri, açık meşe, meşe, ahşap, ceviz, koyu ceviz, adaçayı, lacivert, hardal, kiremit, krom, altın; ya da `'#rrggbb'`.

## Yapım kuralları (gerçekten üretilebilir olsun)

- Gövde, raf, kapak, tabla: 18 mm MDF (`MDF`). Arkalık: 8 mm (`ARKALIK`). Masa tablası 25–30 mm olabilir.
- Parçalar **iç içe geçmez**, birbirine **değer** (kontrol 0,5 mm'den büyük çakışmayı hata sayar). Her parça zemine ya da zemine bağlı bir parçaya değmeli.
- Kutu gövde: yan paneller tam yükseklik, yere ya da bazaya basar. Alt, üst ve raflar **yanların arasına** girer: genişlik `W - 2*MDF`. Üst tabla yanların üstüne oturacaksa tam genişlik `W`, yanlar `H - MDF` boyunda olur.
- Arkalık gövdenin arkasına çakılır: `W × H`, `z = -D/2 - ARKALIK/2`. Ya da gövde derinliği içinde kalacaksa raflar `D - ARKALIK` derinlikte olur.
- Baza (ayak boşluğu): 8–10 cm, önden 2–5 cm içeride.
- Kapaklar gövdenin önüne (`z = D/2 + MDF/2`). Kapak çevresinde 2 mm, iki kapak arasında 3 mm boşluk bırak. Kulp kapağın önüne (`z = D/2 + MDF + kulp_d/2`), menteşenin karşı kenarına.
- Çekmece: ön yüz kapak gibi; arkasında 4 parça kasa (2 yan + ön + arka, 12–16 cm yüksek) ve 8 mm taban. Kasa gövde içine yan başına 1,3 cm ray boşluğu bırakarak girer.
- Raf açıklığı 80 cm'yi geçmesin (18 mm MDF sehim yapar); geçiyorsa orta dikme koy.
- Asılı (duvar) dolaplarda havada uyarısı normaldir; kullanıcıya söyle.
- Parça adları Türkçe ve kesim listesinde anlaşılır olsun: "Yan panel", "Raf", "Kapak sol", "Çekmece önü", "Baza ön".

## Standart ölçüler (cm)

| Mobilya | Yükseklik | Derinlik | Not |
|---|---|---|---|
| Yemek / çalışma masası | 75 | 70–90 | kişi başı 60 cm genişlik |
| Sehpa | 40–45 | 50–60 | |
| Sandalye oturağı | 45 | 42–45 | sırt 85–90 |
| Banko / resepsiyon | 75 iç, 105–120 dış | 60 | |
| Mutfak alt dolap | 85–90 | 56–60 | baza 10 |
| Mutfak üst dolap | 70–72 | 32–35 | tezgâhtan 55–60 yukarı |
| Gardırop | 200–240 | 58–60 | askı 165+ |
| Kitaplık / raf | 180–200 | 28–35 | göz 30–35 |
| TV ünitesi | 40–55 | 40–45 | |
| Komodin | 50–60 | 35–40 | genişlik 40–50 |
| Şifonyer | 80–100 | 45–50 | |
| Ayakkabılık | 90–110 | 30–38 | |

## Örnek betik

```python
from mobilya import Tasarim, MDF, ARKALIK

W, H, D = 160, 50, 42          # dış ölçü
BAZA, KAPAK = 8, 2             # baza yüksekliği, kapak sayısı

t = Tasarim('tv-unitesi', renk='beyaz', bant='beyaz', aciklama='Salon TV ünitesi.', baslik='TV ünitesi')
for s in (-1, 1):
    t.panel('Yan panel', MDF, H, D, x=s * (W/2 - MDF/2), alt=0)
ic = W - 2*MDF
t.panel('Üst', ic, MDF, D, alt=H - MDF)
t.panel('Alt', ic, MDF, D, alt=BAZA)
t.panel('Baza ön', ic, BAZA, MDF, z=D/2 - 3 - MDF/2, alt=0)
t.panel('Arkalık', W, H, ARKALIK, z=-D/2 - ARKALIK/2, alt=0, bant='')
kw = (W - 0.4 - 0.3*(KAPAK - 1)) / KAPAK
kh = H - BAZA - 0.4
for i in range(KAPAK):
    x = -W/2 + 0.2 + kw/2 + i * (kw + 0.3)
    t.panel(f'Kapak {i + 1}', kw, kh, MDF, x=x, z=D/2 + MDF/2, alt=BAZA + 0.2, renk='meşe')
    t.kulp('Kulp', 12, 1.5, 2, x=x, y=BAZA + kh - 4, z=D/2 + MDF + 1)
t.kaydet()
```
