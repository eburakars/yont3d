# Yont3D

Yont3D, tarayıcıda mobilya tasarlamak için geliştirilmiş Türkçe bir 3B editördür. Panel, kutu, ayak ve kulp ekleyebilir veya masa, sandalye, kitaplık, dolap ve banko şablonlarıyla başlayabilirsiniz. Her parçanın ölçüsünü santimetre cinsinden düzenleyebilir, konumunu, rengini ve kenar bandını değiştirebilirsiniz.

![Yont3D tasarım sahnesinde masa ve banko](gorseller/tasarim-atolyesi.webp)

## Tanıtım videosu

[21 saniyelik tanıtım videosunu izle veya indir (MP4)](https://raw.githubusercontent.com/eburakars/yont3d/main/video/tanitim.mp4)

![Raflı bankonun üç boyutlu görünümü](gorseller/banko-3b.webp)

## Yerelde çalıştırma

Depoyu indirin veya klonlayın. Proje klasöründe Python 3 ile yerel sunucuyu başlatın.

```bash
python -m http.server 5173 --bind 127.0.0.1
```

Tarayıcıda [http://127.0.0.1:5173](http://127.0.0.1:5173) adresini açın. Uygulama Three.js'i CDN üzerinden yüklediği için internet bağlantısı gerekir.

- **Kaydet** ve **Aç** düğmeleriyle tasarımlarınızı JSON dosyası olarak taşıyabilirsiniz. Sahne ayrıca tarayıcıda otomatik kaydedilir.
- **Dışa aktar** düğmesiyle sahneyi GLB biçiminde alabilirsiniz.
- Depoda [raflı banko modeli](banko.json) ve [kesim listesi](kesim-listesi.md) ile [TV ünitesi modeli](tasarimlar/tv-unitesi.json) ve [kesim listesi](tasarimlar/tv-unitesi-kesim.md) bulunur.
