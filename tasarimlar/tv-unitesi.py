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
