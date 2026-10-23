from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/raporlar'
OUT.mkdir(parents=True,exist_ok=True)
doc=Document()
for borders in list(doc.styles.element.xpath('.//w:pBdr')):
 borders.getparent().remove(borders)
s=doc.sections[0]
s.page_width=Cm(21);s.page_height=Cm(29.7)
s.top_margin=Cm(1.9);s.bottom_margin=Cm(1.8);s.left_margin=Cm(2.1);s.right_margin=Cm(2.1)
for name in ['Normal','Title','Subtitle','Heading 1','Heading 2']:
 st=doc.styles[name];st.font.name='Calibri';st.font.color.rgb=RGBColor(0,0,0)
 st.paragraph_format.space_after=Pt(6)
doc.styles['Normal'].font.size=Pt(11)
doc.styles['Normal'].paragraph_format.line_spacing=1.12
doc.styles['Title'].font.size=Pt(23)
doc.styles['Heading 1'].font.size=Pt(15)
doc.styles['Heading 1'].paragraph_format.space_before=Pt(12)
doc.styles['Heading 2'].font.size=Pt(12)
doc.styles['Heading 2'].paragraph_format.space_before=Pt(9)
footer=s.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT
r=footer.add_run('BTU Proje Gelişim Raporu   |   ');r.font.size=Pt(9)
f=OxmlElement('w:fldSimple');f.set(qn('w:instr'),'PAGE');footer._p.append(f)
notes=[]
def p(text):
 notes.append(text);return doc.add_paragraph(text)
def h(text,level=1):
 notes.append('\n'+'#'*(level+1)+' '+text);return doc.add_heading(text,level)
def table(headers,rows,widths):
 t=doc.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
 for i,w in enumerate(widths):t.columns[i].width=Cm(w)
 for i,text in enumerate(headers):t.rows[0].cells[i].text=text
 for row in rows:
  for cell,text in zip(t.add_row().cells,row):cell.text=text
 for ri,row in enumerate(t.rows):
  pr=row._tr.get_or_add_trPr()
  no=OxmlElement('w:cantSplit');pr.append(no)
  if ri==0:pr.append(OxmlElement('w:tblHeader'))
  for ci,c in enumerate(row.cells):
   c.width=Cm(widths[ci]);c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   cp=c._tc.get_or_add_tcPr()
   sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'E8EDF2' if ri==0 else 'FFFFFF');cp.append(sh)
   bd=OxmlElement('w:tcBorders')
   for edge in ['top','left','bottom','right']:
    e=OxmlElement('w:'+edge);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');bd.append(e)
   cp.append(bd)
   mar=OxmlElement('w:tcMar')
   for side in ['top','left','bottom','right']:
    e=OxmlElement('w:'+side);e.set(qn('w:w'),'95');e.set(qn('w:type'),'dxa');mar.append(e)
   cp.append(mar)
   for para in c.paragraphs:
    para.paragraph_format.space_after=Pt(2);para.paragraph_format.line_spacing=1.03
    for run in para.runs:run.font.size=Pt(10);run.bold=ri==0
 notes.append('\n'+' | '.join(headers))
 notes.extend(' | '.join(row) for row in rows)
 return t

doc.add_heading('BTU Atık Ayrıştırma Projesi',0)
doc.add_paragraph('Proje Gelişim Raporu',style='Subtitle')
p('Rapor No 01     |     Dönem 4–21 Ekim 2026     |     Rapor tarihi 21 Ekim 2026')
h('Amaç ve genel durum')
p('Bu rapor, proje başlangıcından bugüne kadar kayıtlara geçen yazılım, elektronik ve mekanik hazırlıkları bir araya getirmektedir. Hedefimiz; cam, metal, plastik, kâğıt ve diğer atıkları kamera ile sınıflandırmak, motorlu bir kanal ile ilgili kutuya yönlendirmek ve kutuların doluluk durumunu izlemektir.')
p('Bu dönemde yazılım altyapısını hazırladık, beş kutu sensörünü ortak devrede denedik, iki servoda yüksüz hareket gözledik ve gerçek kameradan fotoğraf alıp bilgisayarda sınıflandırma yapan paneli çalıştırdık. Nesnenin tanınıp doğru kutuya otomatik gönderildiği bütünleşik fiziksel sistem henüz tamamlanmamıştır.')
h('Bileşenlere göre ilerleme')
table(['Bölüm','Yapılan çalışma','Mevcut durum'],[
 ('Yazılım ve takip','API, veritabanı, simülasyon ve telefon ekranı','Yazılım akışı denendi'),
 ('Görüntü modeli','Beş sınıflı modelin yeniden eğitimi ve INT8 dönüşümü','PC tarafında kullanılıyor'),
 ('Doluluk sensörleri','Beş kanalın ortak devre ve yerel uyarı testi','Kısa işlev testi tamam'),
 ('Servo motorlar','SG90 ve MG995 ile tek tek yüksüz hareket','Mekanizma altında test yok'),
 ('Kamera','USB fotoğraf paneli ve otomatik çekim flaşı','Çekim var, renk sorunu açık'),
 ('Mekanik yapı','Beş fotoblok kutu ve kavisli yerleşim ön planı','Son montaj tamamlanmadı'),
], [3.1,8.0,5.7])
h('Raporun kapsamı')
p('İlk rapor olduğu için birden fazla haftayı kapsamaktadır. Bulgular tarihli test kayıtları ve kullanıcı gözlemlerine dayanmaktadır. Simülasyon sonuçları, kısa masa testleri ve nihai fiziksel kabul birbirinden ayrı değerlendirilmiştir. Sonraki raporlar, talep edildiğinde aynı yapıyla yalnız ilgili haftanın gelişmelerini içerecektir.')

doc.add_page_break()
h('Tarihlere göre yapılan çalışmalar')
h('4–6 Ekim yazılım altyapısı',2)
p('Kontrol ve kamera yazılım kaynaklarını, veri sözleşmelerini ve takip ekranını hazırladık. Bilgisayardaki model, kontrol simülasyonu, HTTP API, MSSQL veritabanı ve Flutter arayüzünü birlikte denedik. Aynı olayın tekrar gönderilmesinde ikinci kayıt oluşmamasını, sunucu kesintisinden toparlanmayı ve eski ölçümlerin gizlenmesini kontrol ettik. 6 Ekim’de gerçek iPhone üzerinden Safari erişimi ve bağlantının geri gelmesi kullanıcı ekranlarıyla doğrulandı. Bu aşamada fiziksel atık ayrıştırma yapılmadı.')
h('9–12 Ekim kamera ve görüntü modeli',2)
p('Kamera sensörünün OV5640 olduğunu belirledik ve USB üzerinden JPEG görüntü alımını denedik. Cam, metal, plastik, kâğıt ve diğer sınıflarını ayıran modeli yeniden eğittik. Güncel sürüm MobileNetV1 tabanlı, 128 × 128 RGB girişli INT8 modeldir. Bilgisayarda fotoğraf yükleme, tahmin sonucu ve deneme kaydı tutma akışını hazırladık. Kamera kartının içinde yeni modelin bellek ve çalışma süresi doğrulaması tamamlanmadı.')
h('15–16 Ekim sensör ve servo denemeleri',2)
p('ESP32 kontrol kartıyla altı ultrasonik sensörde kısa masa ölçümleri yaptık; beş kutu için sensör montajını ve numaralandırmayı hazırladık. SG90 ve MG995 servoları ayrı harici beslemeyle tek tek denedik; kısa ve yüksüz hareketler kullanıcı tarafından gözlendi. Servo konumları, yük altında tork ve mekanizma hareketi henüz ölçülmedi.')
p('Beş sensörü aynı kontrol kartından sırayla okuyan test yazılımını ve canlı mesafe ekranını geliştirdik. Her kutu için yakın hedefte yalnız ilgili kanalın uyarı vermesini ve hedef kaldırılınca uyarının temizlenmesini kontrol ettik. Eksik veya eski ölçümü dolu, boş ya da sıfır santimetre olarak yorumlamayan veri takibi ekledik.')
h('17 Ekim mekanik ön plan',2)
p('Beş fotoblok kutunun tek taban üzerinde toplanmasını planladık. 150 × 120 cm taban ve ortak dönüş merkezi çevresinde kavisli kutu sırası için ön yerleşim çizimleri hazırladık. Kamera, küçük servo ile bırakma kapağı ve büyük servo ile döner yönlendirme kanalı tasarlandı. Taşıyıcı, kanal ve bağımsız pivot desteği kesinleştirilmedi; çizimler kesim veya yük yeterliliği onayı değildir. Kısa ve gerilen kablolar nedeniyle son kablolama sabit yerleşim sonrasına bırakıldı.')
h('19–21 Ekim kamera kontrolü ve kayıt düzeni',2)
p('Kamerada VGA 640 × 480 görüntüyü gerçek çekimle doğruladık. Panelden flaş açma, kapatma ve çekim sırasında otomatik flaş kullanma özelliğini ekledik. Aynı USB portunu tutan ayrı kamera programını ve uyumsuz komut protokolünü tespit edip BTU çekim akışını geri çalıştırdık. Kaynakları, bağlantı tablolarını ve başarısız denemeleri proje dosyalarında koruduk. 21 Ekim’de çalışmalar için 4–5 günlük ara planlandı; aradan sonraki işler henüz yapılmış sayılmamaktadır.')

doc.add_page_break()
h('Ölçülebilir sonuçlar')
table(['Kontrol','Kayıtlı sonuç','Değerlendirme'],[
 ('Model değerlendirmesi','3.104 test görüntüsünde %80,54 doğruluk','Ayrılmış veri kümesi sonucu'),
 ('Eski ve yeni model','Test doğruluğu %66,40 → %80,54','Aynı kayıtlı değerlendirme'),
 ('Beşli sensör kontrolü','Son kullanıcı ekranında 24,2–24,6 cm ve tümünde uyarı yok','Kısa boş hedef kontrolü'),
 ('Yerel doluluk uyarısı','24 cm referans ve art arda 3 geçerli ölçümde ≤4 cm','Yükseklik temelli yaklaşım'),
 ('Kamera ve panel testleri','20 yazılım testi başarılı','Flaş, kayıt, hata ve profil akışı'),
 ('Gerçek kamera çekimi','640 × 480 JPEG ve otomatik flaş sonrası kapalı durum','Çekim akışı doğrulandı'),
], [4.1,7.5,5.2])
p('Modelin %80,54 test sonucu, gerçek kamera ortamındaki doğruluk oranı değildir. Gerçek bir cam nesnesinin yüksek skorla metal olarak tahmin edildiği hata kaydedilmiştir. Sensörün hesapladığı doluluk da gerçek atık hacmini doğrudan ölçmez; üstten ölçülen mesafeden yükseklik oranı çıkarır.')
h('Karşılaşılan sorunlar ve yapılan müdahaleler')
p('Kamera görüntüsündeki pembe ve yeşil renk sapması, beyaz dengesi ve lens düzeltme denemeleriyle tamamen giderilemedi. Sabit bölgesel renk düzeltme yazılımı geliştirildi; ancak tam kareyi kapsayan uygun beyaz referans doğrulanamadığı için güvenilir aktif profil oluşturulmadı. Flaşın görüntüyü iyileştirdiği kullanıcı tarafından bildirildi. Haznede sabit LED aydınlatma son montaj aşamasında değerlendirilecektir.')
p('Sensörlerde yakın hedef ve bazı yüzeylerde yankı kaybı görüldü. Kısa sert hedef kontrolleri yapıldı; kayıp veriler ayrı tutuldu. Kablo gerginliği nedeniyle yerleşim ve kalıcı bağlantılar ertelendi. 19 Ekim’de devrenin söküldüğü bildirildi; önceki başarılı masa testleri, sistemin bugün kurulu olduğu anlamına gelmemektedir.')
h('Bir sonraki çalışma döneminin planı')
p('Aradan sonra önce mevcut parçalar ve tabanın durumu kontrol edilecektir. Gerçek kutu ağızları ve döner kanal erişimi ölçülerek yerleşim kesinleştirilecek; ardından taşıyıcı ve bağımsız pivot desteği hazırlanacaktır. Servoların mekanizma üzerindeki açıları ve yük altında davranışı denenecektir.')
p('Kamera ve LED yerleşimi sabitlendikten sonra görüntü kalitesi ile farklı gerçek atıkların sınıflandırılması yeniden değerlendirilecektir. Son sensör kablolaması, kutu bazında kalibrasyon, giriş algılama ve telefon takip akışı birleştirilecek; en son nesnenin doğru kutuya gönderildiği uçtan uca test yapılacaktır.')
h('Genel değerlendirme')
p('Bileşen düzeyindeki işlevleri ve yazılım temelini oluşturduk. Kalan ana iş, kamera tanımasını güvenilir hâle getirmek ve mekanik yapı ile elektronik kontrolü aynı sistemde birleştirmektir. Proje bu rapor tarihinde prototip geliştirme aşamasındadır.')

dest=OUT/'BTU_Proje_Gelisim_Raporu_01_2026_10_21.docx'
doc.save(dest)
(ROOT/'docs/RAPOR_01_2026_10_21.md').write_text('# BTU Atık Ayrıştırma Projesi\n\nProje Gelişim Raporu 01\n\n'+'\n\n'.join(notes)+'\n',encoding='utf-8')
print(dest)
