"""mobilya-3d tasarım kütüphanesi: parametrik tasarım → editör JSON'u + kontrol + kesim listesi.

Birim cm. Eksenler editördekiyle aynı:
  x  sağ (+) / sol (-)        w = x yönündeki ölçü (genişlik)
  y  yukarı, zemin y = 0      h = y yönündeki ölçü (yükseklik)
  z  ön (+) / arka (-)        d = z yönündeki ölçü (derinlik)
Konumlar parçanın MERKEZİdir. `alt=` verilirse y = alt + h/2 hesaplanır (parçanın alt yüzü).

Tasarım betiği:
    from mobilya import Tasarim, MDF
    t = Tasarim('komodin', renk='beyaz', bant='antrasit')
    t.panel('Yan', MDF, 50, 40, x=-24.1, alt=0)
    ...
    t.kaydet()          # tasarimlar/komodin.json + komodin-kesim.md, kontrol sonucu yazdırılır

Komut satırı (editörden kaydedilen dosyalar için de çalışır):
    python tasarimlar/mobilya.py kontrol dosya.json
    python tasarimlar/mobilya.py kesim dosya.json [cikti.md]
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

PROJE = Path(__file__).resolve().parent.parent
MDF = 1.8          # gövde, raf, kapak
ARKALIK = 0.8      # arkalık / çekmece tabanı
TOL = 0.05         # cm; bu kadarlık temas/çakışma yok sayılır

RENK = {
    'beyaz': '#f2efe8', 'krem': '#e8dcc4', 'antrasit': '#2b2b2e', 'siyah': '#1d1d1f',
    'gri': '#8d8f91', 'açık meşe': '#d9b98a', 'meşe': '#c9a46c', 'ahşap': '#b07a45',
    'ceviz': '#7a5233', 'koyu ceviz': '#4e3424', 'adaçayı': '#9aab8c', 'lacivert': '#2a3a5c',
    'hardal': '#c99a2e', 'kiremit': '#b5532f', 'krom': '#a8adb3', 'altın': '#b8975a',
}
_AD = {v: k for k, v in RENK.items()}


def renk(r):
    """'beyaz' gibi bir ad ya da '#rrggbb' alır, editörün beklediği hex'i döndürür."""
    if not r:
        return ''
    r = r.strip()
    if r.startswith('#'):
        return r.lower()
    if r in RENK:
        return RENK[r]
    raise ValueError(f"Bilinmeyen renk: {r!r}. Seçenekler: {', '.join(RENK)} ya da '#rrggbb'")


def renk_adi(h):
    return _AD.get((h or '').lower(), h or '')


def _r(v):
    return round(v + 0.0, 2)


class Tasarim:
    def __init__(self, ad, renk='beyaz', bant='', aciklama='', baslik=''):
        """ad: dosya adı (küçük harf, tireli). baslik: kesim listesinin başlığı (ör. 'TV ünitesi')."""
        self.ad, self.renk, self.bant, self.aciklama = ad, renk, bant, aciklama
        self.baslik = baslik or ad.replace('-', ' ').capitalize()
        self.parcalar = []

    # ---- parça ekleme ----
    def parca(self, ad, w, h, d, x=0, y=None, z=0, *, alt=None, renk_=None, bant=None, on='', tip='box', don=0):
        """Genel parça. don: y ekseni etrafında derece. on: ön (+z) yüzün ayrı rengi."""
        if min(w, h, d) <= 0:
            raise ValueError(f'{ad}: ölçüler pozitif olmalı ({w} × {h} × {d})')
        if y is None:
            y = (alt or 0) + h / 2
        p = {
            'type': tip, 'name': ad, 'w': _r(w), 'h': _r(h), 'd': _r(d),
            'x': _r(x), 'y': _r(y), 'z': _r(z),
            'rx': 0, 'ry': round(math.radians(don), 6), 'rz': 0,
            'color': renk(renk_ or self.renk),
            'edge': renk(self.bant if bant is None else bant) if tip == 'box' else '',
            'front': renk(on) if tip == 'box' else '',
        }
        self.parcalar.append(p)
        return p

    def panel(self, ad, w, h, d, x=0, y=None, z=0, *, alt=None, renk=None, bant=None, on='', don=0):
        """Levha / kutu parça (MDF, sunta, tabla, kapak...)."""
        return self.parca(ad, w, h, d, x, y, z, alt=alt, renk_=renk, bant=bant, on=on, don=don)

    def ayak(self, ad, cap, h, x, z, *, alt=0, renk='antrasit'):
        """Silindir ayak; cap = çap (cm)."""
        return self.parca(ad, cap, h, cap, x, None, z, alt=alt, renk_=renk, tip='leg')

    def kulp(self, ad, w, h, d, x, y, z, *, renk='krom'):
        """Metal kulp (metalik görünür)."""
        return self.parca(ad, w, h, d, x, y, z, renk_=renk, tip='handle')

    # ---- çıktı ----
    def json_yolu(self):
        return Path(__file__).resolve().parent / f'{self.ad}.json'

    def kaydet(self, yol=None):
        yol = Path(yol) if yol else self.json_yolu()
        yol.write_text(json.dumps(self.parcalar, ensure_ascii=False, indent=1), encoding='utf-8')
        md = yol.with_name(yol.stem + '-kesim.md')
        md.write_text(kesim_listesi(self.parcalar, self.baslik, self.aciklama), encoding='utf-8')
        print(f'{len(self.parcalar)} parça → {yol.relative_to(PROJE).as_posix()}')
        print(f'Kesim listesi → {md.relative_to(PROJE).as_posix()}')
        hatalar = kontrol(self.parcalar, yazdir=True)
        print(f'Önizleme: http://127.0.0.1:5173/?tasarim={yol.relative_to(PROJE).as_posix()}'
              '  (sunucu başka porttaysa portu değiştir)')
        return hatalar


# ---- geometri ----
def kutu(p):
    """Eksene hizalı sınır kutusu (min, max) üçlüleri. 90°'nin katı dışındaki dönüşlerde None."""
    w, h, d = p['w'], p['h'], p['d']
    if p.get('rx') or p.get('rz'):
        return None
    q = (math.degrees(p.get('ry') or 0) % 180 + 180) % 180
    if abs(q - 90) < 0.5:
        w, d = d, w
    elif q > 0.5 and q < 179.5:
        return None
    c = (p['x'], p['y'], p['z'])
    s = (w / 2, h / 2, d / 2)
    return tuple(c[i] - s[i] for i in range(3)), tuple(c[i] + s[i] for i in range(3))


def _ortusme(a, b):
    return [min(a[1][i], b[1][i]) - max(a[0][i], b[0][i]) for i in range(3)]


def kontrol(parcalar, yazdir=False):
    """Hatalar: zeminin altına inen ve iç içe geçen parçalar. Uyarılar: zemine bağlı olmayan (havada) parçalar."""
    hatalar, uyarilar = [], []
    kutular = [kutu(p) for p in parcalar]
    ad = lambda i: f"#{i + 1} {parcalar[i]['name']}"
    for i, p in enumerate(parcalar):
        for k in ('w', 'h', 'd', 'x', 'y', 'z'):
            if not isinstance(p.get(k), (int, float)) or not math.isfinite(p[k]):
                hatalar.append(f'{ad(i)}: {k} sayı değil')
    if hatalar:
        return _sonuc(hatalar, uyarilar, yazdir)
    for i, k in enumerate(kutular):
        if k and k[0][1] < -TOL:
            hatalar.append(f'{ad(i)}: zeminin {-k[0][1]:.1f} cm altına iniyor')
    n = len(parcalar)
    temas = defaultdict(set)
    for i in range(n):
        for j in range(i + 1, n):
            a, b = kutular[i], kutular[j]
            if not a or not b:
                continue
            o = _ortusme(a, b)
            if all(v > TOL for v in o):
                hatalar.append(f'{ad(i)} ile {ad(j)} iç içe geçiyor '
                               f'({o[0]:.1f} × {o[1]:.1f} × {o[2]:.1f} cm)')
            if all(v > -TOL for v in o) and sum(v > TOL for v in o) >= 2:
                temas[i].add(j)
                temas[j].add(i)
    # zemine değenlerden başlayıp temasla ulaşılamayan parçalar havada kalıyor demektir
    yer = [i for i, k in enumerate(kutular) if k is None or k[0][1] <= TOL]
    gorulen, sira = set(yer), list(yer)
    while sira:
        for j in temas[sira.pop()]:
            if j not in gorulen:
                gorulen.add(j)
                sira.append(j)
    for i in range(n):
        if i not in gorulen:
            uyarilar.append(f'{ad(i)}: hiçbir parçaya değmiyor, havada (alt yüz {kutular[i][0][1]:.1f} cm)')
    atla = [ad(i) for i, k in enumerate(kutular) if k is None]
    if atla:
        uyarilar.append('Açılı döndürülmüş parçalar çakışma kontrolüne girmedi: ' + ', '.join(atla))
    return _sonuc(hatalar, uyarilar, yazdir)


def _sonuc(hatalar, uyarilar, yazdir):
    if yazdir:
        if not hatalar and not uyarilar:
            print('Kontrol: sorun yok ✓')
        for h in hatalar:
            print('HATA   ', h)
        for u in uyarilar:
            print('UYARI  ', u)
    return hatalar, uyarilar


# ---- kesim listesi ----
def _mm(v):
    return int(round(v * 10))


def _renk_metni(p):
    g = renk_adi(p['color']).capitalize()
    if p.get('front'):
        return f"Ön yüzü {renk_adi(p['front'])}, arka yüzü {renk_adi(p['color'])}"
    return g


def kesim_listesi(parcalar, baslik='Tasarım', aciklama=''):
    levha, hirdavat = defaultdict(list), defaultdict(list)
    for p in parcalar:
        if p['type'] == 'box':
            t, en, boy = sorted((_mm(p['w']), _mm(p['h']), _mm(p['d'])))
            anahtar = (t, boy, en, p['color'], p.get('front', ''), p.get('edge', ''))
            levha[anahtar].append(p['name'])
        else:
            tur = 'Ayak' if p['type'] == 'leg' else 'Kulp'
            olcu = (f"Ø{_mm(p['w'])} × {_mm(p['h'])} mm" if p['type'] == 'leg'
                    else f"{_mm(p['w'])} × {_mm(p['h'])} × {_mm(p['d'])} mm")
            hirdavat[(tur, olcu, renk_adi(p['color']))].append(p['name'])

    satirlar, alan, bant_mm = [], defaultdict(float), 0
    sirali = sorted(levha.items(), key=lambda kv: (-kv[0][0], -kv[0][1] * kv[0][2]))
    for i, ((t, boy, en, color, front, edge), adlar) in enumerate(sirali, 1):
        adet = len(adlar)
        ad = ' / '.join(dict.fromkeys(adlar))
        p = {'color': color, 'front': front}
        bant = f'4 kenar, {renk_adi(edge)}' if edge else '—'
        satirlar.append(f'| {i} | {ad} | {adet} | {boy} | {en} | {t} | {_renk_metni(p)} | {bant} |')
        alan[t] += adet * boy * en / 1e6
        if edge:
            bant_mm += adet * 2 * (boy + en)

    kutular = [k for k in map(kutu, parcalar) if k]
    dis = ''
    if kutular:
        lo = [min(k[0][i] for k in kutular) for i in range(3)]
        hi = [max(k[1][i] for k in kutular) for i in range(3)]
        dis = (f'Dış ölçü: {_mm(hi[0] - lo[0])} mm genişlik × {_mm(hi[2] - lo[2])} mm derinlik × '
               f'{_mm(hi[1] - lo[1])} mm yükseklik.\n')

    out = [f'# {baslik} – kesim listesi', '']
    if aciklama:
        out += [aciklama, '']
    out += [dis + f'Toplam {sum(len(v) for v in levha.values())} levha parça.', '',
            '| # | Parça | Adet | Boy (mm) | En (mm) | Kalınlık (mm) | Renk | Bant |',
            '|---|---|---|---|---|---|---|---|', *satirlar, '']
    for t in sorted(alan, reverse=True):
        out.append(f'- {t} mm levha: yaklaşık {alan[t]:.2f} m²'.replace('.', ','))
    if bant_mm:
        out.append(f'- Kenar bandı: yaklaşık {bant_mm / 1000:.1f} m (fireyle {math.ceil(bant_mm / 1000 * 1.1)} m)'
                   .replace('.', ','))
    if hirdavat:
        out += ['', '## Hırdavat', '', '| Parça | Ölçü | Renk | Adet |', '|---|---|---|---|']
        for (tur, olcu, rk), adlar in hirdavat.items():
            out.append(f"| {' / '.join(dict.fromkeys(adlar))} | {olcu} | {rk} | {len(adlar)} |")
    return '\n'.join(out) + '\n'


def _oku(yol):
    return json.loads(Path(yol).read_text(encoding='utf-8'))


if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[1] not in ('kontrol', 'kesim'):
        print(__doc__)
        sys.exit(2)
    komut, dosya = sys.argv[1], sys.argv[2]
    parcalar = _oku(dosya)
    if komut == 'kontrol':
        h, _ = kontrol(parcalar, yazdir=True)
        sys.exit(1 if h else 0)
    metin = kesim_listesi(parcalar, Path(dosya).stem.replace('-', ' ').title())
    if len(sys.argv) > 3:
        Path(sys.argv[3]).write_text(metin, encoding='utf-8')
        print(f'Kesim listesi → {sys.argv[3]}')
    else:
        print(metin)
